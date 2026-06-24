from indexer.storage import keyword_search, semantic_search, hybrid_search, init_db


GOLD_STANDARD = [
    {
        "query": "getting started",
        "relevant_files": ["docs\\getting-started.md"]
    },
    {
        "query": "API reference",
        "relevant_files": ["docs\\api-reference.md"]
    },
    {
        "query": "configuration options",
        "relevant_files": ["docs\\configuration.md"]
    },
    {
        "query": "installation steps",
        "relevant_files": ["docs\\installation.md"]
    },
    {
        "query": "search modes",
        "relevant_files": ["docs\\search-modes.md"]
    },
]

def precision_at_k(results: list, relevant: list, k: int) -> float:
    top_k = results[:k]
    hits = sum(1 for r in top_k if r["file_path"] in relevant)
    return hits / k

def recall_at_k(results: list, relevant: list, k: int) -> float:
    top_k = results[:k]
    hits = sum(1 for r in top_k if r["file_path"] in relevant)
    return hits / len(relevant)

def run_eval(k: int = 5):
    init_db()
    configs = {
        "BM25 only":     lambda q: keyword_search(q, limit=k),
        "Semantic only": lambda q: semantic_search(q, limit=k),
        "Hybrid (RRF)":  lambda q: hybrid_search(q, k=k),
    }

    print(f"\n{'Method':<20} {'Precision@'+str(k):<16} {'Recall@'+str(k)}")
    print("-" * 52)

    for name, search_fn in configs.items():
        p_scores, r_scores = [], []
        for item in GOLD_STANDARD:
            results = search_fn(item["query"])
            p_scores.append(precision_at_k(results, item["relevant_files"], k))
            r_scores.append(recall_at_k(results, item["relevant_files"], k))
        avg_p = sum(p_scores) / len(p_scores)
        avg_r = sum(r_scores) / len(r_scores)
        print(f"{name:<20} {avg_p:<16.3f} {avg_r:.3f}")

    print()

if __name__ == "__main__":
    run_eval(k=5)