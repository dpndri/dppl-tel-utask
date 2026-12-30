"""Bab 3 subbab 3.2 sampai 3.4 dan Bab 4 (Matriks Kerunutan).

Daftar kelas, operasi, dan ketergantungan diturunkan otomatis dari data_uc.py (sequence diagram)
dan ClassDiagram_Tel-UTask.drawio, supaya selalu sama dengan subbab 3.1.
"""
import html
import os
import re
import subprocess

import classgen
import konten_bab3
from data_seq import RINCI, RINCI_LAYAR
from data_uc import PAGES, UC

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD_SRC = os.path.join(BASE, 'diagram', 'ClassDiagram_Tel-UTask.drawio')
CD_PNG = os.path.join(BASE, 'dppl', 'ClassDiagram_Entity_Tel-UTask.png')
CD_DPPL = os.path.join(BASE, 'dppl', 'ClassDiagram_Entity_Tel-UTask.drawio')
DRAWIO = r'C:\Users\Irgie\AppData\Local\Programs\draw.io\draw.io.exe'


# Atribut yang ditemukan pada tahap perancangan dan belum ada pada class diagram SKPL.
ATRIBUT_TEKNIS = {'Mahasiswa': ['Token Perangkat', 'Waktu Sinkron CeLOE'], 'Tugas': ['ID Eksternal']}


# ------------------------------------------------------------------ pembacaan data
def baca_class_diagram():
    """Entity dari class diagram SKPL: {nama: (atribut[], operasi[])}, urut sesuai file."""
    s = open(CD_SRC, encoding='utf-8').read()
    vals = []
    for v in re.findall(r'value="([^"]*)"', s):
        t = html.unescape(v)
        t = re.sub(r'<br\s*/?>', '|', t)
        t = html.unescape(re.sub(r'<[^>]+>', '|', t))
        vals.append([x.strip() for x in t.split('|') if x.strip()])
    vals = [v for v in vals if v]
    out = {}
    cur = None
    for v in vals:
        if len(v) == 1 and re.fullmatch(r'[A-Z][A-Za-z]+', v[0]):
            cur = v[0]
            out[cur] = ([], [])
        elif cur and all(x.startswith('+') for x in v):
            out[cur][0].extend(a.lstrip('+ ').strip() for a in v)
        elif cur and all('(' in x for x in v):
            out[cur][1].extend(v)
        else:
            cur = None
    return out


def _nama_op(sig):
    return sig.split('(')[0].strip()


def _jalan(steps, fn):
    for st in steps:
        k = st[0]
        if k in ('m', 'r', 's'):
            fn(st)
        elif k == 'alt':
            for _, sub in st[1]:
                _jalan(sub, fn)
        elif k in ('opt', 'loop'):
            _jalan(st[2], fn)


def kumpulkan():
    """Kembalikan (tipe_kelas, operasi_per_kelas, hubungan_controller)."""
    tipe = {}
    ops = {}
    dipanggil = {}      # controller -> set boundary pemanggil
    memakai = {}        # controller -> {kelas: tipe}
    for uc in UC:
        for nama, t in uc['objek']:
            if t.startswith('Sistem eksternal'):
                continue
            tipe[nama] = 'Gateway' if 'sistem eksternal' in t else t
        peta = {pid: lbl.lstrip(':') for pid, lbl, _ in uc['seq_parts']}

        def catat(cls, sig):
            if cls not in tipe:
                return
            sig = sig.split(' = ', 1)[-1]          # 'nilai = operasi()' menjadi 'operasi()'
            bagian = sig.split(' / ')
            if not all('(' in b for b in bagian):
                bagian = [sig]
            for s in bagian:
                if '(' not in s:
                    continue
                if _nama_op(s) == 'gagal':
                    s = 'gagal(pesan)'
                if _nama_op(s) == 'tampilkanPesan':
                    s = 'tampilkanPesan(pesan)'
                d = ops.setdefault(cls, {})
                d.setdefault(_nama_op(s), s.strip())

        def fn(st):
            if st[0] == 's':
                return
            src, dst, txt = st[1:4]
            if st[0] == 'r':
                if '(' in txt and dst in peta:
                    catat(peta[dst], txt)
                return
            if dst in peta and src == 'a':
                catat(peta[dst], txt)
            elif dst == 'a':
                if src in peta:
                    catat(peta[src], txt)
            elif dst in peta:
                catat(peta[dst], txt)
            if src in peta and dst in peta and tipe.get(peta[src]) == 'Controller':
                memakai.setdefault(peta[src], {})[peta[dst]] = tipe.get(peta[dst], '')
            if src in peta and dst in peta and tipe.get(peta[dst]) == 'Controller' \
                    and tipe.get(peta[src]) in ('Boundary', 'Controller'):
                dipanggil.setdefault(peta[dst], set()).add(peta[src])
        _jalan(uc['seq'], fn)
        # pesan self (kotak langkah 's') menjadi operasi kelas pengirimnya
        def fn_self(st):
            if st[0] == 's':
                who, txt = st[1:3]
                if who in peta:
                    catat(peta[who], txt)
        _jalan(uc['seq'], fn_self)
    # rincian rancangan yang tidak digambar pada sequence diagram ringkas (data_seq.RINCI)
    for ctl, deps in RINCI.items():
        for cls, daftar in deps.items():
            tipe.setdefault(cls, 'Gateway' if cls.endswith('Gateway') else 'Entity')
            if tipe[cls] == 'Boundary':           # halaman yang memanggil controller ini
                dipanggil.setdefault(ctl, set()).add(cls)
            elif cls != ctl:                      # cls == ctl: operasi milik controller itu sendiri
                memakai.setdefault(ctl, {})[cls] = tipe[cls]
            for sig in daftar:
                ops.setdefault(cls, {}).setdefault(_nama_op(sig), sig)
    for cls, daftar in RINCI_LAYAR.items():
        for sig in daftar:
            ops.setdefault(cls, {}).setdefault(_nama_op(sig), sig)
    return tipe, ops, dipanggil, memakai


def atribut_boundary(nama):
    for pid, (pn, _, objek) in PAGES.items():
        if pn == nama:
            return [f'{o[0]}: {o[1]}' for o in objek if not o[0].startswith('NAV_')]
    return []


def daftar_kelas():
    ent = baca_class_diagram()
    tipe, ops, dipanggil, memakai = kumpulkan()
    kelas = []
    # Entity: urutan class diagram, gabung operasi baru dari sequence diagram
    for nama, (attr, op) in ent.items():
        gab = {_nama_op(o): o for o in op}
        for k, v in ops.get(nama, {}).items():
            gab.setdefault(k, v)
        kelas.append((nama, 'Entity', attr + ATRIBUT_TEKNIS.get(nama, []), list(gab.values())))
    for urut in ('Controller', 'Gateway', 'Boundary'):
        for nama in sorted(n for n, t in tipe.items() if t == urut):
            attr = atribut_boundary(nama) if urut == 'Boundary' else []
            daftar = list(ops.get(nama, {}).values())
            kelas.append((nama, urut, attr, daftar))
    return kelas, dipanggil, memakai


# ------------------------------------------------------------------ 3.2
def ekspor_class_diagram():
    """Bangun class diagram perancangan (entity SKPL + operasi dari sequence diagram) lalu ekspor ke PNG."""
    tipe, ops, _, _ = kumpulkan()
    classgen.buat(CD_SRC, CD_DPPL, {k: list(ops.get(k, {}).values()) for k, t in tipe.items() if t == 'Entity'},
                  ATRIBUT_TEKNIS)
    subprocess.run([DRAWIO, '-x', '-f', 'png', '-s', '2', '-b', '10', '-o', CD_PNG, CD_DPPL],
                   check=True, capture_output=True, timeout=180)


def bab3_2(d, kelas, dipanggil, memakai):
    d.h(2, 'Diagram Kelas Keseluruhan')
    tabel_dep = d.next_tabel()
    ent = [k for k in kelas if k[1] == 'Entity']
    d.p('Diagram kelas keseluruhan Tel-UTask diturunkan dari class diagram pada SKPL subbab 3.2.3 (Revisi C), yaitu '
        f'{len(ent)} kelas entity beserta relasi dan multiplicity-nya. Kelas boundary, controller, dan gateway '
        'yang ditambahkan pada perancangan (subbab 3.1) tidak digambar pada diagram ini agar tetap terbaca. '
        f'Ketergantungan controller terhadap kelas lain dirangkum pada {tabel_dep}, dan daftar lengkap semua kelas '
        'beserta operasinya ada pada subbab 3.3. Operasi entity yang muncul pada sequence diagram atau rancangan '
        'controller tetapi belum tercantum pada diagram SKPL sudah ditambahkan pada diagram kelas ini, begitu juga atribut Token Perangkat, '
        'Waktu Sinkron CeLOE, dan ID Eksternal.')
    d.p(f'Data ketergantungan pada '
        f'{tabel_dep} diambil dari sequence diagram pada subbab 3.1 dan rancangan controller.', before=120)
    d.cap_tabel('Ketergantungan controller')
    rows = []
    for nama, t, _, _ in kelas:
        if t != 'Controller':
            continue
        pem = ', '.join(sorted(dipanggil.get(nama, []))) or '-'
        pak = memakai.get(nama, {})
        e = ', '.join(sorted(k for k, v in pak.items() if v == 'Entity')) or '-'
        g = ', '.join(sorted(k for k, v in pak.items() if v in ('Gateway', 'Controller'))) or '-'
        rows.append([nama, pem, e, g])
    d.table(['Controller', 'Dipanggil oleh', 'Entity yang dipakai', 'Gateway / controller lain'],
            rows, [2200, 2400, 2760, 2000], sz=18)

    ekspor_class_diagram()
    label = d.next_gambar()
    d.p(f'Diagram kelas entity ditunjukkan pada {label}.', keep_next=True)
    konten_bab3.sisip_diagram_landscape(d, CD_PNG, 'Diagram kelas entity Tel-UTask')


# ------------------------------------------------------------------ 3.3
def bab3_3(d, kelas):
    d.h(2, 'Perancangan Detil Kelas')
    n = {t: sum(1 for k in kelas if k[1] == t) for t in ('Entity', 'Controller', 'Gateway', 'Boundary')}
    d.p(f'Subbab ini mendaftar seluruh {len(kelas)} kelas yang dipakai pada perancangan dengan pola MVC: '
        f'{n["Entity"]} entity (model), {n["Boundary"]} boundary (view), {n["Controller"]} controller, dan '
        f'{n["Gateway"]} gateway ke sistem eksternal. Daftar disajikan pada {d.next_tabel()}. Atribut entity '
        'mengikuti class diagram SKPL, ditambah tiga atribut teknis yang dijelaskan di bawah tabel. Atribut boundary adalah objek UI pada subbab 3.1 (tanpa menu navigasi). '
        'Operasi diambil dari pesan pada sequence diagram subbab 3.1, ditambah operasi internal controller ke '
        'gateway dan entity serta operasi layar di luar langkah use case scenario, yang tidak digambar pada sequence diagram ringkas. Controller dan gateway tidak menyimpan '
        'atribut data. Tanda + berarti public.')
    d.cap_tabel('Daftar kelas perancangan')
    rows = []
    for k, (nama, t, attr, op) in enumerate(kelas, 1):
        rows.append([f'IDK{k:04d}', f'{nama}\n({t})',
                     '\n'.join('+ ' + a for a in attr) if attr else '-',
                     '\n'.join('+ ' + o for o in op) if op else '-'])
    d.table(['ID Kelas', 'Nama Kelas', 'Atribut (visibility)', 'Method / Operation'], rows,
            [900, 2000, 2700, 3760], sz=18, center_cols=(0,))
    d.p('Operasi pada class diagram SKPL yang tidak muncul pada sequence diagram subbab 3.1 tetap dicantumkan '
        'sesuai SKPL, yaitu login() dan logout() pada Pengguna, akhiriSesi() pada SesiLogin, kelolaIntegrasi(), '
        'kelolaHakAkses(), dan kelolaDataSemester() pada Admin (dilakukan pada sisi server), lihatProfil() pada '
        'Mahasiswa, aturTingkatKesulitan() pada DetailKRS, perbaruiProgres() pada AnggotaKelompok, tampilkanRingkasan() '
        'pada AnalitikTugas (ringkasan ditampilkan oleh HalamanAnalitik), kirimNotifikasi() pada Pengingat, catatTugasTambahan() pada KetuaKelas, serta tambahAnggota(), bagikanSubTugas(), dan pantauProgres() '
        'pada KetuaKelompok. Pada rancangan ini pengiriman notifikasi dilakukan melalui FCMGateway oleh '
        'PengingatController, sehingga Pengingat.kirimNotifikasi() hanya mewakili pemicu pengiriman. Tombol Logout '
        'dan pengaturan tingkat kesulitan pada HalamanProfilKRS tidak termasuk use case scenario SKPL sehingga tidak '
        'digambarkan sebagai sequence diagram; operasinya tetap dirancang pada AuthController dan ProfilKRSController. HalamanSSO.masukkanKredensial() adalah aksi aktor pada web view SSO dan tidak diproses oleh aplikasi (NFR-01). Operasi tambahAnggota() '
        'dan bagikanSubTugas() pada KetuaKelompok bernama sama dengan operasi KelompokTugasBesar; yang dipanggil '
        'pada sequence diagram adalah milik KelompokTugasBesar. Nama operasi SKPL dipertahankan; '
        'parameternya ditulis pada sequence diagram dan subbab 3.4. Kolom kunci asing, misalnya id_mahasiswa '
        'dan kode_mk, berasal dari relasi pada class diagram. Atribut teknis di luar SKPL adalah '
        'token_perangkat pada Mahasiswa (untuk push notification), waktu_sinkron_celoe pada Mahasiswa (waktu impor CeLOE terakhir pada P03 dan P05), '
        'dan id_eksternal pada Tugas (identitas tugas pada CeLOE).', before=60)


# ------------------------------------------------------------------ 3.4
def algo(d, judul, kelas, operasi, kode, query=None, catatan=None):
    d.h(3, judul)
    d.subjudul('Algoritma')
    d.p(f'Nama Kelas : {kelas}', align='left', after=0, keep_next=True)
    d.p(f'Nama Operasi : {operasi}', align='left', after=60, keep_next=True)
    d.code(kode)
    if catatan:
        d.p(catatan, before=60)
    if query:
        d.subjudul('Query')
        d.p('Rancangan query berikut memakai nama tabel dan kolom yang mengikuti kelas entity dan atributnya '
            'pada subbab 3.3, ditambah kolom kunci asing dari relasi class diagram. Nama fisik pada basis data dapat '
            'disesuaikan saat implementasi.', before=0)
        d.code(query)


def bab3_4(d):
    d.h(2, 'Perancangan Algoritma dan/atau Query')
    d.p('Subbab ini memuat kerangka algoritma untuk proses yang dianggap penting, yaitu proses yang memuat '
        'aturan perhitungan atau keputusan dari SKPL. Aturan skor mengacu ke SKPL subbab 4.5 dan Tabel 4.1 SKPL.')

    algo(d, 'Kelas RekomendasiPrioritas', 'RekomendasiPrioritas',
         'hitungSkor(string idTugas, datetime tenggat, int skorS, int skorK) : struktur {idTugas, tenggat, skorP}',
         ['sisa = (tenggat - sekarang) dalam hari pecahan',
          'if sisa <= 1 then skorD = 5          // termasuk tugas yang sudah lewat tenggat',
          'else if sisa <= 3 then skorD = 4',
          'else if sisa <= 7 then skorD = 3',
          'else if sisa <= 14 then skorD = 2',
          'else skorD = 1',
          'endif',
          'skorP = (0.5 * skorD) + (0.3 * skorS) + (0.2 * skorK)',
          'return {idTugas, tenggat, skorP}'],
         catatan='Nilai skorS dihasilkan MataKuliah.hitungBobot(): 5 untuk 5 SKS atau lebih, 4 untuk 4 SKS, '
                 '3 untuk 3 SKS, 2 untuk 2 SKS, 1 untuk 1 SKS atau kurang, dan 3 jika bobot SKS belum tersedia. '
                 'Nilai skorK dihasilkan DetailKRS.ambilTingkatKesulitan(idMahasiswa, kodeMK) dan bernilai 3 jika belum diatur. '
                 'Sebagai contoh, tenggat 20 jam lagi (D = 5), 3 SKS (S = 3), dan K = 4 menghasilkan '
                 'P = 2,5 + 0,9 + 0,8 = 4,2.')
    algo(d, 'Kelas RekomendasiPrioritas (pengurutan)', 'RekomendasiPrioritas',
         'urutkanTugas(list daftarSkor) : list',
         ['// setiap item daftarSkor memuat idTugas, tenggat, dan skorP',
          'daftarRekomendasi = sort daftarSkor dengan kunci:',
          '    1. skorP menurun (tertinggi lebih dulu)',
          '    2. jika skorP sama, tenggat menaik (terdekat lebih dulu)',
          'return daftarRekomendasi'])
    algo(d, 'Kelas PengingatController (penjadwalan)', 'PengingatController',
         'aktifkanPengingat(string idTugas)',
         ['// jadwal lama dibatalkan dulu agar tidak terjadi jadwal ganda',
          'for each p in pengingat milik idTugas yang belum terkirim do',
          '    p.batalkan()',
          'endfor',
          'tenggat = tugas.ambilTenggat(idTugas)',
          'for each jenis in {"H-3 hari", "H-1 hari", "H-3 jam"} do',
          '    if tenggat - selisih(jenis) > sekarang then',
          '        pengingat.jadwalkan(idTugas, jenis, tenggat)   // waktuKirim = tenggat - selisih(jenis)',
          '    endif',
          'endfor'],
         query=['-- pengingat milik tugas yang belum terkirim',
                'SELECT id_pengingat FROM pengingat WHERE id_tugas = :idTugas AND terkirim = FALSE;',
                '',
                '-- jadwalkan()',
                'INSERT INTO pengingat (id_tugas, jenis, waktu_kirim, terkirim)',
                'VALUES (:idTugas, :jenis, :waktuKirim, FALSE);',
                '',
                '-- batalkan(): pengingat yang dibatalkan dihapus, sehingga tidak diambil lagi penjadwal',
                'DELETE FROM pengingat WHERE id_pengingat = :id AND terkirim = FALSE;'],
         catatan='Pengingat dianggap aktif jika masih ada baris pengingat yang belum terkirim untuk tugas '
                 'tersebut, dan jadwal lama dibatalkan dulu agar tidak ganda. Operasi yang sama dipakai untuk menyusun '
                 'ulang jadwal. Jika tenggat tugas diubah, TugasController membatalkan dan menjadwalkan ulang '
                 'lewat Pengingat.batalkan() dan jadwalkan(). Operasi nonaktifkanPengingat(idTugas) hanya menjalankan langkah pembatalan. Jika tenggat kurang dari 3 jam, tidak ada jadwal yang dibuat. '
                 'Selisih jenis pengingat adalah 3 hari, 1 hari, dan 3 jam sebelum tenggat (FR-07).')
    algo(d, 'Kelas PengingatController (pengiriman)', 'PengingatController',
         'kirimPengingatJatuhTempo()   // dipicu penjadwal server setiap menit',
         ['daftar = pengingat.ambilJatuhTempo(sekarang)',
          'for each p in daftar do',
          '    if tugas.periksaStatus(p.idTugas) == "Selesai" then',
          '        p.batalkan()',
          '    else',
          '        token = mahasiswa.ambilTokenPerangkat(p.idMahasiswa)   // idMahasiswa dari Tugas milik p',
          '        // pesan(p) memuat idTugas untuk membuka tugas dari notifikasi',
          '        fcmGateway.kirimNotifikasi(token, pesan(p))',
          '        p.tandaiTerkirim()',
          '    endif',
          'endfor'],
         query=['-- ambilJatuhTempo(): idMahasiswa diperoleh dari relasi Tugas-Mahasiswa',
                'SELECT p.id_pengingat, p.id_tugas, p.jenis, t.id_mahasiswa',
                'FROM pengingat p JOIN tugas t ON t.id_tugas = p.id_tugas',
                'WHERE p.terkirim = FALSE AND p.waktu_kirim <= :sekarang',
                'ORDER BY p.waktu_kirim;',
                '',
                '-- tandaiTerkirim()',
                'UPDATE pengingat SET terkirim = TRUE WHERE id_pengingat = :id;'],
         catatan='NFR-04 mensyaratkan deviasi pengiriman paling lama 5 menit, sehingga penjadwal berjalan setiap '
                 'menit. Pengingat dikirim sebagai notifikasi HP dan dibatalkan otomatis jika tugas sudah '
                 'berstatus Selesai.')
    algo(d, 'Kelas Tugas (persentase sub-tugas)', 'Tugas', 'hitungPersentase(selesai, total) : float',
         ['// selesai dan total diambil SubTugasController lewat SubTugas.hitungSelesaiDanTotal(idTugas)',
          'if total == 0 then',
          '    return 0',
          'else',
          '    return (selesai / total) * 100     // pembagian bilangan riil, bukan bilangan bulat',
          'endif'],
         query=['SELECT COUNT(*) FILTER (WHERE status_selesai = TRUE) AS selesai,',
                '       COUNT(*) AS total',
                'FROM sub_tugas',
                'WHERE id_tugas = :idTugas;'])
    algo(d, 'Kelas AnalitikTugas', 'AnalitikTugas',
         'hitungKetepatan(list riwayatTugas) : float atau "-"',
         ['tepat = 0',
          'total = 0',
          'for each t in riwayatTugas do',
          '    if t.status == "Selesai" or t.tenggat < sekarang then',
          '        total = total + 1',
          '        if t.status == "Selesai" and t.waktuSelesai <= t.tenggat then',
          '            tepat = tepat + 1',
          '        endif',
          '    endif',
          'endfor',
          'if total == 0 then return "-"',
          'return (tepat / total) * 100     // bilangan riil, ditampilkan dibulatkan (mis. 83,33 menjadi 83%)'],
         query=['-- ambilRiwayatTugas(): tugas milik mahasiswa pada semester berjalan',
                '-- (Tugas -> MataKuliah -> DetailKRS -> KRS.semester)',
                'SELECT tg.*',
                'FROM tugas tg',
                'JOIN detail_krs dk ON dk.kode_mk = tg.kode_mk',
                'JOIN krs k ON k.id_krs = dk.id_krs',
                'WHERE tg.id_mahasiswa = :idMahasiswa AND k.id_mahasiswa = tg.id_mahasiswa',
                'AND k.semester = :semester;',
                '',
                '-- beban tugas mingguan: jumlah tugas per minggu (Senin-Minggu)',
                'SELECT DATE_TRUNC(\'week\', tenggat) AS minggu, COUNT(*) AS jumlah',
                'FROM tugas_semester_berjalan   -- hasil ambilRiwayatTugas di atas',
                'GROUP BY DATE_TRUNC(\'week\', tenggat)',
                'ORDER BY minggu;'],
         catatan='Total hanya mencakup tugas yang sudah selesai atau tenggatnya sudah lewat, sehingga tugas aktif '
                 'yang belum jatuh tempo tidak menurunkan persentase. Contoh: 15 dari 18 tugas tepat waktu '
                 'menghasilkan ketepatan 83%. Jika total bernilai nol, persentase ditampilkan sebagai “–”.')
    algo(d, 'Kelas ImporCeLOEController', 'ImporCeLOEController', 'sinkronisasiCeLOE()',
         ['// idSesi dibawa pada setiap permintaan dari aplikasi',
          'hasil = sesiLogin.validasiSesi(idSesi)',
          'if hasil tidak valid then return   // permintaan ditolak tanpa pesan (SKPL tidak mengatur pesannya)',
          '// validasiSesi mengembalikan idMahasiswa pemilik sesi dan token otorisasinya',
          'idMahasiswa, token = hasil validasiSesi',
          'if not ceLOEGateway.periksaIzinIntegrasi(token) then',
          '    // balasan ke HalamanDaftarTugas',
          '    return "Integrasi CeLOE tidak tersedia"',
          'endif',
          'daftarMK = krs.ambilMataKuliahAktif(idMahasiswa)',
          'tugasCeLOE = ceLOEGateway.ambilTugas(daftarMK)',
          'if tugasCeLOE gagal diterima then',
          '    return "Gagal mengambil data CeLOE"',
          'endif',
          'tugasTersimpan = tugas.ambilTugasTersimpan(idMahasiswa)',
          '// cocokkanTugas: hanya tugas dari mata kuliah pada daftarMK yang',
          '// belum ada pada tugasTersimpan (tanpa duplikasi)',
          'tugasBaru = cocokkanTugas(tugasCeLOE, daftarMK, tugasTersimpan)',
          'daftarTugas = tugas.imporTugasCeLOE(tugasBaru)',
          'halamanDaftarTugas.tampilkanDaftarTugas(daftarTugas)'],
         query=['-- ambilTugasTersimpan(): tugas CeLOE yang sudah tersimpan milik mahasiswa',
                'SELECT id_eksternal FROM tugas',
                'WHERE id_mahasiswa = :idMahasiswa AND sumber = \'CeLOE\';'],
         catatan='Pencarian dibatasi idMahasiswa agar tugas CeLOE yang sama pada dua mahasiswa tidak '
                 'saling menimpa. Tugas dianggap duplikat jika id_eksternal-nya sudah tersimpan. Kolom id_eksternal menyimpan identitas tugas pada CeLOE dan merupakan '
                 'tambahan teknis pada tabel Tugas.')


# ------------------------------------------------------------------ Bab 4
def bab4(d):
    d.h(1, 'Matriks Kerunutan (Requirement Traceability Matrix)')
    d.body[-1] = d.body[-1].replace('<w:keepNext/>', '<w:keepNext/><w:pageBreakBefore/>', 1)
    d.p('Matriks berikut memetakan setiap kebutuhan fungsional pada SKPL ke use case, subbab realisasi, layar, '
        'dan kelas controller yang merealisasikannya.')
    d.h(2, 'Kebutuhan Fungsional')
    d.p(f'Pemetaan kebutuhan fungsional disajikan pada {d.next_tabel()}.')
    d.cap_tabel('Matriks kerunutan kebutuhan fungsional')
    rows = []
    for k, uc in enumerate(UC, 1):
        n = uc['no']
        ctl = ', '.join(o for o, t in uc['objek'] if t == 'Controller')
        rows.append([f'{n}.', f"FR-{n:02d} {uc['nama']}", uc['desk'], uc['nama'], f'3.1.{k}',
                     ', '.join(uc['pages']), ctl])
    d.table(['No.', 'Kode dan Nama Kebutuhan', 'Deskripsi', 'Nama Use Case', 'Subbab', 'Layar', 'Controller'], rows,
            [450, 1400, 2200, 1250, 850, 1000, 2210], sz=16, center_cols=(0, 4),
            keep_rows=(-1,))   # tabel ini boleh berlanjut ke halaman berikutnya


def bab3_2_sampai_4(d):
    kelas, dipanggil, memakai = daftar_kelas()
    bab3_2(d, kelas, dipanggil, memakai)
    bab3_3(d, kelas)
    bab3_4(d)
    bab4(d)
