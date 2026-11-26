# Word Ladder Game (BFS & DFS)

 Quiz 2 mata kuliah EF234405 Design & Analysis of Algorithms.

How to play: ubah satu kata menjadi kata lain dengan mengganti satu huruf di tiap langkah. kata yang ada di tengah harus ada di kamus

```
COLD → CORD → CARD → WARD → WARM
```

## Algoritma

Kamus dimodelkan sebagai graf. Vertex-nya kata, edge-nya pasangan kata yang beda satu huruf

| Bagian | Algoritma | Kompleksitas |
|---|---|---|
| Membangun graf (naive) | Bandingkan semua pasangan kata | O(n² · L) |
| Membangun graf (bucket) | Kelompokkan per pola wildcard (`c_ld`) | O(n · L² + E) |
| Solusi terpendek, hint, pembuatan soal | BFS | O(V + E) |
| Pembanding | DFS | O(V + E), jalur belum tentu terpendek |

## Struktur

```
word_graph.py           membaca kamus, membangun graf (naive & bucket)
solvers.py              BFS, DFS, rekonstruksi jalur
game.py                 program utama (game + mode solver)
benchmark.py            eksperimen evaluasi, hasil ke results/
test_word_ladder.py     unit test
data/words.txt          4.360 kata Inggris umum (3-5 huruf)
tools/make_wordlist.py  pembuat data/words.txt (sudah dijalankan, tidak perlu diulang)
```

## Menjalankan

```bash
pip install -r requirements.txt
python game.py
python benchmark.py
python -m unittest -v
```

## Hasil singkat (300 pasangan kata acak)

| Panjang kata | Rata-rata langkah BFS | Rata-rata langkah DFS | DFS optimal |
|---|---|---|---|
| 3 huruf | 3.6 | 338.1 | 0% |
| 4 huruf | 5.7 | 574.3 | 3.7% |
| 5 huruf | 14.3 | 76.9 | 30.7% |

Untuk 1.997 kata lima huruf, metode bucket membangun graf dalam 2,7 ms. Metode naive butuh 288 ms
