"""Bab 3 Perancangan Rinci, subbab 3.1 Realisasi Use Case."""
import os
import re
import tempfile

from PIL import Image

import seqgen
from data_uc import PAGES, UC

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAGRAM = os.path.join(BASE, 'dppl')
UI_PNG = os.path.join(BASE, 'ui-design', 'png')
_TMP = tempfile.mkdtemp(prefix='dppl_rot_')

# ukuran area gambar pada halaman Letter dengan margin 1 inci
MAX_W, MAX_H = 6.5, 8.2
LS_W, LS_H = 9.0, 5.6          # area gambar pada halaman landscape (inci)


def gambar_ui(d, pid, pnama):
    """Sisipkan rancangan layar dari ui-design/png dengan bingkai abu-abu tipis."""
    src = os.path.join(UI_PNG, f'{pid}_{pnama}.png')
    im = Image.open(src).convert('RGB')
    bingkai = Image.new('RGB', (im.width + 8, im.height + 8), (150, 150, 150))
    bingkai.paste(im, (4, 4))
    out = os.path.join(_TMP, f'ui_{pid}.png')
    bingkai.save(out)
    d.image(out, width_in=2.6)


def _slug(nama):
    return nama.replace(' / ', '-').replace(' ', '-')


def sisip_diagram_landscape(d, png, keterangan):
    """Sisipkan diagram beserta keterangannya pada halaman landscape tersendiri."""
    w, h = Image.open(png).size
    skala = min(LS_W / w, LS_H / h)
    d.landscape_mulai()
    d.image(png, width_in=w * skala, max_h_in=LS_H)
    label = d.cap_gambar(keterangan)
    d.landscape_selesai()
    return label


def sisip_diagram(d, png):
    """Sisipkan PNG; putar 90° bila hasilnya lebih besar terbaca."""
    im = Image.open(png)
    w, h = im.size
    tegak = min(MAX_W / w, MAX_H / h)
    putar = min(MAX_W / h, MAX_H / w)
    if putar > tegak * 1.02:
        rot = os.path.join(_TMP, os.path.basename(png))
        im.rotate(90, expand=True).save(rot)
        d.image(rot, width_in=h * putar, max_h_in=MAX_H)
        return True
    d.image(png, width_in=w * tegak, max_h_in=MAX_H)
    return False


def tabel_skenario(d, uc):
    w = [1900, 2780, 4680]
    rows = [
        [{'text': 'Nama Use Case', 'b': True}, {'text': uc['nama'], 'span': 2}],
        [{'text': 'Kebutuhan Terkait', 'b': True}, {'text': f"FR-{uc['no']:02d}, UCS-{uc['no']:02d}", 'span': 2}],
        [{'text': 'Aktor', 'b': True}, {'text': uc['aktor'], 'span': 2}],
        [{'text': 'Deskripsi', 'b': True}, {'text': uc['deskripsi'], 'span': 2}],
        [{'text': 'Pre-Kondisi', 'b': True}, {'text': uc['pre'], 'span': 2}],
        [{'text': 'Post-Kondisi', 'b': True}, {'text': uc['post'], 'span': 2}],
        [{'text': 'Skenario Utama', 'b': True, 'span': 3, 'fill': 'F2F2F2'}],
        [{'text': uc['aktor'], 'b': True, 'span': 2, 'align': 'center'}, {'text': 'Sistem', 'b': True, 'align': 'center'}],
    ]
    for k, (who, t) in enumerate(uc['utama'], 1):
        if who == 'A':
            rows.append([{'text': f'{k}. {t}', 'span': 2}, ''])
        else:
            rows.append([{'text': '', 'span': 2}, f'{k}. {t}'])
    rows.append([{'text': 'Skenario Eksepsional (Alternative flow)', 'b': True, 'span': 3, 'fill': 'F2F2F2'}])
    rows.append([{'text': uc['aktor'], 'b': True, 'span': 2, 'align': 'center'}, {'text': 'Sistem', 'b': True, 'align': 'center'}])
    for t in uc['eksep']:
        rows.append([{'text': '', 'span': 2}, t])
    d.table(None, rows, w, sz=22, keep_rows=range(len(rows) - 1))   # tabel tidak terpotong antarhalaman


def peta_langkah(uc):
    """Kelompokkan pesan sequence diagram per langkah skenario.

    Nomor pesan dihitung dengan urutan yang sama seperti seqgen.Seq.run: pesan 'm' dan 's'
    bernomor, nilai balik 'r' tidak. Pesan di dalam cabang alt eksepsi ('[Xa: ...]') dipetakan
    ke kode eksepsi tersebut. Kembalikan {kunci: [teks]} dengan kunci nomor langkah atau 'Xa'.
    """
    peta, num = {}, [0]

    def nama_op(t):
        return ' / '.join(b.split('(')[0].strip() + '()' for b in t.split(' / '))

    def jalan(steps, eks=None):
        for st in steps:
            k = st[0]
            if k in ('m', 's'):
                num[0] += 1
                teks = st[3] if k == 'm' else st[2]
                peta.setdefault(eks or st[-1], []).append(f'{num[0]}: {nama_op(teks)}')
            elif k == 'r':
                kunci = eks or st[-1]
                if not peta.get(kunci):
                    peta.setdefault(kunci, []).append(f'nilai balik “{st[3].strip(chr(34))}” (garis putus-putus setelah pesan {num[0]})')
            elif k == 'alt':
                for guard, sub in st[1]:
                    m = re.match(r'\[(\d+a):', guard)
                    jalan(sub, m.group(1) if m else eks)
            else:
                jalan(st[2], eks)

    jalan(uc['seq'])
    return peta


def tabel_pemetaan(d, uc):
    peta = peta_langkah(uc)
    rows = []
    for k, (who, t) in enumerate(uc['utama'], 1):
        rows.append([str(k), uc['aktor'] if who == 'A' else 'Sistem', t, '; '.join(peta.get(k, ['–']))])
    for e in uc['eksep']:
        kode, isi = e.split('. ', 1)
        rows.append([kode, 'Sistem', isi, '; '.join(peta.get(kode, ['–']))])
    d.table(['Langkah', 'Pelaku', 'Use case scenario', 'Pesan pada sequence diagram'], rows,
            [900, 1300, 3900, 3260], sz=18, center_cols=(0,), keep_rows=range(len(rows)))


def tabel_objek_ui(d, pid):
    nama, _, objek = PAGES[pid]
    d.cap_tabel(f'Deskripsi objek UI {pid} {nama}')
    d.table(['Id_Objek', 'Jenis', 'Label*', 'Keterangan**'],
            [list(o) for o in objek], [1900, 1500, 2400, 3560], sz=20)


def bab3_1(d):
    d.h(1, 'Perancangan Rinci')
    d.h(2, 'Realisasi Use Case')
    d.p('Subbab ini merealisasikan 12 use case pada SKPL subbab 3.2.1. Nomor use case pada DPPL sama dengan nomor '
        'kebutuhan fungsional dan use case scenario, sehingga Use Case #1 merealisasikan FR-01 dan UCS-01, dan '
        f'seterusnya. Daftar use case disajikan pada {d.next_tabel()}.')
    d.cap_tabel('Daftar use case Tel-UTask')
    d.table(['No', 'Nama Use Case', 'Deskripsi Use Case'],
            [[f"#{u['no']}", u['nama'], u['desk']] for u in UC], [700, 2600, 6060], sz=22, center_cols=(0,))
    d.p('Setiap use case dijabarkan dalam empat bagian, yaitu use case scenario, rancangan antarmuka (UI design) '
        'beserta deskripsi objeknya, identifikasi objek dan tipe kelas, serta sequence diagram. Keterangan '
        'penulisan pada tabel deskripsi objek UI adalah sebagai berikut.', keep_next=True)
    d.bullet('**Id_Objek** memakai awalan jenis objek, misalnya BTN (button), TXT (text), INP (isian), '
             'DDL (dropdown), LST (list), CHK (checkbox), RDO (radio button), PRG (progress), dan NAV (navigasi).')
    d.bullet('**Label*** adalah teks yang tampil pada objek. Tanda “<...>” menunjukkan isi yang berasal dari data.')
    d.bullet('**Keterangan**** menjelaskan fungsi objek atau aksi yang terjadi jika objek dipilih.')
    d.p('Sequence diagram digambar ringkas dan mengikuti use case scenario langkah demi langkah. Lifeline '
        'hanya memuat aktor, halaman (boundary), satu controller, dan entity yang dipakai langsung. Pemeriksaan '
        'sesi (validasiSesi pada SesiLogin) dan komunikasi dengan sistem eksternal melalui SSOGateway, '
        'AkademikGateway, CeLOEGateway, dan FCMGateway ditulis sebagai pesan ke diri sendiri pada controller '
        'atau dijelaskan pada teks pengantar diagram, dan tidak digambar sebagai lifeline. Kelas-kelas tersebut tetap '
        'tercantum pada subbab 3.2 dan 3.3. Setiap sequence diagram disertai tabel pemetaan langkah use case '
        'scenario ke nomor pesan. Nilai idMahasiswa diperoleh dari sesi yang aktif, sedangkan idTugas dibawa '
        'saat berpindah layar; perpindahan itu tidak digambar karena boundary tidak boleh berkirim pesan ke boundary.',
        before=60)
    d.p('Kelas Pengguna pada class diagram SKPL adalah kelas abstrak, sehingga objek yang dibuat saat login '
        'adalah turunannya, yaitu Mahasiswa (Use Case #1).', before=60)
    d.p('Kelas KetuaKelompok dan KetuaKelas pada class diagram SKPL tidak digambarkan sebagai objek '
        'tersendiri dalam sequence diagram. Keduanya merupakan turunan Mahasiswa, sehingga perannya diwakili '
        'aktor yang menjalankan use case: Ketua Kelompok pada Use Case #11, sedangkan Ketua Kelas / Asisten '
        'Praktikum memakai Use Case #4 dan #5 yang sama dengan Mahasiswa Reguler. Kelas Admin juga tidak '
        'memiliki realisasi use case pada aplikasi Android karena pengelolaan integrasi, hak akses, dan data '
        'semester dilakukan pada sisi server.', before=60)
    d.p('Rancangan antarmuka mengikuti kebutuhan UI dan UX pada SKPL subbab 4.1. Setiap layar digambarkan '
        'sebagai mockup ponsel Android berukuran 360 × 760 dp dengan warna utama merah, font Roboto, dan label '
        'prioritas merah (Tinggi), oranye (Sedang), serta hijau (Rendah). Mata kuliah, tugas, nama, dan NIM pada '
        'gambar hanyalah data contoh untuk ilustrasi. Objek yang hanya muncul pada kondisi tertentu, misalnya '
        'pesan kesalahan dan dialog konfirmasi, tidak selalu tampak pada gambar dan dijelaskan pada tabel '
        'deskripsi objek UI. Aplikasi Android tidak memiliki layar untuk Administrator Sistem Akademik karena '
        'pengelolaannya dilakukan pada sisi server.', before=60)

    sudah = {}   # pid -> subbab tempat layar pertama kali dijelaskan
    for k, uc in enumerate(UC, 1):
        n, nama = uc['no'], uc['nama']
        sub = f'3.1.{k}'
        d.h(3, f'Use Case #{n} {nama}')

        # 3.1.n.1
        d.h(4, f'Use Case Scenario #{n} {nama}')
        d.p(f'Skenario berikut mengikuti UCS-{n:02d} pada SKPL dan dirinci pada {d.next_tabel()}.')
        d.cap_tabel(f'Use case scenario #{n} {nama}')
        tabel_skenario(d, uc)
        if uc.get('catatan'):
            d.p(uc['catatan'])

        # 3.1.n.2
        d.h(4, f'UI Design dan Deskripsi Objek UI #{n} {nama}')
        d.p(f'Layar yang dipakai pada use case ini dirangkum pada {d.next_tabel()}.', keep_next=True)
        d.cap_tabel(f'Daftar page use case #{n} {nama}')
        d.table(['ID Page', 'Nama Page', 'Deskripsi'],
                [[p, PAGES[p][0], PAGES[p][1]] for p in uc['pages']], [1200, 2900, 5260], sz=22, center_cols=(0,))
        for pid in uc['pages']:
            pnama = PAGES[pid][0]
            if pid in sudah:
                d.p(f'**{pid} : {pnama}.** Rancangan dan deskripsi objek layar ini sudah dijelaskan pada subbab '
                    f'{sudah[pid]}. Use case ini memakai layar yang sama tanpa objek tambahan.')
                continue
            sudah[pid] = f'{sub}.2'
            d.subjudul(f'{pid} : {pnama}')
            gambar_ui(d, pid, pnama)
            d.cap_gambar(f'Rancangan antarmuka {pid} {pnama}')
            tabel_objek_ui(d, pid)

        # 3.1.n.3
        d.h(4, f'Identifikasi Object dan Tipe Kelas #{n} {nama}')
        d.p(f'Objek perancangan yang terlibat dalam use case ini beserta tipe kelasnya disajikan pada {d.next_tabel()}.')
        d.cap_tabel(f'Objek perancangan use case #{n} {nama}')
        d.table(['No', 'Nama Object', 'Jenis / Tipe Object*'],
                [[f'{i}.', o, t] for i, (o, t) in enumerate(uc['objek'], 1)], [800, 4000, 4560], sz=22,
                center_cols=(0,))
        d.p('*Tipe kelas: Boundary (antarmuka), Controller (pengendali), dan Entity (basis data).', sz=20, i=True)

        # 3.1.n.4
        d.h(4, f'Sequence Diagram #{n} {nama}')
        path = os.path.join(DIAGRAM, f'SD{n:02d}_{_slug(nama)}.drawio')
        png = seqgen.buat(path, f'sd {nama}', uc['seq_parts'], uc['seq'])
        label = d.next_gambar()
        if n == 1:
            teks = (f'Urutan pesan antarobjek pada use case ini ditunjukkan pada {label}. Pada setiap sequence '
                    'diagram, pesan bernomor adalah pemanggilan operasi, penulisan “nilai = operasi()” menunjukkan nilai yang dikembalikan, penanda UCS di tepi kiri menunjukkan langkah use case scenario yang direalisasikan, kotak tipis pada lifeline adalah activation bar, dan '
                    'fragmen alt serta loop menggambarkan percabangan dan perulangan sesuai '
                    'skenario.')
        else:
            teks = f'Urutan pesan antarobjek pada use case ini ditunjukkan pada {label}.'
        d.p(teks + (' ' + uc['catatan_seq'] if uc.get('catatan_seq') else ''))
        d.p(f'Pemetaan setiap langkah use case scenario #{n} ke nomor pesan pada sequence diagram disajikan pada '
            f'{d.next_tabel()}. Langkah eksepsional dipetakan ke pesan di dalam fragmen alt yang berlabel kode '
            'langkah yang sama.')
        d.cap_tabel(f'Pemetaan langkah use case scenario #{n} ke sequence diagram')
        tabel_pemetaan(d, uc)
        # halaman landscape di akhir use case agar tidak menyisakan halaman portrait yang hampir kosong
        sisip_diagram_landscape(d, png, f'Sequence diagram #{n} {nama}')
