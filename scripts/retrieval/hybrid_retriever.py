import os
import re
import json
import numpy as np
from tqdm import tqdm
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, util
from pathlib import Path

from graph_filter import extract_entities_from_query, GraphFilter

# --- Absolute paths relative to project root ---
BASE_DIR = Path(__file__).resolve().parents[2]   # -> legalRAG/
DATA_PATH = BASE_DIR / "data" / "processed" / "ipc302_cases_hybrid.json"
SAVE_PATH = BASE_DIR / "data" / "processed" / "retrieved_results.json"


def load_cases(path=DATA_PATH):
    if not os.path.exists(path):
        raise FileNotFoundError(f"❌ Dataset not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def prepare_corpus(cases):
    ids, texts, meta = [], [], []
    for c in cases:
        ids.append(c.get("case_id"))
        texts.append(c.get("text", ""))
        meta.append({
            "id": c.get("case_id"),
            "name": c.get("case_name", "Unknown"),
            "year": c.get("year", "Unknown"),
            "court": c.get("court", "Unknown")
        })
    return ids, texts, meta

def lexical_search(corpus, query):
    tokenized_corpus = [doc.split() for doc in corpus]
    bm25 = BM25Okapi(tokenized_corpus)
    scores = bm25.get_scores(query.split())
    return np.array(scores)


def semantic_search(corpus, query, model):
    query_emb = model.encode(query, convert_to_tensor=True)
    doc_embs = model.encode(corpus, convert_to_tensor=True, show_progress_bar=False)
    scores = util.cos_sim(query_emb, doc_embs)[0].cpu().numpy()
    return scores, doc_embs


def adaptive_fusion(bm25_scores, sem_scores, query, graph_degrees=None, alpha=0.1):
    """Adaptive fusion based on query type and graph reinforcement."""
    # Normalize
    b = (bm25_scores - np.min(bm25_scores)) / (np.ptp(bm25_scores) + 1e-12)
    s = (sem_scores - np.min(sem_scores)) / (np.ptp(sem_scores) + 1e-12)

    # Query-type adaptive weighting
    q_lower = query.lower()
    if re.search(r'section\s*\d+', q_lower):
        w_b, w_s = 0.7, 0.3       # Statute-based query
    elif any(k in q_lower for k in ['difference', 'interpretation', 'principle']):
        w_b, w_s = 0.4, 0.6       # Conceptual query
    else:
        w_b, w_s = 0.5, 0.5       # Default balanced

    raw = w_b * b + w_s * s

    # Graph-based reinforcement
    if graph_degrees is None:
        graph_degrees = np.zeros_like(raw)
    g = 1 + alpha * np.log1p(graph_degrees)
    fused = raw * g
    return fused


def diversity_rerank(embeddings, scores, beta=0.2, top_k=10):
    """Re-rank to ensure diversity using cosine similarity penalty."""
    idx_sorted = np.argsort(scores)[::-1]
    selected, final_scores = [], scores.copy()

    for i in idx_sorted:
        if len(selected) >= top_k:
            break
        penalty = 0
        for j in selected:
            sim = util.cos_sim(embeddings[i], embeddings[j]).item()
            penalty = max(penalty, sim)
        final_scores[i] -= beta * penalty
        selected.append(i)

    return np.argsort(final_scores)[::-1], final_scores

def get_cases_from_graph(query):
    entities = extract_entities_from_query(query)
    gf = GraphFilter()
    case_ids = gf.search_cases(entities)
    gf.close()
    return case_ids


def hybrid_retrieve(query):
    print("\n🔍 Loading dataset...")
    cases = load_cases()
    ids, texts, meta = prepare_corpus(cases)

    # Step 1 — Graph Filter
    print("\n🧠 Querying graph for relevant case IDs...")
    graph_case_ids = get_cases_from_graph(query)

    if graph_case_ids:
        filtered_indices = [i for i, cid in enumerate(ids) if cid in graph_case_ids]
        corpus_texts = [texts[i] for i in filtered_indices]
        corpus_meta = [meta[i] for i in filtered_indices]
        graph_degrees = np.array([5.0] * len(corpus_texts))  # placeholder degree values
        print(f"✅ Using {len(corpus_texts)} graph-filtered cases for retrieval.\n")
    else:
        corpus_texts, corpus_meta = texts, meta
        graph_degrees = np.zeros(len(corpus_texts))
        print("⚠️ No graph matches found — using full corpus.\n")

    # Step 2 — Compute lexical & semantic scores
    bm25_scores = lexical_search(corpus_texts, query)
    model = SentenceTransformer("all-MiniLM-L6-v2")
    sem_scores, embeddings = semantic_search(corpus_texts, query, model)

    # Step 3 — Adaptive Fusion
    fused_scores = adaptive_fusion(bm25_scores, sem_scores, query, graph_degrees)

    # Step 4 — Diversity-aware re-ranking
    ranked_idx, reranked_scores = diversity_rerank(embeddings, fused_scores, beta=0.2, top_k=10)

    # Step 5 — Display
    print("\n📈 Top Retrieved Cases (HFA-R):\n" + "-" * 60)
    for rank, i in enumerate(ranked_idx[:5], 1):
        m = corpus_meta[i]
        snippet = corpus_texts[i][:250].replace("\n", " ")
        print(f"{rank}. {m['name']} ({m['year']}, {m['court']}) → HFA-R Score = {reranked_scores[i]:.4f}")
        print(f"   Snippet: {snippet[:180]}...\n")

    # Step 6 — Save Top-K
    top_k = 10
    retrieved = []
    for i in ranked_idx[:top_k]:
        retrieved.append({
            "case_name": corpus_meta[i]["name"],
            "year": corpus_meta[i]["year"],
            "court": corpus_meta[i]["court"],
            "score": float(reranked_scores[i]),
            "text": corpus_texts[i]
        })

    os.makedirs(os.path.dirname(SAVE_PATH), exist_ok=True)
    with open(SAVE_PATH, "w", encoding="utf-8") as f:
        json.dump(retrieved, f, indent=4, ensure_ascii=False)

    print(f"💾 Saved top {top_k} results → {SAVE_PATH}\n")
    return ranked_idx, reranked_scores, corpus_meta, corpus_texts


if __name__ == "__main__":
    query = input("Enter your legal query: ").strip()
    hybrid_retrieve(query)
