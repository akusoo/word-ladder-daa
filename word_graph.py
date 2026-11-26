

from collections import defaultdict
from pathlib import Path

WORDS_FILE = Path(__file__).resolve().parent / "data" / "words.txt"


def load_words(length, path=WORDS_FILE):
    with open(path) as f:
        return [w for w in f.read().split() if len(w) == length]


def differ_by_one(a, b):
    diff = 0
    for x, y in zip(a, b):
        if x != y:
            diff += 1
            if diff > 1:
                return False
    return diff == 1


def build_graph_naive(words):
    graph = {w: [] for w in words}
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            if differ_by_one(words[i], words[j]):
                graph[words[i]].append(words[j])
                graph[words[j]].append(words[i])
    return graph


def build_graph(words):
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
    return sum(len(v) for v in graph.values()) // 2
