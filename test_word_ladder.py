import unittest

from solvers import bfs, dfs, distances_from
from word_graph import build_graph, build_graph_naive, differ_by_one, load_words

SMALL = ["cat", "cot", "cog", "dog", "bat", "bot", "bog", "xyz"]


def is_valid_ladder(path, graph):
    return all(w in graph for w in path) and all(
        differ_by_one(a, b) for a, b in zip(path, path[1:])
    )


class TestGraph(unittest.TestCase):
    def test_differ_by_one(self):
        self.assertTrue(differ_by_one("cold", "cord"))
        self.assertFalse(differ_by_one("cold", "cold"))
        self.assertFalse(differ_by_one("cold", "warm"))

    def test_naive_and_bucket_same(self):
        words = load_words(4)[:500]
        g1, g2 = build_graph_naive(words), build_graph(words)
        for w in words:
            self.assertEqual(sorted(g1[w]), sorted(g2[w]))

    def test_isolated_word(self):
        self.assertEqual(build_graph(SMALL)["xyz"], [])


class TestSearch(unittest.TestCase):
    def setUp(self):
        self.graph = build_graph(SMALL)

    def test_bfs_shortest(self):
        path = bfs(self.graph, "cat", "dog")["path"]
        self.assertEqual(len(path) - 1, 3)
        self.assertTrue(is_valid_ladder(path, self.graph))

    def test_dfs_valid_path(self):
        path = dfs(self.graph, "cat", "dog")["path"]
        self.assertEqual(path[0], "cat")
        self.assertEqual(path[-1], "dog")
        self.assertTrue(is_valid_ladder(path, self.graph))

    def test_not_connected(self):
        self.assertEqual(bfs(self.graph, "cat", "xyz")["path"], [])
        self.assertEqual(dfs(self.graph, "cat", "xyz")["path"], [])

    def test_same_word(self):
        self.assertEqual(bfs(self.graph, "cat", "cat")["path"], ["cat"])

    def test_bfs_never_longer_than_dfs_real_dictionary(self):
        graph = build_graph(load_words(4))
        dist = distances_from(graph, "cold")
        for goal in list(dist)[:200]:
            b = bfs(graph, "cold", goal)["path"]
            d = dfs(graph, "cold", goal)["path"]
            self.assertEqual(len(b) - 1, dist[goal])
            self.assertLessEqual(len(b), len(d))
            self.assertTrue(is_valid_ladder(d, graph))


if __name__ == "__main__":
    unittest.main()
