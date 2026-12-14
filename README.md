# Tugas Praktikum Teori Graph — TG02 & TG03

Dua aplikasi desktop berbasis **Python + Tkinter** untuk tugas praktikum mata kuliah Teori Graph (EF234304).

| Folder | Topik | Tugas Praktikum |
| --- | --- | --- |
| `TG02-LMIS` | Tree | **Largest Monotonically Increasing Subsequence (LMIS)** |
| `TG03-KnightTour` | Graph Traversals | **The Knight's Tour** (open tour & closed tour) |

## Kelompok C09

| NRP | Nama |
| --- | --- |
| 5025241123 | Cornelius Andika |
| 5025241248 | Al Jad Kaukabudduri Hardianto |
| 5025241265 | A. Wildan Kevin Assyaquai |

## Prasyarat

- Python 3.10 atau lebih baru (diuji pada Python 3.14).
- Tkinter, biasanya sudah termasuk dalam instalasi Python resmi.
  - Linux: `sudo apt install python3-tk`
  - Windows/macOS: bawaan installer python.org

Tidak ada dependensi pihak ketiga. Seluruh algoritma diimplementasikan dengan modul standar Python.

Aplikasi mengaktifkan **DPI awareness** di Windows sehingga teks dan garis tetap tajam pada display scaling 125% atau 150%.

## Menjalankan

Cara termudah: jalankan `run.bat` di masing-masing folder (Windows).

Atau lewat terminal:

```bash
py TG02-LMIS/main.py
py TG03-KnightTour/main.py
```

Jika perintah `py` tidak tersedia, gunakan `python`:

```bash
python TG02-LMIS/main.py
python TG03-KnightTour/main.py
```

## Testing

```bash
cd TG02-LMIS
py -m unittest -v

cd ../TG03-KnightTour
py -m unittest -v
```

## Struktur

```text
Tugas-Praktikum-TG02-TG03/
├── TG02-LMIS/
│   ├── main.py              # GUI Tkinter
│   ├── lmis.py              # algoritma DP O(n²) dan patience sorting O(n log n)
│   ├── ui_kit.py            # komponen tampilan (tombol, segmented control, status pill)
│   ├── test_lmis.py         # unit test
│   ├── run.bat
│   └── README.md
├── TG03-KnightTour/
│   ├── main.py              # GUI Tkinter + papan, timeline, dan animasi
│   ├── knight_tour.py       # solver Warnsdorff + backtracking
│   ├── ui_kit.py            # komponen tampilan yang sama
│   ├── test_knight_tour.py  # unit test
│   ├── run.bat
│   └── README.md
├── docs/
│   ├── tg02-lmis.png
│   ├── tg02-tree.png
│   ├── tg02-animation.png
│   ├── tg03-knight-tour.png
│   └── tg03-animation.png
└── README.md
```

## Ringkasan hasil

- **TG02**: dua metode penyelesaian (DP dan patience sorting) menghasilkan panjang LMIS yang sama pada seluruh pengujian acak; mendukung aturan strict/non-strict dan arah menaik/menurun.
- **TG03**: open tour ditemukan pada papan 5×5 sampai 12×12, dan closed tour pada papan genap mulai 6×6. Pada papan ganjil, sebagian kotak awal memang tidak punya open tour dan closed tour tidak mungkin ada; aplikasi langsung menampilkan alasannya.
