"""Cek SD vs UCS: setiap langkah punya pesan, urut, pesan aktor hanya di langkah A, eksepsi = alt bertanda Xa."""
import re, sys
sys.path.insert(0, sys.argv[1])
from data_uc import UC
BOLEH = {  # alt/opt yang dibenarkan oleh bunyi langkah
    3: {'[tugas belum ada (bukan duplikasi)]'},          # langkah 5-6: menghindari duplikasi
    4: {'[aksi = Tambah atau Ubah; idTugas kosong saat Tambah]', '[aksi = Hapus]'},  # langkah 2
    9: {'[membuka daftar tugas]', '[membuka kalender]'},  # langkah 1: daftar tugas atau kalender
}
err = 0
def lapor(uc, m):
    global err; err += 1; print(f'UC#{uc["no"]}: {m}')
for uc in UC:
    n = len(uc['utama']); jenis = {k: w for k, (w, _) in enumerate(uc['utama'], 1)}
    eks = {re.match(r'(\d+a)\.', e).group(1) for e in uc['eksep']}
    utama = {'[' + g for g in ()}
    tags, guards = [], []
    def jalan(steps, dlm_eks=False):
        for st in steps:
            k = st[0]
            if k in ('m', 'r', 's'):
                exp = 5 if k in ('m', 'r') else 4
                if len(st) != exp: lapor(uc, f'pesan tanpa nomor langkah: {st}'); continue
                t = st[-1]
                if not 1 <= t <= n: lapor(uc, f'langkah {t} di luar 1..{n}: {st}')
                if k == 'm' and st[1] == 'a' and jenis.get(t) != 'A': lapor(uc, f'pesan aktor di langkah S {t}: {st[3]}')
                if not dlm_eks: tags.append(t)
            elif k == 'alt':
                gs = [g for g, _ in st[1]]
                kode = [re.match(r'\[(\d+a):', g) for g in gs]
                for g, sub in st[1]:
                    m = re.match(r'\[(\d+a):', g)
                    guards.append(g)
                    jalan(sub, dlm_eks or bool(m))
                if any(kode):
                    if len(gs) != 2: lapor(uc, f'alt eksepsi harus 2 cabang: {gs}')
                elif not set(gs) <= BOLEH.get(uc['no'], set()):
                    lapor(uc, f'alt tanpa dasar skenario: {gs}')
            elif k == 'opt':
                if st[1] not in BOLEH.get(uc['no'], set()): lapor(uc, f'opt tanpa dasar skenario: {st[1]}')
                jalan(st[2], dlm_eks)
            else:
                jalan(st[2], dlm_eks)
    jalan(uc['seq'])
    # urutan alur utama tidak mundur
    # urutan: setiap jalur tidak boleh mundur; cabang alt diperiksa masing-masing dari titik sebelum alt
    def urut(steps, akhir):
        for st in steps:
            if st[0] in ('m', 'r', 's'):
                if st[-1] < akhir: lapor(uc, f'urutan langkah mundur di {st}')
                akhir = max(akhir, st[-1])
            elif st[0] == 'alt':
                akhir = max(urut(sub, akhir) for _, sub in st[1])
            else:
                akhir = urut(st[2], akhir)
        return akhir
    urut(uc['seq'], 0)
    hilang = set(range(1, n + 1)) - set(tags)
    if hilang: lapor(uc, f'langkah tanpa pesan: {sorted(hilang)}')
    kode_l = [re.match(r'\[(\d+a):', g).group(1) for g in guards if re.match(r'\[(\d+a):', g)]
    if len(kode_l) != len(set(kode_l)): lapor(uc, f'eksepsi digambar lebih dari sekali: {kode_l}')
    kode_g = {re.match(r'\[(\d+a):', g).group(1) for g in guards if re.match(r'\[(\d+a):', g)}
    if kode_g != eks: lapor(uc, f'eksepsi skenario {sorted(eks)} vs alt {sorted(kode_g)}')
    for g in guards:
        m = re.match(r'\[(\d+)a:', g)
        if m and jenis.get(int(m.group(1))) != 'S': pass
    print(f'UC#{uc["no"]:>2} langkah 1..{n} OK' if not hilang else '', end='\n' if not hilang else '')
# Aturan diagram (Materi 12, slide 20): hanya Aktor-Boundary, Boundary-Control,
# Control-Control, dan Control-Entity yang boleh saling berkirim pesan.
BOLEH_ARAH = {('actor', 'boundary'), ('boundary', 'control'), ('control', 'control'), ('control', 'entity')}
from data_seq import SEQ  # noqa: E402


def _semua(steps):
    """Semua pesan bernomor ('m' dan 's') sesuai urutan gambar."""
    for st in steps:
        if st[0] in ('m', 's'):
            yield st
        elif st[0] == 'alt':
            for _, sub in st[1]:
                yield from _semua(sub)
        elif st[0] in ('opt', 'loop'):
            yield from _semua(st[2])


def _pesan(steps):
    for st in steps:
        if st[0] in ('m', 'r'):
            yield st
        elif st[0] == 'alt':
            for _, sub in st[1]:
                yield from _pesan(sub)
        elif st[0] in ('opt', 'loop'):
            yield from _pesan(st[2])


for uc in UC:
    jenis = {pid: k for pid, _, k in SEQ[uc['no']]['parts']}
    for st in _pesan(uc['seq']):
        a, b = jenis[st[1]], jenis[st[2]]
        if (a, b) not in BOLEH_ARAH and (b, a) not in BOLEH_ARAH:
            lapor(uc, f'pesan {st[3]!r}: {a} ke {b} dilarang aturan diagram')
# Asal data: setiap parameter pesan dari objek sistem harus berasal dari masukan aktor, parameter yang
# diterima, nilai "x = operasi()" sebelumnya, atau konteks yang dijelaskan pada dokumen.
KONTEKS = {'idMahasiswa',  # sesi aktif
           'idTugas',      # dibawa saat berpindah layar
           'pesan', 'jenis', 'kode',  # teks notifikasi, variabel loop, kode dari layanan SSO
           'kodeMK', 'tenggat',       # atribut setiap tugas pada daftarTugas
           'pembagian',               # isian pada HalamanPembagianSubTugas
           'null', 'sekarang'}        # tanpa nilai; waktu server
for uc in UC:
    ada = set(KONTEKS)
    for st in _semua(uc['seq']):
        teks = st[3] if st[0] == 'm' else st[2]
        aktor = st[0] == 'm' and st[1] == 'a'
        if ' = ' in teks:
            kiri, teks = teks.split(' = ', 1)
        else:
            kiri = ''
        teks = re.sub(r'"[^"]*"', '', teks)
        arg = [x.strip() for isi in re.findall(r'\(([^()]*)\)', teks) for x in isi.split(',')]
        arg = [x for x in arg if x]
        if not aktor:
            for x in arg:
                if x not in ada:
                    lapor(uc, f'parameter {x!r} pada {teks!r} tidak jelas asalnya')
        ada.update(arg)
        ada.update(x.strip().split('[')[0] for x in kiri.split(',') if x.strip())
print('TOTAL MASALAH:', err)
