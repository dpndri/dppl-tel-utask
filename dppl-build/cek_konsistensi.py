"""Uji konsistensi isi DPPL Tel-UTask.

Pemakaian: python cek_konsistensi.py <DPPL.docx> <SKPL.docx> <ClassDiagram.drawio> <Arsitektur.drawio>
Mencetak daftar temuan per kelompok pemeriksaan. Tidak mengubah file apa pun.
"""
import html
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

from data_uc import PAGES, UC

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
temuan = []


def lapor(grup, pesan):
    temuan.append((grup, pesan))


def teks_docx(path):
    root = ET.fromstring(zipfile.ZipFile(path).read('word/document.xml'))
    paras = []
    for p in root.iter(W + 'p'):
        st = p.find(W + 'pPr/' + W + 'pStyle')
        if st is not None and st.get(W + 'val', '').upper().startswith('TOC'):
            continue
        paras.append(''.join(t.text or '' for t in p.iter(W + 't')))
    return paras


def norm(s):
    return re.sub(r'\s+', ' ', s.replace('“', '"').replace('”', '"')).strip()


def label_drawio(path):
    s = open(path, encoding='utf-8').read()
    out = []
    for v in re.findall(r'value="([^"]*)"', s):
        t = html.unescape(v)
        t = re.sub(r'<br\s*/?>', '\n', t)
        t = html.unescape(re.sub(r'<[^>]+>', '', t))
        out.append(t)
    return out


dppl, skpl, cd_path, arsi_path = sys.argv[1:5]
P = teks_docx(dppl)
SK = teks_docx(skpl)
SKT = norm(' '.join(SK))
DT = '\n'.join(P)

# ---------------------------------------------------------------- 1. skenario vs SKPL
for uc in UC:
    for fld in ('deskripsi', 'pre', 'post'):
        if norm(uc[fld]) not in SKT:
            lapor('1 Skenario vs SKPL', f"UC#{uc['no']} {fld} tidak sama persis dengan SKPL: {uc[fld][:70]}")
    for k, (_, t) in enumerate(uc['utama'], 1):
        if norm(f'{k}. {t}') not in SKT:
            lapor('1 Skenario vs SKPL', f"UC#{uc['no']} langkah {k} tidak ditemukan di SKPL: {t[:70]}")
    for t in uc['eksep']:
        if norm(t) not in SKT:
            lapor('1 Skenario vs SKPL', f"UC#{uc['no']} eksepsi tidak ditemukan di SKPL: {t[:70]}")
    if norm(uc['nama']) not in SKT:
        lapor('1 Skenario vs SKPL', f"Nama use case #{uc['no']} tidak ada di SKPL: {uc['nama']}")

# ---------------------------------------------------------------- 2. pesan error SKPL muncul di sequence
for uc in UC:
    seq_txt = repr(uc['seq'])
    for t in uc['eksep']:
        for msg in re.findall(r'“([^”]+)”', t):
            if msg not in seq_txt:
                lapor('2 Pesan error vs sequence', f"UC#{uc['no']} pesan “{msg}” tidak ada di sequence diagram")
            pages_txt = ' '.join(' '.join(o[2] + ' ' + o[3] for o in PAGES[p][2]) for p in uc['pages'])
            if msg not in pages_txt and uc['no'] != 1:
                lapor('2 Pesan error vs layar', f"UC#{uc['no']} pesan “{msg}” tidak disebut pada objek layar {uc['pages']}")

# ---------------------------------------------------------------- 3. objek sequence vs tabel objek vs layar
for uc in UC:
    objek = {o for o, _ in uc['objek']}
    seq_obj = {lbl.lstrip(':') for _, lbl, kind in uc['seq_parts'] if kind != 'actor'}
    for o in seq_obj - objek:
        lapor('3 Sequence vs tabel objek', f"UC#{uc['no']} {o} ada di sequence, tidak ada di tabel objek")
    for o in objek - seq_obj:
        lapor('3 Sequence vs tabel objek', f"UC#{uc['no']} {o} ada di tabel objek, tidak ada di sequence")
    page_names = {PAGES[p][0] for p in uc['pages']}
    seq_pages = {lbl.lstrip(':') for _, lbl, kind in uc['seq_parts']
                 if kind == 'boundary' and not lbl.endswith('Gateway')}
    for o in seq_pages - page_names:
        lapor('3 Sequence vs daftar page', f"UC#{uc['no']} layar {o} ada di sequence, tidak ada di daftar page")
    # UC#1: P01 HalamanLogin sengaja digabung ke pesan bukaAplikasi() (catatan sequence diagram #1)
    for o in page_names - seq_pages - ({'HalamanLogin'} if uc['no'] == 1 else set()):
        lapor('3 Sequence vs daftar page', f"UC#{uc['no']} layar {o} ada di daftar page, tidak ada di sequence")
    tipe = {o: t for o, t in uc['objek']}
    for _, lbl, kind in uc['seq_parts']:
        o = lbl.lstrip(':')
        if o in tipe:
            harap = {'boundary': 'Boundary', 'control': 'Controller', 'entity': 'Entity'}.get(kind)
            if harap and not tipe[o].startswith(harap):
                lapor('3 Tipe objek', f"UC#{uc['no']} {o}: tipe tabel {tipe[o]} vs ikon sequence {kind}")
    # aktor sequence = aktor skenario
    akt = [lbl for _, lbl, k in uc['seq_parts'] if k == 'actor']
    if akt != [uc['aktor']]:
        lapor('3 Aktor', f"UC#{uc['no']} aktor sequence {akt} vs skenario {uc['aktor']}")

# ---------------------------------------------------------------- 4. pemakaian kelas vs Bab 2.2 dan gambar arsitektur
dipakai = {}
for uc in UC:
    for o, t in uc['objek']:
        dipakai.setdefault(o, set()).add(t.split(' ')[0] if not t.startswith('Sistem eksternal') else 'Sistem eksternal')
idx_tab = [i for i, p in enumerate(P) if p.startswith('Tabel 2.3')]
tab23 = ' '.join(P[idx_tab[-1]:idx_tab[-1] + 40]) if idx_tab else ''
arsi = ' '.join(label_drawio(arsi_path))
kelas_23 = set(re.findall(r'\b[A-Z][A-Za-z]+\b', tab23))
for o in dipakai:
    if 'Sistem eksternal' in dipakai[o]:
        continue
    if o not in kelas_23:
        lapor('4 Kelas vs Tabel 2.3', f'{o} dipakai di Bab 3 tetapi tidak ada di Tabel 2.3')
    if o not in arsi:
        lapor('4 Kelas vs Gambar 2.1', f'{o} dipakai di Bab 3 tetapi tidak ada di gambar arsitektur')
for pid, (nama, _, _) in PAGES.items():
    if f'{pid} {nama}' not in arsi:
        lapor('4 Layar vs Gambar 2.1', f'{pid} {nama} tidak tercantum di gambar arsitektur')
    if not any(pid in uc['pages'] for uc in UC):
        lapor('4 Layar tidak dipakai', f'{pid} {nama} tidak dipakai use case mana pun')
ctrl_23 = {k for k in kelas_23 if k.endswith('Controller') and k != 'Controller'}
ctrl_pakai = {o for o, t in dipakai.items() if 'Controller' in t}
for c in ctrl_23 - ctrl_pakai:
    lapor('4 Controller tidak dipakai', f'{c} ada di Tabel 2.3 tetapi tidak dipakai use case mana pun')

# ---------------------------------------------------------------- 5. entity vs class diagram SKPL
cd = label_drawio(cd_path)
kelas_cd = {}
for i, v in enumerate(cd):
    if re.fullmatch(r'[A-Z][A-Za-z]+', v) and i + 3 < len(cd) and cd[i + 2] == '':
        kelas_cd[v] = (cd[i + 1], cd[i + 3])
entity = {o for o, t in dipakai.items() if 'Entity' in t}
# entity yang dipakai controller pada rincian rancangan (data_seq.RINCI), tidak digambar pada sequence ringkas
from data_seq import RINCI
entity |= {k for deps in RINCI.values() for k in deps if not k.endswith(('Gateway', 'Controller')) and k not in {p[0] for p in PAGES.values()}}
for e in entity - set(kelas_cd):
    lapor('5 Entity vs class diagram SKPL', f'Entity {e} tidak ada di class diagram SKPL')
DIJELASKAN = {'KetuaKelompok', 'KetuaKelas', 'Admin', 'Pengguna'}   # dijelaskan pada pembuka 3.1
for k in set(kelas_cd) - entity - DIJELASKAN:
    lapor('5 Kelas SKPL belum dipakai Bab 3', f'{k} (class diagram SKPL) belum dipakai di use case mana pun')
# operasi entity di sequence vs operasi class diagram
op_baru = {}
for uc in UC:
    lbl2id = {pid: (lbl.lstrip(':') if kind != 'actor' else '@aktor') for pid, lbl, kind in uc['seq_parts']}

    def walk(steps):
        for st in steps:
            if st[0] == 'm':
                tgt = lbl2id[st[2]]
                if tgt in kelas_cd:
                    for op in re.findall(r'([a-zA-Z]+)\(', st[3]):
                        if op not in kelas_cd[tgt][1] and op not in kelas_cd[tgt][0]:
                            op_baru.setdefault(tgt, set()).add(op)
            elif st[0] == 'alt':
                for _, sub in st[1]:
                    walk(sub)
            elif st[0] in ('opt', 'loop'):
                walk(st[2])
    walk(uc['seq'])
for k, ops in sorted(op_baru.items()):
    lapor('INFO operasi entity baru (wajib masuk 3.3)', f'{k}: ' + ', '.join(sorted(ops)))

# ---------------------------------------------------------------- 6. rujukan layar di tabel objek
for pid, (nama, _, objek) in PAGES.items():
    for o in objek:
        for ref, rnama in re.findall(r'\b(P\d\d)\s+([A-Z][A-Za-z]+)?', o[3]):
            if ref not in PAGES:
                lapor('6 Rujukan layar', f'{pid}.{o[0]} merujuk {ref} yang tidak ada')
            elif rnama and rnama != PAGES[ref][0]:
                lapor('6 Rujukan layar', f'{pid}.{o[0]} menyebut {ref} {rnama}, seharusnya {PAGES[ref][0]}')
    ids = [o[0] for o in objek]
    for d in {i for i in ids if ids.count(i) > 1}:
        lapor('6 Id objek ganda', f'{pid} memiliki Id_Objek ganda {d}')

# ---------------------------------------------------------------- 7. penomoran tabel/gambar dan rujukannya
cap_t = [re.match(r'Tabel (\d+)\.(\d+) ', p) for p in P]
cap_g = [re.match(r'Gambar (\d+)\.(\d+) ', p) for p in P]
for jenis, caps in (('Tabel', cap_t), ('Gambar', cap_g)):
    seen = {}
    for m in caps:
        if not m:
            continue
        b, n = int(m.group(1)), int(m.group(2))
        if n != seen.get(b, 0) + 1:
            lapor('7 Penomoran', f'{jenis} {b}.{n} tidak berurutan (sebelumnya {b}.{seen.get(b, 0)})')
        seen[b] = n
    ada = {f'{jenis} {m.group(1)}.{m.group(2)}' for m in caps if m}
    isi = [p for p, m in zip(P, caps) if not m]
    for p in isi:
        for r in re.findall(rf'{jenis} (\d+\.\d+)', p):
            if f'{jenis} {r}' not in ada and 'SKPL' not in p:
                lapor('7 Rujukan', f'Rujukan {jenis} {r} tidak memiliki keterangan: “{p[:60]}”')
    # rujukan dalam paragraf harus menunjuk ke keterangan berikutnya terdekat
    for i, p in enumerate(P):
        if caps[i]:
            continue
        for r in re.findall(rf'(?:pada|dalam) {jenis} (\d+\.\d+)', p):
            nxt = next((f'{jenis} {c.group(1)}.{c.group(2)}' for c in caps[i + 1:] if c), None)
            if nxt and nxt != f'{jenis} {r}' and 'SKPL' not in p:
                lapor('7 Rujukan', f'Paragraf merujuk {jenis} {r}, keterangan berikutnya {nxt}: “{p[:50]}”')

# rujukan subbab layar yang sudah dijelaskan
for m in re.finditer(r'(P\d\d) : (\w+)\. Rancangan dan deskripsi objek layar ini sudah dijelaskan pada subbab ([\d.]+)', DT):
    pid, nama, sub = m.groups()
    k = int(sub.split('.')[2])
    if pid not in UC[k - 1]['pages']:
        lapor('7 Rujukan subbab', f'{pid} dirujuk ke {sub}, tetapi use case #{k} tidak memakai {pid}')
    first = next(u['no'] for u in UC if pid in u['pages'])
    if first != k:
        lapor('7 Rujukan subbab', f'{pid} pertama kali dijelaskan di 3.1.{first}.2, bukan {sub}')

# ---------------------------------------------------------------- 8. angka & fakta Bab 1-2 vs SKPL
fakta = ['Android 8.0', 'API Level 26', '1,8 GHz', '2 GB', '100 MB', 'Ubuntu Server 22.04 LTS', '4 GB', '50 GB SSD',
         'TLS minimal versi 1.2', '500 pengguna', '2 detik', '99%', '5 menit', 'kurang dari 1 menit',
         '50%', '30%', '20%', 'H-3 hari', 'H-1 hari', 'H-3 jam', '99% per bulan']
skpl_raw = ' '.join(SK)
for f in fakta:
    if f in DT and f.replace('1,8', '1.8') not in skpl_raw and f not in skpl_raw:
        lapor('8 Fakta vs SKPL', f'“{f}” dipakai di DPPL tetapi tidak ada di teks SKPL')
for f in ['FR-01 sampai FR-12', 'NFR-01 sampai NFR-06']:
    if f not in DT:
        lapor('8 Fakta', f'“{f}” tidak ditemukan di DPPL')
nfr = sorted(set(re.findall(r'NFR-0\d', DT)))
if nfr != ['NFR-01', 'NFR-02', 'NFR-03', 'NFR-04', 'NFR-05', 'NFR-06']:
    lapor('8 Fakta', f'Kode NFR di DPPL: {nfr}')
for jml, kata in ((17, 'P01 sampai P17'),):
    if len(PAGES) != jml or kata not in DT:
        lapor('8 Fakta', f'Jumlah layar {len(PAGES)} vs teks “{kata}”')

# sisa kata SKPL pada header/sampul, placeholder template
z = zipfile.ZipFile(dppl)
for n in z.namelist():
    if n.startswith('word/') and n.endswith('.xml'):
        s = z.read(n).decode('utf-8', 'ignore')
        if 'SKPL-TUT-01' in re.sub(r'<[^>]+>', '', s) and n != 'word/document.xml':
            lapor('9 Sisa SKPL', f'{n} masih memuat SKPL-TUT-01')
for p in P[:60]:
    if 'SPESIFIKASI KEBUTUHAN' in p:
        lapor('9 Sisa SKPL', 'Judul sampul masih SKPL')
for p in P:
    if re.search(r'<nama use case|<#>|<isi tanggal|Klik kanan lalu pilih Update Field', p):
        lapor('9 Placeholder', f'Teks placeholder tersisa: {p[:60]}')

# ---------------------------------------------------------------- keluaran
if not temuan:
    print('Tidak ada temuan.')
grup = None
for g, m in sorted(temuan, key=lambda x: x[0]):
    if g != grup:
        print(f'\n== {g}')
        grup = g
    print(' -', m)
print(f"\nTotal temuan: {sum(1 for g, _ in temuan if not g.startswith('INFO'))} (di luar INFO)")
