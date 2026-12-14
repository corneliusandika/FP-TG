# TG02 — Largest Monotonically Increasing Subsequence

![Tampilan aplikasi](../docs/tg02-lmis.png)

## Tujuan tugas

Mengimplementasikan program untuk menyelesaikan permasalahan **Largest Monotonically Increasing Subsequence (LMIS)** pada slide 3 materi TG02 Tree:

> Aplikasi tree untuk mencari largest monotonically increasing subsequence dari urutan bilangan:
> `4, 1, 13, 7, 0, 2, 8, 11, 3`

## Algoritma

Program menyediakan dua metode yang dapat dipilih dari GUI:

1. **Dynamic Programming O(n²)**
   - `dp[i]` = panjang LMIS yang berakhir di indeks `i`.
   - `dp[i] = 1 + max(dp[j])` untuk semua `j < i` yang memenuhi aturan monoton.
   - `previous[i]` menyimpan indeks pendahulu sehingga subsequence dapat direkonstruksi.

2. **Patience Sorting O(n log n)**
   - `tails[k]` menyimpan nilai terkecil di ujung subsequence panjang `k + 1`.
   - Posisi sisip dicari dengan `bisect_left` (strict) atau `bisect_right` (non-strict).
   - Rekonstruksi memakai array `previous`.

Kedua metode mendukung:

- **Aturan strict** (`<`) atau **non-strict** (`≤`).
- **Arah menaik** (increasing) atau **menurun** (decreasing).

### Hubungan dengan tree

Pohon pada slide berakar node kosong. Anak dari sebuah node adalah semua bilangan sesudahnya yang masih memenuhi aturan monoton, sehingga setiap jalur dari akar adalah satu subsequence dan jalur terdalam adalah LMIS. Pohon ini digambar di tab **Pohon**.

Jumlah node bisa mencapai 2^n, jadi panjang LMIS tetap dihitung dengan dua metode di atas. Pohon lengkap digambar jika memuat paling banyak 400 subsequence. Untuk deret yang lebih besar, hanya cabang menuju LMIS yang digambar (maksimal 30 jawaban).

### Semua jawaban

LMIS bisa lebih dari satu. Untuk deret di slide ada empat jawaban dengan panjang 4:

1. `4, 7, 8, 11`
2. `1, 7, 8, 11`
3. `1, 2, 8, 11`
4. `0, 2, 8, 11`

Program menghitung `longest[i]`, yaitu panjang terbesar subsequence yang dimulai dari indeks `i`, lalu menelusuri semua jalur yang mencapai panjang maksimum. Jawaban dibedakan berdasarkan indeks, dan paling banyak 200 jawaban pertama yang didaftar.

Array `previous` juga membentuk forest: setiap elemen menunjuk ke satu induk. Forest ini ada di tab **Predecessor**.

## Fitur

- Tampilan dashboard: header gelap, segmented control, kartu statistik, dan status pill.
- Input deret bilangan bebas, dipisahkan spasi, koma, atau titik koma; mendukung bilangan negatif.
- Tombol **Contoh** memuat deret dari slide, **Acak** membuat deret acak, **Hitung** menjalankan algoritma; perubahan opsi langsung menghitung ulang.
- Empat tab: **Grafik**, **Pohon**, **Predecessor**, dan **Langkah**.
- Tombol **«** dan **»** untuk berpindah antar jawaban LMIS yang sama panjang.
- **Grafik**: batang untuk seluruh deret, elemen LMIS disorot, jalur terpilih dihubungkan garis emas, dan tooltip saat kursor diarahkan ke batang.
- **Pohon**: pohon semua subsequence seperti di slide, dengan pilihan **Semua cabang** atau **Hanya LMIS**.
- **Animasi pohon**: tombol **▶**, **Mundur**, **Maju**, dan slider menumbuhkan pohon satu bilangan setiap langkah. Cabang baru berwarna hijau, disertai panjang terpanjang sementara.
- **Predecessor**: visualisasi forest dari array `previous`, penanda kedalaman d1–dn, jalur LMIS berwarna emas, dan tooltip berisi nilai, panjang, serta induk setiap node.
- **Langkah**: tabel `i`, nilai, `dp[i]`, indeks induk, dan keterangan; baris elemen LMIS disorot.
- **Ekspor** hasil, semua jawaban, dan tabel langkah ke file teks.
- **Unit test** mencakup contoh slide, nilai negatif, nilai sama, arah menurun, perbandingan kedua metode, pengujian acak terhadap implementasi referensi, serta pencocokan semua jawaban dan jumlah node pohon dengan brute force.

![Pohon semua subsequence](../docs/tg02-tree.png)

![Animasi pertumbuhan pohon](../docs/tg02-animation.png)

## Cara memakai

1. Jalankan `run.bat` atau `py main.py`.
2. Isi deret pada kolom **Deret bilangan**, misalnya `4, 1, 13, 7, 0, 2, 8, 11, 3`.
3. Pilih arah, aturan monoton, dan metode.
4. Tekan **Hitung** (atau Enter). Hasil, grafik, pohon, dan tabel langsung diperbarui.
5. Tekan **«** atau **»** untuk melihat jawaban lain, dan buka tab **Grafik**, **Pohon**, **Predecessor**, atau **Langkah** untuk melihat hasil dari sudut pandang berbeda.
6. Di tab **Pohon**, tekan **▶** untuk memutar animasi, atau **Mundur** dan **Maju** untuk berpindah satu langkah.
7. Tekan **Ekspor** untuk menyimpan hasil ke file `.txt`.

## Kompleksitas

| Metode | Waktu | Memori |
| --- | --- | --- |
| Dynamic Programming | O(n²) | O(n) |
| Patience Sorting | O(n log n) | O(n) |

## Struktur file

```text
TG02-LMIS/
├── main.py          # GUI Tkinter, tab Grafik/Pohon/Predecessor/Langkah
├── lmis.py          # implementasi algoritma dan parser input
├── ui_kit.py        # komponen tampilan yang dipakai bersama
├── test_lmis.py     # unit test
├── run.bat          # menjalankan aplikasi di Windows
└── README.md
```

## Menjalankan test

```bash
py -m unittest -v
```
