"""Bab 1 Pendahuluan dan Bab 2 Perancangan Global."""
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAMBAR_ARSITEKTUR = os.path.join(BASE, 'dppl', 'Arsitektur_Tel-UTask.png')


def bab1(d):
    d.page_break()
    d.h(1, 'Pendahuluan')

    # 1.1
    d.h(2, 'Tujuan Penulisan Dokumen')
    d.p('Dokumen Deskripsi Perancangan Perangkat Lunak (DPPL) ini menjabarkan rancangan perangkat lunak '
        'Tel-UTask, yaitu Sistem Manajemen Tugas Akademik dan Prioritas Deadline Terintegrasi Ekosistem '
        'Single Sign-On (SSO) dan CeLOE LMS Universitas Telkom. Rancangan disusun dari Spesifikasi '
        'Kebutuhan Perangkat Lunak (SKPL) Tel-UTask bernomor SKPL-TUT-01 Revisi C tanggal 12 Desember 2026.')
    d.p('DPPL ini menerjemahkan 12 kebutuhan fungsional (FR-01 sampai FR-12), 6 kebutuhan non-fungsional '
        '(NFR-01 sampai NFR-06), use case scenario, activity diagram, dan class diagram pada SKPL menjadi '
        'rancangan yang siap diimplementasikan. Isinya meliputi rencana lingkungan implementasi, arsitektur '
        'perangkat lunak, realisasi setiap use case (skenario, rancangan antarmuka, identifikasi objek, dan '
        'sequence diagram), diagram kelas keseluruhan, perancangan detil kelas, perancangan algoritma dan '
        'query, serta matriks kerunutan kebutuhan.')
    d.p('Dokumen ini digunakan oleh tim pengembang Tel-UTask sebagai acuan implementasi dan pengujian, '
        'serta oleh dosen pengampu untuk memeriksa kesesuaian rancangan dengan kebutuhan yang ditetapkan '
        'pada SKPL.')

    # 1.2
    d.h(2, 'Lingkup Masalah')
    d.p('Tel-UTask adalah aplikasi pendamping pengelolaan tugas bagi mahasiswa Universitas Telkom. '
        'Aplikasi ini mengumpulkan tugas perkuliahan, praktikum, dan tugas besar dalam satu tempat, '
        'membantu mahasiswa menyusun prioritas, mengingatkan tenggat, serta mempermudah koordinasi '
        'tugas kelompok. Lingkup perancangan pada DPPL ini mengikuti 12 kebutuhan fungsional SKPL berikut.')
    for t in ['autentikasi melalui SSO Tel-U (FR-01);',
              'sinkronisasi profil akademik dan KRS (FR-02);',
              'impor tugas dan tenggat dari CeLOE (FR-03);',
              'pencatatan tugas di luar CeLOE (FR-04);',
              'pembaruan status tugas (FR-05);',
              'penetapan prioritas dan kategori tugas (FR-06);',
              'pengingat berjenjang pada H-3 hari, H-1 hari, dan H-3 jam (FR-07);',
              'pengelolaan sub-tugas dan persentase penyelesaiannya (FR-08);',
              'filter daftar dan kalender tugas (FR-09);',
              'rekomendasi urutan pengerjaan (FR-10);',
              'koordinasi tugas besar oleh Ketua Kelompok (FR-11); dan',
              'analitik beban tugas mingguan dan ketepatan penyelesaian (FR-12).']:
        d.bullet(t)
    d.p('Rancangan mencakup aplikasi Android, server aplikasi, dan basis data Tel-UTask. Layanan SSO Tel-U, '
        'layanan data profil akademik dan KRS, CeLOE LMS, serta Firebase Cloud Messaging (FCM) diperlakukan '
        'sebagai sistem eksternal. DPPL ini hanya merancang antarmuka Tel-UTask ke layanan tersebut, bukan '
        'bagian dalam layanannya.', before=60)
    d.p('Administrator Sistem Akademik (UC-04) mengelola integrasi, hak akses, dan data semester di sisi '
        'server. Sesuai SKPL subbab 4.1, aplikasi Android tidak menyediakan layar administrator. Tel-UTask '
        'juga tidak menggantikan fungsi penilaian dan pengumpulan tugas resmi pada CeLOE.')
    d.p('Integrasi SSO, KRS, dan CeLOE bergantung pada izin akses dan antarmuka integrasi resmi dari kampus '
        '(SKPL subbab 2.5 dan 2.6). Karena itu, komunikasi dengan setiap layanan eksternal dibungkus dalam '
        'kelas gateway tersendiri, sehingga penyesuaian setelah spesifikasi antarmuka resmi tersedia cukup '
        'dilakukan pada kelas gateway tanpa mengubah controller dan entity.')

    # 1.3
    d.h(2, 'Definisi dan Istilah')
    d.p(f'Definisi, singkatan, dan istilah yang digunakan dalam dokumen ini dijelaskan pada {d.next_tabel()}. '
        'Istilah kebutuhan lainnya mengikuti Tabel 1.1 dan Lampiran A pada SKPL-TUT-01.')
    d.cap_tabel('Definisi, singkatan, dan istilah')
    rows = [
        ('DPPL', 'Deskripsi Perancangan Perangkat Lunak', 'Dokumen yang menjabarkan rancangan perangkat lunak berdasarkan SKPL.'),
        ('SKPL', 'Spesifikasi Kebutuhan Perangkat Lunak', 'Dokumen kebutuhan yang menjadi sumber DPPL ini, yaitu SKPL-TUT-01 Revisi C.'),
        ('Tel-UTask', '–', 'Nama aplikasi manajemen tugas akademik dan prioritas deadline yang dirancang dalam dokumen ini.'),
        ('SSO', 'Single Sign-On', 'Mekanisme autentikasi yang memungkinkan pengguna masuk ke layanan kampus dengan satu akun Tel-U.'),
        ('CeLOE', '–', 'Learning Management System (LMS) Universitas Telkom, sumber daftar tugas dan tenggat mata kuliah.'),
        ('KRS', 'Kartu Rencana Studi', 'Daftar mata kuliah yang diambil mahasiswa pada semester berjalan.'),
        ('NIM', 'Nomor Induk Mahasiswa', 'Nomor identitas mahasiswa, dipakai untuk memverifikasi anggota kelompok (FR-11).'),
        ('SKS', 'Satuan Kredit Semester', 'Bobot mata kuliah, salah satu faktor rekomendasi prioritas (FR-10).'),
        ('FR / NFR', 'Functional / Non-Functional Requirement', 'Kebutuhan fungsional (FR-01 sampai FR-12) dan non-fungsional (NFR-01 sampai NFR-06) pada SKPL.'),
        ('UC', 'User Class', 'Kode kelas pengguna (UC-01 sampai UC-04). Kode ini tidak sama dengan singkatan use case.'),
        ('UCS', 'Use Case Scenario', 'Kode skenario use case pada SKPL (UCS-01 sampai UCS-12).'),
        ('Use case #n', '–', 'Nomor use case pada DPPL. Nomor #1 sampai #12 sama dengan nomor FR dan UCS, misalnya Use Case #3 = FR-03 = UCS-03.'),
        ('Boundary', '–', 'Tipe kelas antarmuka, yaitu layar aplikasi, komponen antarmuka, atau penghubung ke sistem eksternal.'),
        ('Controller', '–', 'Tipe kelas pengendali yang menjalankan logika proses suatu use case.'),
        ('Entity', '–', 'Tipe kelas yang mewakili data yang disimpan di basis data.'),
        ('Gateway', '–', 'Kelas boundary di server yang membungkus komunikasi dengan satu layanan eksternal (SSO, data akademik, CeLOE, atau FCM).'),
        ('MVC', 'Model–View–Controller', 'Pola arsitektur yang memisahkan data (model), tampilan (view), dan logika pengendali (controller).'),
        ('Sequence diagram', '–', 'Diagram UML yang menggambarkan urutan pesan antarobjek dalam satu use case.'),
        ('REST API', 'Representational State Transfer Application Programming Interface', 'Antarmuka berbasis HTTP yang dipakai aplikasi Android untuk berkomunikasi dengan server.'),
        ('FCM', 'Firebase Cloud Messaging', 'Layanan Google untuk mengirim push notification ke perangkat Android.'),
        ('Token otorisasi', '–', 'Penanda hasil autentikasi SSO yang dipakai untuk membentuk sesi tanpa menyimpan password (NFR-01).'),
        ('HTTPS / TLS', 'Hypertext Transfer Protocol Secure / Transport Layer Security', 'Protokol komunikasi terenkripsi. Tel-UTask memakai TLS minimal versi 1.2 (NFR-02).'),
        ('ID Page', '–', 'Kode layar antarmuka pada DPPL ini (P01 sampai P17).'),
        ('Bottom sheet', '–', 'Panel yang muncul dari bawah layar, dipakai untuk filter, pengingat, dan tambah anggota.'),
    ]
    d.table(['No.', 'Istilah', 'Kepanjangan', 'Pengertian'],
            [[f'{k}.', a, b, c] for k, (a, b, c) in enumerate(rows, 1)],
            [600, 1700, 2560, 4500], sz=22, center_cols=(0,))

    # 1.4
    d.h(2, 'Referensi')
    d.p('Dokumen dan sumber yang diacu dalam penyusunan DPPL ini adalah sebagai berikut.', keep_next=True)
    for r in [
        'Afifah, M., Naufal, M., Wahyudi, M. Z. R., Dapiandri, M. I., & Mahesvara, N. D. Y. (2026). '
        'Spesifikasi Kebutuhan Perangkat Lunak Tel-UTask (SKPL-TUT-01), Revisi C. Program Studi S1 '
        'Informatika, Fakultas Informatika, Universitas Telkom.',
        'Afifah, M., Naufal, M., Wahyudi, M. Z. R., Dapiandri, M. I., & Mahesvara, N. D. Y. (2026). '
        'Laporan Elisitasi dan Spesifikasi Kebutuhan Fungsional Tel-UTask. Program Studi S1 Informatika, '
        'Fakultas Informatika, Universitas Telkom.',
        'Afifah, M., Naufal, M., Wahyudi, M. Z. R., Dapiandri, M. I., & Mahesvara, N. D. Y. (2026). '
        'Diagram Perancangan Tel-UTask: Arsitektur, Sequence Diagram, dan Class Diagram [Berkas draw.io]. '
        'Program Studi S1 Informatika, Fakultas Informatika, Universitas Telkom.',
        'Program Studi S1 Informatika, Fakultas Informatika, Universitas Telkom. (t.t.). Template Deskripsi '
        'Perancangan Perangkat Lunak (DPPL) Berorientasi Objek. Universitas Telkom.',
        'IEEE Standard for Information Technology—Systems Design—Software Design Descriptions, '
        'IEEE Std 1016-2009, Jul. 2009.',
        'Object Management Group, “OMG Unified Modeling Language (OMG UML), Version 2.5.1,” '
        'formal/17-12-05, Des. 2017.',
        'Google, “Firebase Cloud Messaging.” [Daring]. Tersedia: https://firebase.google.com/docs/cloud-messaging.',
        'Moodle, “Web service API functions.” [Daring]. Tersedia: https://docs.moodle.org/dev/Web_service_API_functions.',
        'D. Hardt, Ed., “The OAuth 2.0 Authorization Framework,” RFC 6749, IETF, Okt. 2012.',
        'T. Dierks dan E. Rescorla, “The Transport Layer Security (TLS) Protocol Version 1.2,” RFC 5246, '
        'IETF, Agu. 2008.',
    ]:
        d.ref(r)


def bab2(d):
    d.page_break()
    d.h(1, 'Perancangan Global')

    # 2.1
    d.h(2, 'Rencana Lingkungan Implementasi')
    d.p('Tel-UTask dirancang sebagai aplikasi client–server. Mahasiswa Reguler, Ketua Kelompok Tugas Besar, '
        'dan Ketua Kelas / Asisten Praktikum memakai aplikasi Android. Server aplikasi menjalankan logika '
        'bisnis, menyimpan data ke basis data, dan berkomunikasi dengan layanan eksternal kampus serta '
        'layanan notifikasi. Administrator Sistem Akademik tidak memakai aplikasi Android karena pengelolaan '
        'integrasi, hak akses, dan data semester dilakukan langsung pada server.')
    d.p(f'Rencana lingkungan implementasi mengikuti lingkungan operasi pada SKPL subbab 2.4 dan disajikan '
        f'pada {d.next_tabel()}.')
    d.cap_tabel('Rencana lingkungan implementasi Tel-UTask')
    d.table(['No.', 'Komponen', 'Lingkungan', 'Spesifikasi dan Peran'], [
        ['1.', 'Perangkat klien', 'Ponsel pintar atau tablet Android',
         'Android 8.0 (Oreo, API Level 26) sampai versi terbaru; prosesor quad-core 1,8 GHz; RAM minimal 2 GB; '
         'ruang penyimpanan kosong minimal 100 MB; koneksi internet Wi-Fi atau data seluler 4G/5G; Google Play '
         'Services aktif untuk menerima push notification.'],
        ['2.', 'Server aplikasi', 'Cloud Virtual Private Server (VPS) Linux',
         'Ubuntu Server 22.04 LTS; vCPU 2 core; RAM 4 GB; penyimpanan 50 GB SSD. Menjalankan layanan RESTful API, '
         'controller, gateway layanan eksternal, dan penjadwal pengingat.'],
        ['3.', 'Basis data', 'Basis data relasional pada server aplikasi',
         'Menyimpan seluruh entity pada diagram kelas, antara lain pengguna, sesi login, KRS, mata kuliah, tugas, '
         'sub-tugas, pengingat, dan kelompok tugas besar.'],
        ['4.', 'Layanan notifikasi', 'Firebase Cloud Messaging (FCM)',
         'Mengirim pengingat berjenjang dan pemberitahuan pembagian sub-tugas ke perangkat Android pengguna.'],
        ['5.', 'Layanan eksternal kampus', 'SSO Tel-U, layanan data profil akademik dan KRS, CeLOE LMS',
         'Sumber identitas pengguna, mata kuliah aktif, serta daftar tugas dan tenggat. Diakses melalui '
         'integrasi resmi yang diizinkan kampus.'],
        ['6.', 'Jaringan', 'Internet',
         'Seluruh komunikasi memakai HTTPS dengan TLS minimal versi 1.2 (NFR-02).'],
    ], [600, 1700, 2300, 4760], sz=22, center_cols=(0,))

    d.p('Arsitektur implementasi memakai pendekatan three-tier architecture sebagai berikut.', keep_next=True)
    d.numbered([
        '**Presentation Layer**, yaitu aplikasi Android yang memuat seluruh kelas boundary berupa layar '
        '(P01 sampai P17). Lapisan ini hanya menampilkan data dan meneruskan aksi pengguna ke server.',
        '**Application Layer**, yaitu server aplikasi yang memuat kelas controller dan kelas gateway. '
        'Seluruh validasi, perhitungan, dan integrasi dijalankan pada lapisan ini.',
        '**Data Layer**, yaitu basis data relasional yang menyimpan kelas entity.',
    ])
    d.p(f'Rancangan lingkungan juga disusun agar kebutuhan non-fungsional SKPL dapat dipenuhi. Keterkaitannya '
        f'dirangkum pada {d.next_tabel()}.', before=60)
    d.cap_tabel('Keterkaitan kebutuhan non-fungsional dengan rancangan lingkungan')
    d.table(['Kode', 'Kebutuhan Non-Fungsional', 'Keputusan Rancangan'], [
        ['NFR-01', 'Password SSO tidak boleh disimpan; autentikasi memakai token otorisasi standar.',
         'Login dilakukan pada halaman SSO resmi di web view (P02), sehingga kredensial dikirim langsung ke SSO. '
         'Server hanya menerima kode otorisasi, menukarnya dengan token melalui SSOGateway, lalu menyimpan sesi pada entity SesiLogin tanpa kolom password.'],
        ['NFR-02', 'Komunikasi terenkripsi HTTPS/TLS minimal versi 1.2.',
         'Aplikasi Android, server, dan seluruh gateway hanya membuka koneksi HTTPS dengan TLS minimal 1.2.'],
        ['NFR-03', 'Waktu respons beranda, pembaruan status, dan filter maksimal 2 detik untuk 500 pengguna '
                   'bersamaan, di luar waktu tunggu CeLOE.',
         'Filter dan pengurutan dijalankan dengan query basis data berindeks pada kolom pemilik tugas, tenggat, '
         'prioritas, dan mata kuliah. Impor CeLOE dipisahkan dari pemuatan beranda.'],
        ['NFR-04', 'Pengingat terkirim minimal 99% dengan deviasi maksimal 5 menit.',
         'Jadwal pengingat disimpan pada entity Pengingat. Penjadwal di server memeriksa pengingat jatuh tempo '
         'setiap menit dan mengirimnya melalui FCMGateway, lalu menandai status terkirim.'],
        ['NFR-05', 'Pengguna baru dapat mencatat tugas atau mengelola sub-tugas dalam kurang dari 1 menit.',
         'Form tugas (P06) ringkas, sub-tugas pada layar tersendiri (P08), dan pengingat pada bottom sheet (P09).'],
        ['NFR-06', 'Ketersediaan layanan (uptime) minimal 99% per bulan, di luar pemeliharaan terencana dan '
                   'gangguan layanan eksternal SSO maupun CeLOE.',
         'Server dijalankan pada VPS dengan pemantauan uptime dan jadwal pemeliharaan terencana. Layanan eksternal '
         'diakses melalui kelas gateway, sehingga gangguan SSO, data akademik, atau CeLOE hanya menggagalkan '
         'fitur terkait tanpa menghentikan layanan lain.'],
    ], [1000, 3400, 4960], sz=22, center_cols=(0,))

    # 2.2
    d.h(2, 'Deskripsi Arsitektur Perangkat Lunak')
    d.p('Arsitektur perangkat lunak Tel-UTask mengikuti pola Model–View–Controller (MVC) dengan pembagian '
        'kelas boundary, controller, dan entity. Boundary berupa layar berperan sebagai view, controller sebagai '
        'pengendali, dan entity sebagai model. Boundary berupa gateway di server bukan view, melainkan '
        'antarmuka ke sistem eksternal. Kelas entity diturunkan dari class diagram SKPL subbab 3.2.3, '
        'sedangkan kelas boundary dan controller ditambahkan pada tahap perancangan untuk merealisasikan '
        f'setiap use case. Gambaran arsitekturnya ditunjukkan pada {d.next_gambar()}.')
    d.p(f'Pembagian kelas pada setiap lapisan dirangkum pada {d.next_tabel()}, lalu dijelaskan per kelompok '
        'fungsi di bawah tabel.')
    d.cap_tabel('Pembagian kelas per lapisan arsitektur')
    d.table(['Lapisan', 'Tipe Kelas', 'Kelas'], [
        ['Presentation (aplikasi Android)', 'Boundary (layar)',
         'HalamanLogin, HalamanSSO, HalamanBeranda, HalamanProfilKRS, HalamanDaftarTugas, FormTugas, '
         'HalamanDetailTugas, HalamanSubTugas, SheetPengingat, SheetFilter, HalamanKalender, '
         'HalamanRekomendasi, HalamanTugasBesar, SheetTambahAnggota, HalamanPembagianSubTugas, '
         'HalamanAnalitik, NotifikasiTugas'],
        ['Application (server)', 'Controller',
         'AuthController, ProfilKRSController, ImporCeLOEController, TugasController, StatusTugasController, '
         'PrioritasKategoriController, PengingatController, SubTugasController, FilterTugasController, '
         'RekomendasiController, KelompokController, AnalitikController'],
        ['Application (server)', 'Boundary (antarmuka sistem eksternal)',
         'SSOGateway, AkademikGateway, CeLOEGateway, FCMGateway'],
        ['Data (basis data)', 'Entity',
         'Pengguna, Mahasiswa, Admin, KetuaKelompok, KetuaKelas, SesiLogin, KRS, DetailKRS, MataKuliah, Tugas, '
         'SubTugas, Pengingat, RekomendasiPrioritas, AnalitikTugas, KelompokTugasBesar, AnggotaKelompok'],
    ], [2200, 2200, 4960], sz=22)

    grup = [
        ('Pengguna dan Peran', [
            'Kelas **Pengguna** merupakan kelas abstrak yang menyimpan identitas dasar pengguna, yaitu ID, nama, '
            'dan email. Turunannya adalah **Mahasiswa** dan **Admin**.',
            'Kelas **Mahasiswa** menyimpan NIM, program studi, dan angkatan. Kelas **KetuaKelompok** dan '
            '**KetuaKelas** merupakan turunan Mahasiswa, sehingga keduanya mewarisi seluruh fungsi Mahasiswa '
            'Reguler dan menambahkan fungsi perannya masing-masing.',
            'Kelas **Admin** mewakili Administrator Sistem Akademik yang mengelola integrasi, hak akses, dan '
            'data semester di sisi server.',
        ]),
        ('Autentikasi dan Sinkronisasi Akademik', [
            '**HalamanLogin** menampilkan tombol “Login dengan SSO”, lalu **HalamanSSO** memuat halaman SSO '
            'resmi di web view, sehingga kredensial dikirim langsung ke SSO. **AuthController** menerima kode '
            'otorisasi, menukarnya dengan token melalui **SSOGateway**, menyimpan token perangkat pada entity '
            '**Mahasiswa**, dan menyimpan sesi pada entity **SesiLogin** tanpa password.',
            '**HalamanProfilKRS** menampilkan profil akademik, daftar mata kuliah aktif, dan pilihan tingkat '
            'kesulitan. **ProfilKRSController** mengambil data melalui **AkademikGateway**, lalu menyimpannya '
            'pada entity **Mahasiswa** (profil), **KRS**, **MataKuliah**, dan **DetailKRS**. Tingkat kesulitan '
            'bernilai awal 3 hanya untuk mata kuliah yang belum memiliki DetailKRS, sehingga sinkronisasi ulang '
            'tidak menimpa pilihan Mahasiswa.',
            '**ImporCeLOEController** mengambil tugas dan tenggat melalui **CeLOEGateway**, mencocokkannya '
            'dengan mata kuliah pengguna, lalu menyimpannya ke entity **Tugas** tanpa duplikasi.',
        ]),
        ('Pengelolaan Tugas', [
            '**HalamanDaftarTugas**, **FormTugas**, dan **HalamanDetailTugas** dipakai untuk melihat, menambah, '
            'mengubah, dan menghapus tugas.',
            '**TugasController** menangani tugas non-CeLOE dan menerima tombol Simpan pada **FormTugas**. Untuk tugas '
            'bersumber CeLOE, hanya prioritas dan kategori yang dapat diubah. '
            'Pilihan prioritas dan kategori pada form yang sama divalidasi dan disimpan oleh '
            '**PrioritasKategoriController**. '
            '**StatusTugasController** menangani perubahan status dan waktu selesai. Ketiganya membaca dan '
            'menulis entity **Tugas**.',
        ]),
        ('Pengingat, Sub-tugas, dan Filter', [
            '**SheetPengingat** dipakai untuk mengaktifkan dan menonaktifkan pengingat. **PengingatController** membuat jadwal '
            'pada entity **Pengingat**, sedangkan **TugasController** menjadwalkannya ulang jika tenggat tugas diubah. Penjadwal server mengirim notifikasi melalui **FCMGateway**. '
            'Token perangkat diambil dari entity **Mahasiswa**. Notifikasi tampil di perangkat sebagai '
            '**NotifikasiTugas**.',
            '**HalamanSubTugas** dan **SubTugasController** mengelola entity **SubTugas** serta menghitung '
            'persentase penyelesaian tugas.',
            '**SheetFilter**, **HalamanKalender**, dan **FilterTugasController** menyaring dan mengurutkan tugas '
            'berdasarkan mata kuliah, rentang tenggat, dan prioritas.',
        ]),
        ('Rekomendasi dan Analitik', [
            '**HalamanRekomendasi** menampilkan urutan pengerjaan. **RekomendasiController** mengambil tugas '
            'belum selesai, bobot SKS dari **MataKuliah**, dan tingkat kesulitan dari **DetailKRS**, lalu memakai '
            'entity **RekomendasiPrioritas** untuk menghitung skor dengan rumus weighted scoring pada SKPL '
            'subbab 4.5 dan mengurutkan tugas.',
            '**HalamanAnalitik** menampilkan ringkasan produktivitas. **AnalitikController** mengambil riwayat '
            'tugas, lalu memakai entity **AnalitikTugas** untuk menghitung beban tugas mingguan dan persentase '
            'ketepatan penyelesaian.',
        ]),
        ('Koordinasi Tugas Besar', [
            '**HalamanTugasBesar**, **SheetTambahAnggota**, dan **HalamanPembagianSubTugas** dipakai Ketua '
            'Kelompok untuk menambah anggota via NIM, membagikan sub-tugas, dan memantau progres.',
            '**KelompokController** memastikan tugas berkategori Tugas Besar dan dimiliki Ketua Kelompok melalui entity **Tugas**, '
            'memverifikasi NIM pada entity **Mahasiswa**, lalu memakai entity '
            '**KelompokTugasBesar** untuk menambah **AnggotaKelompok**, membagikan **SubTugas** kepada anggota, '
            'dan menampilkan progres. Pemberitahuan penugasan dikirim melalui **FCMGateway**.',
        ]),
        ('Antarmuka Sistem Eksternal', [
            '**SSOGateway**, **AkademikGateway**, **CeLOEGateway**, dan **FCMGateway** adalah kelas boundary di '
            'server yang membungkus komunikasi dengan layanan eksternal. Controller tidak memanggil layanan '
            'eksternal secara langsung, sehingga perubahan antarmuka resmi kampus cukup ditangani pada kelas '
            'gateway.',
        ]),
    ]
    for judul, paras in grup:
        d.subjudul(judul)
        for t in paras:
            d.p(t)
    # halaman landscape di akhir bab agar tidak menyisakan halaman yang hampir kosong
    import konten_bab3
    konten_bab3.sisip_diagram_landscape(d, GAMBAR_ARSITEKTUR, 'Arsitektur perangkat lunak Tel-UTask')
