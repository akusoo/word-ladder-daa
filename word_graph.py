"""
word_graph.py - Membangun graf kata untuk Word Ladder.

Model graf:
    - Vertex = setiap kata (panjang sama).
    - Edge   = dua kata yang berbeda tepat satu huruf.
      Contoh: cold - cord (huruf ke-3 berubah l -> r).
    Graf tidak berarah dan tidak berbobot, disimpan sebagai
    adjacency list: dict {kata: [tetangga, ...]}.

Ada dua cara membangun graf, dan keduanya dibandingkan di Evaluation.

1. build_graph_naive membandingkan semua pasangan kata.
   Ada n(n-1)/2 pasangan dan tiap perbandingan butuh O(L),
   jadi totalnya O(n^2 * L).

2. build_graph memakai bucket pola wildcard.
   Setiap kata dipecah jadi L pola dengan satu huruf diganti '_'.
   Contoh: cold -> _old, c_ld, co_d, col_
   Dua kata dengan pola yang sama pasti beda satu huruf, jadi kata
   cukup dikelompokkan per pola lalu anggota satu kelompok disambung.
   Biayanya O(n * L^2) untuk membuat pola, ditambah jumlah edge.
   Untuk 1.997 kata, cara ini sekitar 100 kali lebih cepat dari naive.
"""

from collections import defaultdict
from pathlib import Path

WORDS_FILE = Path(__file__).resolve().parent / "data" / "words.txt"


def load_words(length, path=WORDS_FILE):
    """Ambil semua kata dengan panjang tertentu dari file kamus."""
    with open(path) as f:
        return [w for w in f.read().split() if len(w) == length]


def differ_by_one(a, b):
    """True jika dua kata (panjang sama) berbeda tepat satu huruf."""
    diff = 0
    for x, y in zip(a, b):
        if x != y:
            diff += 1
            if diff > 1:
                return False
    return diff == 1


def build_graph_naive(words):
    """Cara sederhana: cek setiap pasangan kata. O(n^2 * L)."""
    graph = {w: [] for w in words}
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            if differ_by_one(words[i], words[j]):
                graph[words[i]].append(words[j])
                graph[words[j]].append(words[i])
    return graph


def build_graph(words):
    """Cara cepat dengan bucket pola wildcard. O(n * L^2 + E)."""
    buckets = defaultdict(list)
    for w in words:
        for i in range(len(w)):
            pattern = w[:i] + "_" + w[i + 1:]
            buckets[pattern].append(w)

    graph = {w: [] for w in words}
    for group in buckets.values():
        for a in group:
            for b in group:
                if a != b:
                    graph[a].append(b)
    return graph


def edge_count(graph):
    """Jumlah edge (tiap edge tercatat dua kali di graf tidak berarah)."""
    return sum(len(v) for v in graph.values()) // 2
