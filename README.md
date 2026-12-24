# revisi-SKPL-DPPL

Revisi dokumen SKPL Tel-UTask (SKPL-TUT-01) berdasarkan koreksi dosen dan audit konsistensi.

## Isi folder

- `SKPL_Tel-UTask_IF-49-08_RevisiB (1).docx`: SKPL Revisi B (24 November 2026), dokumen asli. Tidak diubah.
- `SKPL_Tel-UTask_IF-49-08_RevisiC.docx`: SKPL Revisi C, hasil revisi. Rincian perubahan ada di Daftar Perubahan dokumen.
- `DPPL_Tel-UTask_IF-49-08.docx`: DPPL Tel-UTask (DPPL-TUT-01), disusun dari SKPL Revisi C. Seluruh bab sudah terisi: Bab 1, Bab 2, subbab 3.1 (Realisasi Use Case #1–#12), 3.2 (diagram kelas entity), 3.3 (49 kelas), 3.4 (algoritma dan query), dan Bab 4 (matriks kerunutan). Sequence diagram dan class diagram sudah diperiksa ulang dengan skrip `cek_langkah.py`, `cek_konsistensi.py`, dan review subagent.
- `dppl-build/`: skrip pembangun DPPL. Isi dokumen ditulis di `konten_*.py` (`konten_bab3_4.py` untuk 3.2–3.4 dan Bab 4; daftar kelas diturunkan otomatis dari `data_uc.py` dan class diagram); data use case dan layar P01–P17 ada di `data_uc.py`, data sequence diagram di `data_seq.py`.
- `diagram/`: file sumber draw.io untuk diagram yang diubah pada Revisi C.
  - `UseCase_Tel-UTask.drawio`: use case diagram (Gambar 3.1).
  - `ActivityDiagram02_Sinkronisasi-Profil-dan-KRS.drawio`: activity diagram #2 (Gambar 3.3).
  - `ActivityDiagram03_Impor-Tugas-CeLOE.drawio`: activity diagram #3 (Gambar 3.4).
  - `ActivityDiagram06_Prioritas-dan-Kategori.drawio`: activity diagram #6 (Gambar 3.7).
  - `ActivityDiagram08_Sub-tugas.drawio`: activity diagram #8 (Gambar 3.9).
  - `ClassDiagram_Tel-UTask.drawio`: class diagram (Gambar 3.14). Gambar di SKPL diputar 90°.
  - `FlowMap_Tel-UTask.drawio`: flow-map (Gambar B.1).
- `arsip/`: dokumen lama. `Laporan Elisitasi ... .pdf` adalah versi pertama laporan elisitasi (5 narasumber dan survei Kano). SKPL mengacu ke laporan elisitasi versi lanjutan (10 narasumber), jadi PDF ini bukan sumber SKPL.

- `ui-design/`: rancangan antarmuka P01–P17 pada DPPL subbab 3.1. `build_ui.py` menulis tiap layar sebagai HTML ponsel 360 × 760 dp (folder `html/`), lalu merendernya menjadi PNG (folder `png/`) dengan Microsoft Edge headless. Label objek mengikuti `dppl-build/data_uc.py`. Mata kuliah, tugas, nama, dan NIM pada gambar hanyalah data contoh. Font Roboto disimpan di `fonts/` (lisensi Apache 2.0). Warna utama merah Telkom, label prioritas merah/oranye/hijau sesuai SKPL 4.1. Jalankan ulang dengan `python ui-design/build_ui.py`.
- `dppl/`: file sumber draw.io dan PNG untuk diagram DPPL (Gambar 2.1 arsitektur dan `SD01`–`SD12` sequence diagram use case #1–#12). Sequence diagram dibuat otomatis oleh `dppl-build/seqgen.py` dari `dppl-build/data_seq.py`; ubah datanya, bukan file .drawio-nya. Sequence diagram digambar ringkas sesuai contoh dosen: hanya aktor, halaman, satu controller, dan entity yang dipakai langsung; gateway dan sistem eksternal tidak digambar. Penanda `UCS n` / `UCS Xa` di tepi kiri diagram menunjukkan langkah use case scenario yang direalisasikan, sehingga bisa ditelusuri dua arah. Nilai balik ditulis `nilai = operasi()` (tanpa panah putus-putus). `cek_langkah.py` juga memeriksa bahwa setiap parameter pesan punya asal yang jelas. Setiap pesan diberi nomor langkah skenario utama (UCS), setiap eksepsi digambarkan sebagai fragmen alt berlabel `[Xa: ...]`, dan di bawah tiap diagram ada tabel pemetaan langkah ke nomor pesan. Diagram memakai activation bar sesuai materi Sequence Diagram, dan `cek_langkah.py` juga memeriksa aturan hubungan objek (Aktor-Boundary, Boundary-Control, Control-Control, Control-Entity). Arsitektur, semua sequence diagram, dan class diagram ditempatkan pada halaman landscape. Rincian rancangan yang tidak digambar (gateway, SesiLogin, operasi internal) dicatat di `RINCI` pada `data_seq.py` dan tetap masuk subbab 3.2 dan 3.3.

## Membangun ulang DPPL

Butuh Python 3 dan Microsoft Word (untuk memperbarui daftar isi).

```
python dppl-build/build.py <folder_sementara>
powershell -ExecutionPolicy Bypass -File dppl-build/finalize.ps1 -in <folder_sementara>\DPPL_mentah.docx -outDocx <path>\DPPL_Tel-UTask_IF-49-08.docx -outPdf <path>\DPPL.pdf
```

Uji konsistensi DPPL terhadap SKPL dan antarbagian dokumen dijalankan dari folder `dppl-build`. Skrip ini hanya membaca file. Ia mencetak temuan per kelompok. Bagian bertanda INFO adalah operasi entity baru yang perlu dimasukkan ke subbab 3.3:

```
cd dppl-build
python cek_konsistensi.py ../DPPL_Tel-UTask_IF-49-08.docx ../SKPL_Tel-UTask_IF-49-08_RevisiC.docx ../diagram/ClassDiagram_Tel-UTask.drawio ../dppl/Arsitektur_Tel-UTask.drawio
python cek_langkah.py .
```

Sampul, header, footer, dan style diambil dari `SKPL_Tel-UTask_IF-49-08_RevisiC.docx`. File SKPL tidak diubah.

## Ekspor ulang gambar diagram

Pakai draw.io Desktop:

```
draw.io.exe -x -f png -s 2 -o hasil.png diagram/NamaFile.drawio
```

Class diagram perlu diputar 90° berlawanan arah jarum jam sebelum dimasukkan ke SKPL.

## Paket kirim

- `kirim/DPPL_diagram_drawio.zip`: 14 file draw.io diagram DPPL (arsitektur, class diagram entity, SD01–SD12). `dppl/ClassDiagram_Entity_Tel-UTask.drawio` adalah class diagram perancangan (sumber Gambar 3.30), dibuat oleh `dppl-build/classgen.py`: kelas entity SKPL ditambah operasi dari sequence diagram dan rancangan controller, dengan tata letak yang dirapatkan.
- `kirim/DPPL_UI_untuk_Figma.zip`: layar P01–P17 dalam SVG (`ui-design/svg/`, dibuat oleh `node ui-design/build_figma_svg.mjs` dari `ui-design/html/`) untuk diimpor ke Figma, plus PNG acuan dan font. Format `.fig` tidak bisa ditulis di luar Figma.
