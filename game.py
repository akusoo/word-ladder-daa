import argparse
import random
import time

from solvers import bfs, dfs, distances_from
from word_graph import build_graph, differ_by_one, load_words

DIFFICULTY = {"1": ("Mudah", 3, 4), "2": ("Sedang", 5, 6), "3": ("Sulit", 7, 10)}

_graph_cache = {}


def get_graph(length):
    if length not in _graph_cache:
        _graph_cache[length] = build_graph(load_words(length))
    return _graph_cache[length]


def ask(prompt, choices):
    while True:
        answer = input(prompt).strip()
        if answer in choices:
            return answer
        print(f"  Pilih salah satu: {', '.join(choices)}")


def make_puzzle(graph, min_steps, max_steps, rng):
    words = list(graph)
    for _ in range(1000):
        start = rng.choice(words)
        dist = distances_from(graph, start)
        candidates = [w for w, d in dist.items() if min_steps <= d <= max_steps]
        if candidates:
            goal = rng.choice(candidates)
            return start, goal, dist[goal]
    raise RuntimeError("Tidak menemukan soal dengan tingkat kesulitan ini.")


def play(rng):
    length = int(ask("Panjang kata (3/4/5): ", ["3", "4", "5"]))
    level = ask("Tingkat (1=Mudah, 2=Sedang, 3=Sulit): ", list(DIFFICULTY))
    name, lo, hi = DIFFICULTY[level]

    graph = get_graph(length)
    start, goal, optimal = make_puzzle(graph, lo, hi, rng)

    print(f"\n=== {name}: ubah '{start.upper()}' menjadi '{goal.upper()}' ===")
    print(f"Solusi terpendek: {optimal} langkah.")
    print("Perintah: hint | undo | menyerah\n")

    chain = [start]
    hints = 0
    while chain[-1] != goal:
        current = chain[-1]
        print("  " + " -> ".join(w.upper() for w in chain))
        guess = input(f"  [{len(chain) - 1}] kata berikutnya: ").strip().lower()

        if guess == "menyerah":
            path = bfs(graph, current, goal)["path"]
            print("\nSolusi dari posisimu (BFS):", " -> ".join(w.upper() for w in path))
            return
        if guess == "undo":
            if len(chain) > 1:
                chain.pop()
            continue
        if guess == "hint":
            path = bfs(graph, current, goal)["path"]
            hints += 1
            print(f"  Hint: coba '{path[1].upper()}' (sisa {len(path) - 1} langkah)")
            continue
        if len(guess) != length or not differ_by_one(current, guess):
            print("  ✗ Harus beda tepat satu huruf dari kata sebelumnya.")
            continue
        if guess not in graph:
            print("  ✗ Kata tidak ada di kamus.")
            continue
        chain.append(guess)

    steps = len(chain) - 1
    print("\n  " + " -> ".join(w.upper() for w in chain))
    print(f"\n🎉 Berhasil dalam {steps} langkah (optimal {optimal}), hint dipakai: {hints}.")
    if steps == optimal and hints == 0:
        print("   Sempurna! Sama dengan BFS.")


def solver_mode():
    start = input("Kata awal  : ").strip().lower()
    goal = input("Kata tujuan: ").strip().lower()
    if len(start) != len(goal):
        print("Panjang kedua kata harus sama.")
        return
    if len(start) not in (3, 4, 5):
        print("Kamus hanya berisi kata 3-5 huruf.")
        return

    graph = get_graph(len(start))
    for w in (start, goal):
        if w not in graph:
            print(f"'{w}' tidak ada di kamus.")
            return

    print()
    for name, algo in (("BFS", bfs), ("DFS", dfs)):
        t0 = time.perf_counter()
        result = algo(graph, start, goal)
        ms = (time.perf_counter() - t0) * 1000
        path = result["path"]
        print(f"--- {name} ---")
        if not path:
            print("  Tidak ada rantai kata yang menghubungkan.")
            continue
        shown = path if len(path) <= 12 else path[:6] + ["..."] + path[-5:]
        print("  " + " -> ".join(w.upper() for w in shown))
        print(f"  Langkah: {len(path) - 1} | Kata dikunjungi: {result['visited']} | Waktu: {ms:.2f} ms")


def main():
    parser = argparse.ArgumentParser(description="Word Ladder Game (BFS & DFS)")
    parser.add_argument("--seed", type=int, help="seed acak agar soal bisa diulang")
    rng = random.Random(parser.parse_args().seed)

    print("=" * 44)
    print("   WORD LADDER: ubah kata, satu huruf saja")
    print("=" * 44)
    while True:
        print("\n1. Main game\n2. Mode solver (BFS vs DFS)\n3. Keluar")
        choice = ask("Pilih: ", ["1", "2", "3"])
        if choice == "1":
            play(rng)
        elif choice == "2":
            solver_mode()
        else:
            print("Sampai jumpa!")
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nKeluar.")
