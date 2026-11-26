
import csv
import random
import statistics
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg") 
import matplotlib.pyplot as plt

from solvers import bfs, dfs, distances_from
from word_graph import build_graph, build_graph_naive, edge_count, load_words

RESULTS = Path(__file__).resolve().parent / "results"
SEED = 2026
PAIRS = 300


def timed(func, *args):
    t0 = time.perf_counter()
    result = func(*args)
    return result, (time.perf_counter() - t0) * 1000


def experiment_graph_build():
    print("\n[Eksperimen 1] Membangun graf: naive vs bucket")
    words = load_words(5)
    rng = random.Random(SEED)
    rng.shuffle(words)

    rows = []
    for n in (250, 500, 1000, 1500, len(words)):
        subset = words[:n]
        g1, t_naive = timed(build_graph_naive, subset)
        g2, t_bucket = timed(build_graph, subset)
        assert edge_count(g1) == edge_count(g2)
        rows.append({"n": n, "edges": edge_count(g2),
                     "naive_ms": round(t_naive, 2), "bucket_ms": round(t_bucket, 2),
                     "speedup": round(t_naive / t_bucket, 1)})

    _print_table(rows)
    _write_csv("graph_build.csv", rows)

    plt.figure(figsize=(6, 4))
    plt.plot([r["n"] for r in rows], [r["naive_ms"] for r in rows], "o-", label="Naive O(n²L)")
    plt.plot([r["n"] for r in rows], [r["bucket_ms"] for r in rows], "s-", label="Bucket O(nL²+E)")
    plt.xlabel("Jumlah kata (n)")
    plt.ylabel("Waktu (ms)")
    plt.title("Waktu membangun graf kata (5 huruf)")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(RESULTS / "graph_build.png", dpi=150)
    plt.close()


def random_connected_pairs(graph, count, rng):
    words = [w for w in graph if graph[w]]
    pairs = []
    while len(pairs) < count:
        start = rng.choice(words)
        reachable = [w for w in distances_from(graph, start) if w != start]
        if reachable:
            pairs.append((start, rng.choice(reachable)))
    return pairs


def experiment_search():
    print(f"\n[Eksperimen 2] BFS vs DFS ({PAIRS} pasangan acak per panjang kata)")
    rng = random.Random(SEED)
    summary, raw = [], []

    for length in (3, 4, 5):
        graph = build_graph(load_words(length))
        pairs = random_connected_pairs(graph, PAIRS, rng)
        stats = {"bfs": {"len": [], "vis": [], "ms": []},
                 "dfs": {"len": [], "vis": [], "ms": []}}
        dfs_optimal = 0

        for start, goal in pairs:
            rb, tb = timed(bfs, graph, start, goal)
            rd, td = timed(dfs, graph, start, goal)
            lb, ld = len(rb["path"]) - 1, len(rd["path"]) - 1
            assert lb <= ld
            dfs_optimal += lb == ld
            for key, r, t, l in (("bfs", rb, tb, lb), ("dfs", rd, td, ld)):
                stats[key]["len"].append(l)
                stats[key]["vis"].append(r["visited"])
                stats[key]["ms"].append(t)
            raw.append({"length": length, "start": start, "goal": goal,
                        "bfs_steps": lb, "dfs_steps": ld,
                        "bfs_visited": rb["visited"], "dfs_visited": rd["visited"],
                        "bfs_ms": round(tb, 4), "dfs_ms": round(td, 4)})

        for key in ("bfs", "dfs"):
            s = stats[key]
            summary.append({"length": length, "V": len(graph), "E": edge_count(graph),
                            "algo": key.upper(),
                            "avg_steps": round(statistics.mean(s["len"]), 1),
                            "max_steps": max(s["len"]),
                            "avg_visited": round(statistics.mean(s["vis"]), 1),
                            "avg_ms": round(statistics.mean(s["ms"]), 3),
                            "optimal_%": 100.0 if key == "bfs"
                            else round(100 * dfs_optimal / PAIRS, 1)})

    _print_table(summary)
    _write_csv("search.csv", raw)
    _write_csv("search_summary.csv", summary)

    labels = [f"{r['length']} huruf" for r in summary if r["algo"] == "BFS"]
    for metric, ylabel, fname, title in (
        ("avg_steps", "Rata-rata langkah", "path_length.png", "Panjang jalur: BFS vs DFS"),
        ("avg_visited", "Rata-rata kata dikunjungi", "visited.png", "Kata dikunjungi: BFS vs DFS"),
    ):
        bfs_vals = [r[metric] for r in summary if r["algo"] == "BFS"]
        dfs_vals = [r[metric] for r in summary if r["algo"] == "DFS"]
        x = range(len(labels))
        plt.figure(figsize=(6, 4))
        plt.bar([i - 0.2 for i in x], bfs_vals, width=0.4, label="BFS")
        plt.bar([i + 0.2 for i in x], dfs_vals, width=0.4, label="DFS")
        plt.xticks(list(x), labels)
        plt.ylabel(ylabel)
        plt.title(title)
        plt.legend()
        plt.grid(axis="y", alpha=0.3)
        plt.tight_layout()
        plt.savefig(RESULTS / fname, dpi=150)
        plt.close()


def _print_table(rows):
    keys = list(rows[0])
    widths = [max(len(str(k)), *(len(str(r[k])) for r in rows)) for k in keys]
    print(" | ".join(str(k).ljust(w) for k, w in zip(keys, widths)))
    print("-+-".join("-" * w for w in widths))
    for r in rows:
        print(" | ".join(str(r[k]).ljust(w) for k, w in zip(keys, widths)))


def _write_csv(name, rows):
    with open(RESULTS / name, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    experiment_graph_build()
    experiment_search()
    print(f"\nHasil disimpan di folder {RESULTS.name}/")
