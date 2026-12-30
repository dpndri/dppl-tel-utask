# Tel-UTask

Dokumen analisis dan perancangan Tel-UTask, aplikasi manajemen tugas akademik untuk mahasiswa Telkom University. Aplikasi ini dirancang terhubung dengan SSO Tel-U dan CeLOE LMS, sehingga tugas kuliah, prioritas, dan deadline bisa dipantau di satu tempat.

Repo ini berisi dokumen dan rancangan, bukan kode aplikasinya.

<p>
  <img src="ui-design/png/P03_HalamanBeranda.png" width="200" alt="Halaman beranda">
  <img src="ui-design/png/P05_HalamanDaftarTugas.png" width="200" alt="Halaman daftar tugas">
  <img src="ui-design/png/P11_HalamanKalender.png" width="200" alt="Halaman kalender">
  <img src="ui-design/png/P16_HalamanAnalitik.png" width="200" alt="Halaman analitik">
</p>

## Dokumen

| Dokumen | File |
|---|---|
| SKPL (SKPL-TUT-01), Revisi C | [Word](SKPL_Tel-UTask_IF-49-08_RevisiC.docx), [PDF](SKPL.pdf) |
| DPPL (DPPL-TUT-01) | [Word](DPPL_Tel-UTask_IF-49-08.docx), [PDF](DPPL.pdf) |

## Use Case

1. Autentikasi SSO Tel-U
2. Sinkronisasi profil dan KRS
3. Impor tugas CeLOE
4. Pencatatan tugas non-CeLOE
5. Pembaruan status tugas
6. Prioritas dan kategori
7. Pengingat berjenjang
8. Sub-tugas
9. Filter daftar dan kalender
10. Rekomendasi prioritas
11. Koordinasi tugas besar
12. Analitik tugas

## Isi Repo

| Folder | Isi |
|---|---|
| `diagram/` | Diagram SKPL: use case, class, flow map, dan activity diagram #2, #3, #6, dan #8 (draw.io). Activity diagram lengkap ada di dokumen SKPL |
| `dppl/` | Diagram DPPL: arsitektur, class entity, dan 12 sequence diagram (draw.io dan PNG) |
| `ui-design/` | Rancangan 17 layar aplikasi (HTML, PNG, dan SVG) |
| `dppl-build/` | Skrip penyusun dokumen DPPL |

Nama, NIM, mata kuliah, dan tugas pada gambar layar hanya data contoh.

<details>
<summary><b>Membangun ulang DPPL</b></summary>
<br>

Perlu Windows, Python 3 dengan Pillow, Microsoft Word, dan draw.io desktop. Jika draw.io tidak terpasang di `%LOCALAPPDATA%\Programs\draw.io`, isi variabel lingkungan `DRAWIO` dengan path lengkap `draw.io.exe`. Ganti `<folder>` dengan path lengkap folder sementara dan `<repo>` dengan path lengkap repo ini.

```powershell
python dppl-build/build.py <folder>
powershell -ExecutionPolicy Bypass -File dppl-build/finalize.ps1 -in <folder>\DPPL_mentah.docx -outDocx <repo>\DPPL_Tel-UTask_IF-49-08.docx -outPdf <repo>\DPPL.pdf
```

Isi dokumen ada di `konten_*.py`, data use case di `data_uc.py`, dan data sequence diagram di `data_seq.py`. File `SD01`–`SD12` dibuat dari `data_seq.py`, jadi ubah datanya, bukan file draw.io-nya. `ClassDiagram_Tel-UTask_landscape.drawio` adalah versi mendatar dari class diagram SKPL, yang dipakai pada dokumen SKPL.

Periksa konsistensi DPPL dengan SKPL dan diagram:

```powershell
cd dppl-build
python cek_konsistensi.py ../DPPL_Tel-UTask_IF-49-08.docx ../SKPL_Tel-UTask_IF-49-08_RevisiC.docx ../diagram/ClassDiagram_Tel-UTask.drawio ../dppl/Arsitektur_Tel-UTask.drawio
python cek_langkah.py .
```

Buat ulang gambar layar (perlu Microsoft Edge; SVG juga perlu Node.js):

```powershell
python ui-design/build_ui.py
node ui-design/build_figma_svg.mjs
```

</details>

## Tim

Kelas IF-49-08, S1 Informatika, Telkom University:

- Mufidah Afifah
- Muhammad Naufal
- Muhammad Zehan Royyan Wahyudi
- Muhammad Irgie Dapiandri ([@dpndri](https://github.com/dpndri))
- Nyoman Deka Yatha Mahesvara
