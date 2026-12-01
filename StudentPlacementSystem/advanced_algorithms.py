from collections import deque, defaultdict
from math import log, sqrt


# ==========================================
# 1. HOPCROFT-KARP MAXIMUM BIPARTITE MATCHING
# ==========================================

def hopcroft_karp(graph, left_nodes):
    pair_u = {u: None for u in left_nodes}
    right_nodes = {v for values in graph.values() for v in values}
    pair_v = {v: None for v in right_nodes}
    distance = {}

    INF = float("inf")

    def bfs():
        queue = deque()
        found = INF

        for u in left_nodes:
            if pair_u[u] is None:
                distance[u] = 0
                queue.append(u)
            else:
                distance[u] = INF

        while queue:
            u = queue.popleft()

            if distance[u] < found:
                for v in graph.get(u, []):
                    next_u = pair_v[v]

                    if next_u is None:
                        found = distance[u] + 1
                    elif distance[next_u] == INF:
                        distance[next_u] = distance[u] + 1
                        queue.append(next_u)

        return found != INF

    def dfs(u):
        for v in graph.get(u, []):
            next_u = pair_v[v]

            if next_u is None or (
                distance.get(next_u, INF) == distance[u] + 1
                and dfs(next_u)
            ):
                pair_u[u] = v
                pair_v[v] = u
                return True

        distance[u] = INF
        return False

    matching = 0

    while bfs():
        for u in left_nodes:
            if pair_u[u] is None and dfs(u):
                matching += 1

    return matching, {
        u: v for u, v in pair_u.items() if v is not None
    }


# ==========================================
# 2. HUNGARIAN ALGORITHM - MINIMUM COST
# ==========================================

def hungarian_algorithm(cost):
    n = len(cost)

    if n == 0:
        return 0, []

    if any(len(row) != n for row in cost):
        raise ValueError("Cost matrix must be square")

    u = [0] * (n + 1)
    v = [0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [float("inf")] * (n + 1)
        used = [False] * (n + 1)

        while True:
            used[j0] = True
            i0 = p[j0]
            delta = float("inf")
            j1 = 0

            for j in range(1, n + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]

                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0

                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j

            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta

            j0 = j1

            if p[j0] == 0:
                break

        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1

            if j0 == 0:
                break

    assignment = [None] * n

    for j in range(1, n + 1):
        if p[j]:
            assignment[p[j] - 1] = j - 1

    total_cost = sum(
        cost[i][j] for i, j in enumerate(assignment)
    )

    return total_cost, assignment


# ==========================================
# 3. TF-IDF + COSINE SIMILARITY
# ==========================================

def tokenize(text):
    return [
        word.lower().strip(".,!?;:()[]{}")
        for word in text.split()
        if len(word.strip(".,!?;:()[]{}")) > 1
    ]


def tfidf_vectors(documents):
    tokenized = [tokenize(doc) for doc in documents]
    total = len(documents)

    vocabulary = set(
        word for document in tokenized for word in document
    )

    vectors = []

    for document in tokenized:
        vector = {}

        for word in vocabulary:
            tf = document.count(word) / max(1, len(document))
            df = sum(word in doc for doc in tokenized)
            idf = log((1 + total) / (1 + df)) + 1
            vector[word] = tf * idf

        vectors.append(vector)

    return vectors


def cosine_similarity(vector_a, vector_b):
    dot = sum(
        value * vector_b.get(word, 0)
        for word, value in vector_a.items()
    )

    norm_a = sqrt(sum(x*x for x in vector_a.values()))
    norm_b = sqrt(sum(x*x for x in vector_b.values()))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return round(dot / (norm_a * norm_b) * 100, 2)


def resume_job_similarity(resume, job_description):
    vectors = tfidf_vectors([resume, job_description])
    return cosine_similarity(vectors[0], vectors[1])


# ==========================================
# 4. TEST EXECUTION
# ==========================================

if __name__ == "__main__":

    print("\n--- HOPCROFT-KARP ---")

    graph = {
        "Student1": ["CompanyA", "CompanyB"],
        "Student2": ["CompanyA"],
        "Student3": ["CompanyB", "CompanyC"]
    }

    count, matches = hopcroft_karp(graph, list(graph))

    print("Maximum matching:", count)
    print("Assignments:", matches)

    print("\n--- HUNGARIAN ALGORITHM ---")

    cost = [
        [10, 5, 13],
        [3, 18, 9],
        [7, 6, 4]
    ]

    total, assignment = hungarian_algorithm(cost)

    print("Minimum total cost:", total)
    print("Assignments:", assignment)

    print("\n--- TF-IDF RESUME MATCHING ---")

    resume = "Python Java SQL machine learning data analysis"
    job = "Python SQL machine learning artificial intelligence"

    score = resume_job_similarity(resume, job)

    print("Resume-job similarity:", score, "%")
    print("\nALL ADVANCED ALGORITHM TESTS COMPLETED!")
