from dotenv import load_dotenv
import os
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Any, Dict, List
from neo4j import GraphDatabase, basic_auth

# --- Load environment variables once ---
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

# --- Ensure parent directory (project root) is importable ---
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

# --- Ensure retrieval path is importable (scripts/retrieval) ---
RETRIEVAL_PATH = PROJECT_ROOT / "scripts" / "retrieval"
if str(RETRIEVAL_PATH) not in sys.path:
    sys.path.append(str(RETRIEVAL_PATH))

# --- Force working directory to project root ---
os.chdir(PROJECT_ROOT)
print(f"📂 Working directory set to: {os.getcwd()}")

# --- Import RAG pipeline (robust import) ---
try:
    from scripts.retrieval.rag_pipeline_local import run_rag_gpt
except Exception as e:
    run_rag_gpt = None
    _import_error = e
    print(f"⚠️ RAG pipeline import failed: {e}")
else:
    _import_error = None
    print("✅ RAG pipeline loaded successfully")

# --- Neo4j Configuration ---
NEO4J_URI = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "admin123")

# --- FastAPI App Initialization ---
app = FastAPI(title="LegalRAG Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

driver = None


# --- Neo4j Connection Lifecycle ---
@app.on_event("startup")
def on_startup() -> None:
    global driver
    driver = GraphDatabase.driver(NEO4J_URI, auth=basic_auth(NEO4J_USER, NEO4J_PASSWORD))
    print("✅ Neo4j driver initialized.")


@app.on_event("shutdown")
def on_shutdown() -> None:
    global driver
    if driver is not None:
        driver.close()
        print("🛑 Neo4j driver closed.")


# --- Request Schema ---
class QueryRequest(BaseModel):
    question: str


# --- Helper to categorize nodes ---
def _infer_group(name: str) -> str:
    n = name.lower()
    if "section" in n or "ipc" in n or "act" in n or "article" in n:
        return "statute"
    return "case"


# --- Graph Fetch Logic ---
def fetch_related_graph(keyword: str, limit: int = 20) -> Dict[str, Any]:
    """Retrieve subgraph of connected cases/statutes from Neo4j."""
    if driver is None:
        return {"nodes": [], "links": []}

    cypher = """
    MATCH (n)-[r]->(m)
    WHERE toLower(n.name) CONTAINS toLower($kw) OR toLower(m.name) CONTAINS toLower($kw)
    RETURN n.name AS source, type(r) AS relation, m.name AS target
    LIMIT $limit
    """

    nodes, links, id_map = [], [], {}
    with driver.session() as session:
        records = session.run(cypher, kw=keyword, limit=limit)
        idx = 0
        for rec in records:
            s, t, rel = rec["source"], rec["target"], rec["relation"]
            if s not in id_map:
                id_map[s] = idx
                nodes.append({"id": idx, "label": s, "group": _infer_group(s)})
                idx += 1
            if t not in id_map:
                id_map[t] = idx
                nodes.append({"id": idx, "label": t, "group": _infer_group(t)})
                idx += 1
            links.append({
                "source": id_map[s],
                "target": id_map[t],
                "label": rel,
            })
    return {"nodes": nodes, "links": links}


# --- Main Query Endpoint ---
@app.post("/query")
def query_legalrag(payload: QueryRequest) -> Dict[str, Any]:
    """Runs RAG pipeline + Graph visualization."""
    if run_rag_gpt is None:
        raise HTTPException(status_code=500, detail=f"Failed to import RAG pipeline: {_import_error}")

    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question must not be empty.")

    # --- Run full RAG pipeline (hybrid + GPT) ---
    try:
        print(f"🚀 Running RAG pipeline for query: {question}")
        answer: str = run_rag_gpt(question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RAG pipeline error: {e}")

    # --- Fetch Graph Context ---
    try:
        graph = fetch_related_graph(keyword=question, limit=20)
    except Exception as e:
        print(f"⚠️ Graph fetch failed: {e}")
        graph = {"nodes": [], "links": []}

    return {"answer": answer, "graph": graph}


# --- Neo4j Connection Test Endpoint ---
@app.get("/test_neo4j")
def test_neo4j():
    """Simple Neo4j connectivity test."""
    try:
        with driver.session() as session:
            result = session.run("RETURN '✅ Neo4j connected successfully!' AS msg")
            return {"status": "success", "message": result.single()['msg']}
    except Exception as e:
        return {"status": "error", "details": str(e)}
