"""Sequence diagram ringkas Use Case #1-#12 (gaya sesuai contoh dosen).

Aturan gaya:
- Lifeline hanya aktor, halaman (boundary), satu controller, dan entity yang langsung dipakai.
  Gateway dan sistem eksternal (SSO, layanan data akademik, CeLOE, FCM) tidak digambarkan; komunikasi
  dengan sistem eksternal ditulis sebagai pesan ke diri sendiri pada controller.
- Kira-kira satu pesan per langkah use case scenario. Elemen terakhir setiap pesan adalah nomor langkah
  skenario utama (UCS) yang direalisasikan.
- Eksepsi digambarkan sebagai fragmen alt berlabel kode eksepsi ([Xa: ...]); controller mengembalikan
  pesan kesalahan ke halaman dengan garis putus-putus.
"""

SEQ = {
    1: dict(
        parts=[('a', 'Mahasiswa', 'actor'), ('log', ':HalamanLogin', 'boundary'), ('sso', ':HalamanSSO', 'boundary'),
               ('ctl', ':AuthController', 'control'), ('ses', ':SesiLogin', 'entity'),
               ('ber', ':HalamanBeranda', 'boundary')],
        seq=[('m', 'a', 'log', 'pilihLoginSSO()', 1),
             ('m', 'log', 'ctl', 'mintaHalamanSSO()', 2), ('m', 'ctl', 'sso', 'muatHalamanSSO()', 2),
             ('m', 'a', 'sso', 'masukkanKredensial(username, password)', 3),
             ('s', 'sso', 'kode = verifikasiKredensial()', 4),
             ('alt', [('[4a: kredensial tidak valid]', [('s', 'sso', 'tampilkanPesan("Kredensial salah")', 4)]),
                      ('[kredensial valid]', [
                          ('m', 'sso', 'ctl', 'kirimKodeOtorisasi(kode)', 5),
                          ('s', 'ctl', 'token, username = terimaToken(kode)', 5),
                          ('m', 'ctl', 'ses', 'buatSesi(username, token)', 6),
                          ('m', 'ctl', 'ber', 'tampilkanBeranda()', 7)])])],
        catatan_seq='HalamanSSO adalah web view milik layanan SSO Tel-U: kredensial diisi dan diverifikasi di sana, '
                    'tidak diteruskan ke AuthController, dan password tidak disimpan aplikasi (NFR-01). Lifeline '
                    'HalamanSSO mewakili layanan SSO eksternal secara utuh, termasuk verifikasi kredensialnya. Setelah tampil, '
                    'HalamanBeranda memuat ringkasannya lewat muatRingkasan(): waktu sinkronisasi dari ProfilKRSController, '
                    'tugas aktif, tenggat terdekat, dan tiga rekomendasi teratas dari RekomendasiController, serta '
                    'persentase tepat waktu dari AnalitikController. Pemuatan ini tidak digambar karena bukan langkah UCS-01.'),
    2: dict(
        parts=[('a', 'Mahasiswa', 'actor'), ('hal', ':HalamanProfilKRS', 'boundary'),
               ('ctl', ':ProfilKRSController', 'control'), ('mhs', ':Mahasiswa', 'entity'), ('krs', ':KRS', 'entity')],
        seq=[('m', 'a', 'hal', 'bukaProfilKRS()', 1),
             ('m', 'hal', 'ctl', 'muatProfilKRS()', 1), ('s', 'ctl', 'periksaSesiDanIzin()', 2),
             ('alt', [('[2a: akses tidak diizinkan]', [
                 ('m', 'ctl', 'hal', 'tampilkanPesan("Akses data akademik tidak diizinkan")', 2)]),
                 ('[akses diizinkan]', [
                     ('s', 'ctl', 'mintaProfilDanKRS()', 3), ('s', 'ctl', 'data = terimaProfilDanKRS()', 4),
                     ('alt', [('[4a: data gagal diterima]', [
                         ('m', 'ctl', 'hal', 'tampilkanPesan("Sinkronisasi gagal, silakan coba lagi")', 4)]),
                         ('[data diterima]', [
                             ('m', 'ctl', 'mhs', 'sinkronisasiProfil(data)', 5),
                             ('m', 'ctl', 'krs', 'sinkronisasiKRS(data)', 5),
                             ('m', 'ctl', 'hal', 'tampilkanProfilDanMK(data)', 5),
                             ('m', 'a', 'hal', 'lihatProfilDanMK()', 6)])])])])],
        catatan_seq='Permintaan dan penerimaan data dilakukan ProfilKRSController melalui AkademikGateway ke layanan '
                    'data akademik. Saat KRS disinkronkan, setiap mata kuliah aktif disimpan beserta DetailKRS-nya.'),
    3: dict(
        parts=[('a', 'Mahasiswa', 'actor'), ('hal', ':HalamanDaftarTugas', 'boundary'),
               ('ctl', ':ImporCeLOEController', 'control'), ('krs', ':KRS', 'entity'), ('tg', ':Tugas', 'entity')],
        seq=[('m', 'a', 'hal', 'pilihSinkronisasiCeLOE()', 1),
             ('m', 'hal', 'ctl', 'sinkronisasiCeLOE()', 1), ('s', 'ctl', 'periksaSesiDanIzinCeLOE()', 2),
             ('alt', [('[2a: integrasi tidak diizinkan atau tidak tersedia]', [
                 ('m', 'ctl', 'hal', 'tampilkanPesan("Integrasi CeLOE tidak tersedia")', 2)]),
                 ('[integrasi tersedia]', [
                     ('m', 'ctl', 'krs', 'daftarMK = ambilMataKuliahAktif(idMahasiswa)', 3),
                     ('s', 'ctl', 'mintaTugasCeLOE(daftarMK)', 3),
                     ('s', 'ctl', 'tugasCeLOE = terimaTugasCeLOE()', 4),
                     ('alt', [('[4a: data gagal diterima]', [
                         ('m', 'ctl', 'hal', 'tampilkanPesan("Gagal mengambil data CeLOE")', 4)]),
                         ('[data diterima]', [
                             ('m', 'ctl', 'tg', 'tugasTersimpan = ambilTugasTersimpan(idMahasiswa)', 5),
                             ('s', 'ctl', 'tugasBaru = cocokkanTugas(tugasCeLOE, daftarMK, tugasTersimpan)', 5),
                             ('m', 'ctl', 'tg', 'daftarTugas = imporTugasCeLOE(tugasBaru)', 6),
                             ('m', 'ctl', 'hal', 'tampilkanDaftarTugas(daftarTugas)', 7),
                             ('m', 'a', 'hal', 'lihatDaftarTugas()', 8)])])])])],
        catatan_seq='Permintaan dan penerimaan data dilakukan melalui CeLOEGateway. Operasi cocokkanTugas hanya '
                    'meloloskan tugas dari mata kuliah pada daftarMK yang belum tersimpan, sehingga tidak terjadi duplikasi.'),
    4: dict(
        parts=[('a', 'Mahasiswa', 'actor'), ('hal', ':HalamanDaftarTugas', 'boundary'), ('frm', ':FormTugas', 'boundary'),
               ('ctl', ':TugasController', 'control'), ('tg', ':Tugas', 'entity')],
        seq=[('m', 'a', 'hal', 'bukaTugasNonCeLOE()', 1), ('m', 'a', 'hal', 'pilihAksi(aksi)', 2),
             ('alt', [('[aksi = Tambah atau Ubah; idTugas kosong saat Tambah]', [
                 ('m', 'a', 'frm', 'isiDataTugas(aksi, data)', 2),
                 ('m', 'frm', 'ctl', 'kirimMasukan(aksi, idTugas, data)', 2)]),
                 ('[aksi = Hapus]', [
                     ('m', 'a', 'hal', 'konfirmasiHapus(idTugas)', 2),
                     ('m', 'hal', 'ctl', 'kirimMasukan(aksi, idTugas, null)', 2)])]),
             ('s', 'ctl', 'validasiData(aksi, data)', 3),
             ('alt', [('[3a: data form (Tambah/Ubah) tidak lengkap atau salah format]', [
                 ('m', 'ctl', 'frm', 'tampilkanPesan("Data tidak lengkap atau salah format")', 3)]),
                 ('[data valid]', [
                     ('m', 'ctl', 'tg', 'daftarTugas = buatTugas(data) / ubahTugas(idTugas, data) / hapusTugas(idTugas)', 4),
                     ('m', 'ctl', 'hal', 'tampilkanDaftarTugas(daftarTugas)', 5)])])],
        catatan_seq='Ubah dan hapus hanya tersedia untuk tugas bersumber non-CeLOE milik Mahasiswa yang login. '
                    'Penghapusan tugas ikut menghapus sub-tugas dan pengingatnya. Prioritas dan kategori yang diisi '
                    'pada form yang sama diproses menurut Use Case #6. Pada aksi Tambah, idTugas masih kosong; pada aksi '
                    'Hapus tidak ada data form yang divalidasi.'),
    5: dict(
        parts=[('a', 'Mahasiswa', 'actor'), ('hal', ':HalamanDaftarTugas', 'boundary'),
               ('det', ':HalamanDetailTugas', 'boundary'), ('ctl', ':StatusTugasController', 'control'),
               ('tg', ':Tugas', 'entity')],
        seq=[('m', 'a', 'hal', 'bukaDaftarTugas()', 1), ('m', 'a', 'hal', 'pilihTugas(idTugas)', 2),
             ('m', 'a', 'det', 'pilihStatus(statusBaru)', 2),
             ('m', 'det', 'ctl', 'kirimStatus(idTugas, statusBaru)', 2),
             ('s', 'ctl', 'validasiStatus(statusBaru)', 3),
             ('alt', [('[3a: status tidak valid]', [
                 ('m', 'ctl', 'det', 'tampilkanPesan("Status tugas tidak valid")', 3)]),
                      ('[status valid]', [
                          ('m', 'ctl', 'tg', 'tugas = perbaruiStatus(idTugas, statusBaru)', 4),
                          ('m', 'ctl', 'hal', 'perbaruiTampilan(tugas)', 5),
                          ('m', 'a', 'hal', 'lihatStatusTerbaru()', 6)])])],
        catatan_seq='Operasi Tugas.perbaruiStatus() juga mencatat waktu selesai saat status menjadi Selesai. Waktu '
                    'selesai ini dipakai perhitungan ketepatan pada Use Case #12.'),
    6: dict(
        parts=[('a', 'Mahasiswa', 'actor'), ('frm', ':FormTugas', 'boundary'),
               ('ctl', ':PrioritasKategoriController', 'control'), ('tg', ':Tugas', 'entity'),
               ('hal', ':HalamanDaftarTugas', 'boundary')],
        seq=[('m', 'a', 'frm', 'bukaFormTugas()', 1), ('m', 'a', 'frm', 'pilihPrioritas(prioritas)', 2),
             ('m', 'a', 'frm', 'pilihKategori(kategori)', 3),
             ('m', 'frm', 'ctl', 'kirimPilihan(idTugas, prioritas, kategori)', 3),
             ('s', 'ctl', 'validasiPilihan(prioritas, kategori)', 4),
             ('alt', [('[4a: pilihan prioritas atau kategori tidak valid]', [
                 ('m', 'ctl', 'frm', 'tampilkanPesan("Pilihan tidak valid")', 4)]),
                 ('[pilihan valid]', [
                     ('m', 'ctl', 'tg', 'tetapkanPrioritas(idTugas, prioritas)', 5),
                     ('m', 'ctl', 'tg', 'tetapkanKategori(idTugas, kategori)', 5),
                     ('m', 'ctl', 'hal', 'tampilkanLabel(prioritas, kategori)', 6)])])],
        catatan_seq='Data tugas lain pada FormTugas diproses TugasController menurut Use Case #4. Untuk tugas baru, '
                    'idTugas belum ada saat validasi; TugasController menyimpan tugas setelah pilihan dinyatakan '
                    'valid, lalu prioritas dan kategori ditetapkan pada tugas tersebut. Untuk tugas '
                    'bersumber CeLOE, hanya prioritas dan kategori yang dapat diubah.'),
    7: dict(
        parts=[('a', 'Mahasiswa', 'actor'), ('sh', ':SheetPengingat', 'boundary'),
               ('ctl', ':PengingatController', 'control'), ('pi', ':Pengingat', 'entity'), ('tg', ':Tugas', 'entity'),
               ('nt', ':NotifikasiTugas', 'boundary'), ('det', ':HalamanDetailTugas', 'boundary')],
        seq=[('m', 'a', 'sh', 'aktifkanPengingat()', 1),
             ('m', 'sh', 'ctl', 'aktifkanPengingat(idTugas)', 1),
             ('m', 'ctl', 'tg', 'tenggat = ambilTenggat(idTugas)', 2),
             ('loop', '[setiap jenis pengingat yang belum lewat]', [
                 ('m', 'ctl', 'pi', 'jadwalkan(idTugas, jenis, tenggat)', 2)]),
             ('s', 'ctl', 'kirimPengingatJatuhTempo()', 3),
             ('m', 'ctl', 'pi', 'daftar = ambilJatuhTempo(sekarang)', 3),
             ('loop', '[setiap pengingat pada daftar]', [
                 ('m', 'ctl', 'tg', 'status = periksaStatus(idTugas)', 3),
                 ('alt', [('[3a: tugas sudah selesai]', [('m', 'ctl', 'pi', 'batalkan()', 3)]),
                          ('[tugas belum selesai]', [
                              ('m', 'ctl', 'nt', 'kirimNotifikasi(idTugas)', 4),
                              ('m', 'a', 'nt', 'terimaNotifikasi()', 5),
                              ('m', 'a', 'nt', 'bukaTugasTerkait()', 6),
                              ('m', 'nt', 'ctl', 'bukaTugas(idTugas)', 6),
                              ('m', 'ctl', 'det', 'tampilkanDetailTugas(idTugas)', 6)])])])],
        catatan_seq='Notifikasi dikirim ke perangkat melalui FCMGateway dan membawa idTugas, sehingga tugas terkait '
                    'dapat dibuka dari notifikasi. Operasi kirimPengingatJatuhTempo dipicu penjadwal server saat waktu pengingat tercapai, dan setiap '
                    'pengingat pada daftar memuat idTugas (subbab 3.4). '
                    'Eksepsi 3a mengakhiri use case untuk pengingat tersebut saja. Jika pengingat dinonaktifkan pada SheetPengingat, '
                    'PengingatController.nonaktifkanPengingat() membatalkan semua pengingat tugas itu yang belum terkirim; '
                    'aksi ini tidak digambar karena bukan langkah UCS-07.'),
    8: dict(
        parts=[('a', 'Mahasiswa', 'actor'), ('det', ':HalamanDetailTugas', 'boundary'),
               ('hal', ':HalamanSubTugas', 'boundary'), ('ctl', ':SubTugasController', 'control'),
               ('st', ':SubTugas', 'entity'), ('tg', ':Tugas', 'entity')],
        seq=[('m', 'a', 'det', 'bukaDetailTugas(idTugas)', 1),
             ('m', 'a', 'hal', 'tambahUbahTandaiSubTugas(aksi, data)', 2),
             ('m', 'hal', 'ctl', 'kirimSubTugas(idTugas, aksi, data)', 2),
             ('s', 'ctl', 'validasiSubTugas(aksi, data)', 3),
             ('alt', [('[3a: aksi Tambah/Ubah dan judul sub-tugas kosong]', [
                 ('m', 'ctl', 'hal', 'tampilkanPesan("Judul sub-tugas wajib diisi")', 3)]),
                      ('[masukan valid]', [
                          ('m', 'ctl', 'st', 'tambahSubTugas(idTugas, data) / ubahSubTugas(data) / tandaiSelesai(data)', 4),
                          ('m', 'ctl', 'st', 'selesai, total = hitungSelesaiDanTotal(idTugas)', 5),
                          ('m', 'ctl', 'tg', 'persentase = hitungPersentase(selesai, total)', 5),
                          ('m', 'ctl', 'det', 'tampilkanProgres(persentase)', 6),
                          ('m', 'a', 'det', 'lihatProgres()', 7)])])],
        catatan_seq='Persentase dihitung dari jumlah sub-tugas selesai dibagi total sub-tugas (subbab 3.4).'),
    9: dict(
        parts=[('a', 'Mahasiswa', 'actor'), ('hal', ':HalamanDaftarTugas', 'boundary'), ('flt', ':SheetFilter', 'boundary'),
               ('ctl', ':FilterTugasController', 'control'), ('tg', ':Tugas', 'entity'),
               ('kal', ':HalamanKalender', 'boundary')],
        seq=[('alt', [('[membuka daftar tugas]', [('m', 'a', 'hal', 'bukaDaftarTugas()', 1)]),
                      ('[membuka kalender]', [('m', 'a', 'kal', 'bukaKalender()', 1)])]),
             ('m', 'a', 'flt', 'pilihFilter(mataKuliah, rentangTenggat, prioritas)', 2),
             ('m', 'flt', 'ctl', 'terapkanFilter(mataKuliah, rentangTenggat, prioritas)', 3),
             ('m', 'ctl', 'tg', 'daftarTugas = filterTugas(idMahasiswa, mataKuliah, rentangTenggat, prioritas)', 3),
             ('alt', [('[3a: tidak ada tugas yang sesuai]', [
                 ('m', 'ctl', 'hal', 'tampilkanPesan("Tidak ada tugas yang sesuai")', 3)]),
                      ('[ada tugas yang sesuai]', [
                          ('s', 'ctl', 'urutkanBerdasarkanTenggat(daftarTugas)', 4),
                          ('m', 'ctl', 'hal', 'tampilkanHasil(daftarTugas)', 5),
                          ('m', 'ctl', 'kal', 'tampilkanKalender(daftarTugas)', 5),
                          ('m', 'a', 'hal', 'lihatHasilFilter()', 6)])])],
        catatan_seq='Jika filter dibuka dari HalamanKalender (tombol filter pada P11), urutan pesannya sama.'),
    10: dict(
        parts=[('a', 'Mahasiswa', 'actor'), ('ber', ':HalamanBeranda', 'boundary'),
               ('ctl', ':RekomendasiController', 'control'), ('tg', ':Tugas', 'entity'), ('mk', ':MataKuliah', 'entity'),
               ('dk', ':DetailKRS', 'entity'), ('rp', ':RekomendasiPrioritas', 'entity'),
               ('hal', ':HalamanRekomendasi', 'boundary')],
        seq=[('m', 'a', 'ber', 'pilihRekomendasiPrioritas()', 1),
             ('m', 'ber', 'ctl', 'buatRekomendasi(idMahasiswa)', 1),
             ('m', 'ctl', 'tg', 'daftarTugas = ambilTugasBelumSelesai(idMahasiswa)', 2),
             ('alt', [('[2a: tidak ada tugas yang belum selesai]', [
                 ('m', 'ctl', 'hal', 'tampilkanPesan("Belum ada tugas untuk direkomendasikan")', 2)]),
                 ('[ada tugas yang belum selesai]', [
                     ('loop', '[setiap tugas pada daftarTugas]', [
                         ('m', 'ctl', 'mk', 'skorS = hitungBobot(kodeMK)', 2),
                         ('m', 'ctl', 'dk', 'skorK = ambilTingkatKesulitan(idMahasiswa, kodeMK)', 2),
                         ('m', 'ctl', 'rp', 'daftarSkor[i] = hitungSkor(idTugas, tenggat, skorS, skorK)', 3)]),
                     ('m', 'ctl', 'rp', 'daftarRekomendasi = urutkanTugas(daftarSkor)', 4),
                     ('m', 'ctl', 'hal', 'tampilkanRekomendasi(daftarRekomendasi)', 5),
                     ('m', 'a', 'hal', 'tinjauRekomendasi()', 6)])])],
        catatan_seq='Nilai kodeMK dan tenggat berasal dari setiap tugas pada daftarTugas. Aturan skor dijelaskan '
                    'pada subbab 3.4. Perubahan urutan manual ditangani HalamanRekomendasi.aturUrutan() pada tampilan saja, '
                    'sehingga skor tidak berubah; aksi ini tidak digambar karena bukan langkah UCS-10.'),
    11: dict(
        parts=[('a', 'Ketua Kelompok', 'actor'), ('tb', ':HalamanTugasBesar', 'boundary'),
               ('sh', ':SheetTambahAnggota', 'boundary'),
               ('pb', ':HalamanPembagianSubTugas', 'boundary'), ('ctl', ':KelompokController', 'control'),
               ('mhs', ':Mahasiswa', 'entity'), ('kel', ':KelompokTugasBesar', 'entity'), ('st', ':SubTugas', 'entity')],
        seq=[('m', 'a', 'tb', 'bukaTugasBesar(idTugas)', 1), ('m', 'a', 'sh', 'masukkanNIM(nim)', 1),
             ('m', 'sh', 'ctl', 'kirimNIM(idTugas, nim)', 1),
             ('m', 'ctl', 'mhs', 'mahasiswa = verifikasiNIM(nim)', 2),
             ('alt', [('[2a: NIM anggota tidak terdaftar]', [
                 ('m', 'ctl', 'sh', 'tampilkanPesan("NIM anggota tidak ditemukan")', 2)]),
                      ('[NIM terdaftar]', [
                          ('m', 'ctl', 'kel', 'tambahAnggota(mahasiswa)', 3),
                          ('loop', '[setiap sub-tugas]', [
                              ('m', 'a', 'pb', 'pilihAnggota(idSubTugas, idAnggota)', 4)]),
                          ('m', 'pb', 'ctl', 'bagikanSubTugas(pembagian)', 5),
                          ('m', 'ctl', 'st', 'simpanPembagian(pembagian)', 5),
                          ('s', 'ctl', 'kirimPemberitahuan(pembagian)', 6),
                          ('m', 'ctl', 'kel', 'progres = tampilkanProgres()', 7),
                          ('m', 'ctl', 'tb', 'tampilkanProgres(progres)', 7),
                          ('m', 'a', 'tb', 'pantauProgres()', 8)])])],
        catatan_seq='Saat dibuka, HalamanTugasBesar memanggil KelompokController.muatTugasBesar(), yang memeriksa kategori dan '
                    'pemilik tugas lewat Tugas.periksaTugasBesar(), lalu menampilkan anggota dan progres yang sudah tersimpan. '
                    'Dari HalamanTugasBesar, Ketua Kelompok memilih Tambah via NIM (SheetTambahAnggota) dan Bagi '
                    'Sub-tugas (HalamanPembagianSubTugas). Isian pembagian memuat pasangan idSubTugas dan idAnggota. '
                    'Operasi tambahAnggota pada KelompokTugasBesar sekaligus membuat objek AnggotaKelompok. '
                    'Setelah pembagian disimpan, HalamanPembagianSubTugas menampilkan pesan “Pembagian tersimpan”. '
                    'Pemberitahuan penugasan dikirim melalui FCMGateway. Jika pemberitahuan itu diketuk, '
                    'KelompokController.bukaPenugasan() menampilkan HalamanSubTugas (P08).'),
    12: dict(
        parts=[('a', 'Mahasiswa', 'actor'), ('hal', ':HalamanAnalitik', 'boundary'), ('ctl', ':AnalitikController', 'control'),
               ('tg', ':Tugas', 'entity'), ('an', ':AnalitikTugas', 'entity')],
        seq=[('m', 'a', 'hal', 'bukaAnalitik()', 1), ('m', 'hal', 'ctl', 'buatRingkasan(idMahasiswa)', 1),
             ('m', 'ctl', 'tg', 'riwayatTugas = ambilRiwayatTugas(idMahasiswa)', 2),
             ('alt', [('[2a: data tugas belum tersedia]', [
                 ('m', 'ctl', 'hal', 'tampilkanPesan("Data belum cukup untuk dianalisis")', 2)]),
                      ('[data tersedia]', [
                          ('m', 'ctl', 'an', 'beban = hitungBebanMingguan(riwayatTugas)', 3),
                          ('m', 'ctl', 'an', 'ketepatan = hitungKetepatan(riwayatTugas)', 4),
                          ('m', 'ctl', 'hal', 'tampilkanRingkasan(beban, ketepatan)', 5),
                          ('m', 'a', 'hal', 'lihatRingkasan()', 6)])])],
        catatan_seq=None),
}


# Rincian rancangan yang tidak digambar pada sequence diagram ringkas, tetapi tetap menjadi bagian
# rancangan kelas (subbab 3.2 dan 3.3) dan algoritma (subbab 3.4): controller -> {kelas: [operasi]}.
RINCI = {
    'AuthController': {'Mahasiswa': ['simpanTokenPerangkat(tokenPerangkat)', 'getDataMahasiswa(username)'],
                       'SSOGateway': ['buatURLOtorisasi()', 'tukarToken(kode)'],
                       'HalamanProfilKRS': ['logout()'],
                       'AuthController': ['logout(idSesi)'],
                       'SesiLogin': ['akhiriSesi()']},
    'ProfilKRSController': {'SesiLogin': ['validasiSesi(idSesi)'],
                            'AkademikGateway': ['periksaIzinAkses(token)', 'ambilProfilDanKRS(nim)'],
                            'HalamanProfilKRS': ['aturTingkatKesulitan(kodeMK, nilai)'],
                            'ProfilKRSController': ['aturTingkatKesulitan(kodeMK, nilai)',
                                                    'ambilStatusSinkron(idMahasiswa)'],
                            'MataKuliah': ['simpanMataKuliah(kode, nama, sks)'],
                            'DetailKRS': ['simpanDetail(kodeMK)', 'aturTingkatKesulitan()'],
                            # ringkasan P03: waktu sinkronisasi CeLOE dan KRS
                            'HalamanBeranda': ['muatRingkasan()'],
                            'KRS': ['ambilWaktuSinkron(idMahasiswa)']},
    'AnalitikController': {'HalamanBeranda': ['muatRingkasan()']},
    'ImporCeLOEController': {'SesiLogin': ['validasiSesi(idSesi)'],
                             'CeLOEGateway': ['periksaIzinIntegrasi(token)', 'ambilTugas(daftarMK)']},
    'PengingatController': {'SheetPengingat': ['nonaktifkanPengingat()'],
                            'PengingatController': ['nonaktifkanPengingat(idTugas)'],
                            'Tugas': ['ambilTenggat(idTugas)'],
                            'Pengingat': ['ambilJatuhTempo(sekarang)', 'tandaiTerkirim()'],
                            'Mahasiswa': ['ambilTokenPerangkat(idMahasiswa)'],
                            'FCMGateway': ['kirimNotifikasi(tokenPerangkat, pesan)']},
    'SubTugasController': {'SubTugas': ['hitungSelesaiDanTotal(idTugas)']},
    'TugasController': {'Pengingat': ['batalkan()', 'jadwalkan(idTugas, jenis, tenggat)']},
    'KelompokController': {'HalamanTugasBesar': [],
                           'NotifikasiTugas': [],
                           'KelompokController': ['muatTugasBesar(idTugas)', 'bukaPenugasan(idTugas)'],
                           'Tugas': ['periksaTugasBesar(idTugas, idMahasiswa)'],
                           'AnggotaKelompok': ['buatAnggota(nim, peran)'],
                           'Mahasiswa': ['ambilTokenPerangkat(idMahasiswa)'],
                           'FCMGateway': ['kirimNotifikasi(tokenPerangkat, pesan)']},
}

# Operasi layar di luar langkah use case scenario, jadi tidak digambar pada sequence diagram: {layar: [operasi]}.
RINCI_LAYAR = {
    'HalamanKalender': ['tampilkanPesan(pesan)'],
    'HalamanRekomendasi': ['aturUrutan(urutanBaru)'],
    'HalamanPembagianSubTugas': ['tampilkanPesan(pesan)'],
    'HalamanSubTugas': ['tampilkanSubTugas(idTugas)'],
}
