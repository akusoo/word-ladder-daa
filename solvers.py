from collections import deque


def reconstruct_path(parent, goal):
    if goal not in parent:
        return []
    path = []
    node = goal
    while node is not None:
        path.append(node)
        node = parent[node]
    return path[::-1]


def bfs(graph, start, goal):
    parent = {start: None}
    queue = deque([start])
    visited = 0

    while queue:
        word = queue.popleft()
        visited += 1
        if word == goal:
            break
        for nxt in graph[word]:
            if nxt not in parent:
                parent[nxt] = word
                queue.append(nxt)

    return {"path": reconstruct_path(parent, goal), "visited": visited}


def dfs(graph, start, goal):
    parent = {start: None}
    stack = [start]
    done = set()
    visited = 0

    while stack:
        word = stack.pop()
        if word in done:
            continue
        done.add(word)
        visited += 1
        if word == goal:
            break
        for nxt in graph[word]:
            if nxt not in done:
                parent[nxt] = word
                stack.append(nxt)

    return {"path": reconstruct_path(parent, goal), "visited": visited}


def distances_from(graph, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        word = queue.popleft()
        for nxt in graph[word]:
            if nxt not in dist:
                dist[nxt] = dist[word] + 1
                queue.append(nxt)
    return dist
