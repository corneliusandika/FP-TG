# TG03 — The Knight's Tour

![Tampilan aplikasi](../docs/tg03-knight-tour.png)

## Tujuan tugas

Mengimplementasikan program **The Knight's Tour** pada papan catur 8×8:

- Bidak kuda mengunjungi setiap kotak tepat satu kali.
- **Open tour**: perjalanan berakhir di kotak mana pun.
- **Closed tour**: perjalanan berakhir pada kotak yang masih menyerang (bertetangga secara gerakan kuda dengan) kotak awal.
- Rute perjalanan ditampilkan pada papan.

## Algoritma

Solver menggunakan **Warnsdorff's rule** dengan **backtracking**:

1. Dari posisi kuda, hitung jumlah langkah lanjutan yang masih tersedia untuk setiap kandidat.
2. Urutkan kandidat dari jumlah langkah lanjutan paling sedikit (Warnsdorff).
3. Telusuri kandidat secara DFS; lakukan backtracking bila jalan buntu.
4. Pencarian dibatasi oleh batas waktu dan jumlah node agar GUI tetap responsif.

Strategi tie-breaking yang dicoba:

- jarak ke pusat papan (dekat/jauh),
- jarak ke titik awal (dekat/jauh),
- pengacakan dengan beberapa seed.

### Penanganan closed tour

Closed tour adalah sebuah siklus. Agar tetap bisa dimulai dari kotak yang dipilih pengguna, solver mencari siklus dari titik awal yang heuristiknya bagus (area pusat), lalu **memutar siklus** tersebut sehingga elemen pertama adalah kotak pilihan pengguna. Rotasi siklus tetap menghasilkan closed tour yang valid.

Rute hasil solver selalu divalidasi:

- memuat seluruh `n²` kotak,
- tidak ada kotak yang dikunjungi dua kali,
- setiap langkah adalah gerakan kuda yang sah,
- untuk closed tour, kotak terakhir bertetangga dengan kotak awal.

## Fitur

- Tampilan dashboard: header gelap, segmented control, kartu statistik, status pill, dan timeline animasi.
- Papan dapat diubah ukurannya dari **5×5 sampai 12×12**.
- Posisi awal dapat dipilih dengan **klik kotak** atau tombol **Acak**; ditampilkan dalam koordinat baris/kolom dan notasi papan (mis. `a8`).
- Mode **Open tour** dan **Closed tour**.
- **Timeline animasi**: play/pause, langkah mundur/maju, slider untuk menggeser posisi langkah, dan pengaturan kecepatan 30–500 ms.
- **Penanda kuda**: saat animasi berjalan, kotak aktif ditandai bidak kuda; nomor langkah sebelumnya tetap terlihat.
- **Toggle Nomor** dan **Toggle Rute** untuk menyembunyikan angka atau garis rute agar papan lebih bersih.
- Tombol **Rute lain** mencari rute berbeda dari kotak awal yang sama. Rute yang sudah pernah muncul tidak diulang, termasuk closed tour yang hanya dibaca terbalik.
- Statistik hasil: status, jumlah gerakan (63 untuk open tour 8×8, 64 untuk closed tour), waktu komputasi, jumlah node, strategi yang berhasil, dan badge **Rute valid**.
- Selama pencarian, status menampilkan durasi berjalan sehingga GUI tetap responsif.
- Rute digambar dengan titik awal dan panah di ujungnya. Pada closed tour, garis magenta menunjukkan langkah kembali ke kotak awal.
- Penanda visual: kotak awal hijau, kotak akhir merah, nomor urutan langkah, garis rute, dan legenda warna.
- **Ekspor** papan bernomor dan daftar rute ke file teks.
- **Unit test** memeriksa validitas open tour, closed tour, gerakan kuda, papan 4×4 tanpa solusi, semua kotak awal untuk ukuran 5–10, rute lain yang tidak berulang, dan penolakan closed tour pada papan ganjil.

![Animasi dengan penanda kuda](../docs/tg03-animation.png)

## Cara memakai

1. Jalankan `run.bat` atau `py main.py`.
2. Pilih ukuran papan dan mode tour.
3. Klik kotak awal pada papan (atau tekan **Acak**).
4. Tekan **Cari Rute**.
5. Tekan **Rute lain** untuk melihat rute berbeda dari kotak yang sama.
6. Gunakan timeline untuk memutar animasi: **▶/❚❚**, tombol **«** dan **»**, atau geser slider langkah. Atur kecepatan dengan slider **Kecepatan**.
7. Gunakan toggle **Nomor** dan **Rute** untuk mengatur tampilan papan.
8. Tekan **Ekspor** untuk menyimpan hasil ke file `.txt`.

## Catatan

- Papan minimal 5×5; papan 4×4 tidak memiliki knight's tour.
- Closed tour hanya mungkin pada papan berukuran genap.
- Pada papan ganjil, open tour hanya ada jika kuda mulai dari kotak yang sewarna dengan kotak sudut. Kuda selalu berpindah warna, sedangkan warna kotak sudut lebih banyak satu. Program langsung memberi tahu jika kotak awal tidak memungkinkan.
- **Rute lain** memakai Warnsdorff dengan urutan acak, jadi tidak mendaftar semua rute yang ada. Pada papan kecil, program bisa berhenti menemukan rute baru setelah beberapa puluh rute.
- Batas waktu pencarian di GUI adalah 12 detik. Pada pengujian dari semua kotak awal untuk ukuran 5–12, setiap rute yang mungkin ditemukan dalam waktu kurang dari 1 detik.

## Struktur file

```text
TG03-KnightTour/
├── main.py              # GUI Tkinter, papan, timeline, animasi, ekspor
├── knight_tour.py       # solver Warnsdorff + backtracking dan validasi
├── ui_kit.py            # komponen tampilan yang dipakai bersama
├── test_knight_tour.py  # unit test
├── run.bat              # menjalankan aplikasi di Windows
└── README.md
```

## Menjalankan test

```bash
py -m unittest -v
```
