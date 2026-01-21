import os
import sys
import textwrap
import json
from openai import OpenAI

# --- Add retrieval and project root to sys.path ---
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
PROJECT_ROOT = os.path.dirname(PARENT_DIR)

for p in [CURRENT_DIR, PARENT_DIR, PROJECT_ROOT]:
    if p not in sys.path:
        sys.path.append(p)

# --- Import the hybrid retriever ---
from hybrid_retriever import hybrid_retrieve

# --- Load .env manually ---
load_dotenv_path = os.path.join(PROJECT_ROOT, "backend", ".env")
if os.path.exists(load_dotenv_path):
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=load_dotenv_path)
else:
    print(f"⚠️ Warning: .env not found at {load_dotenv_path}")

# --- CONFIGURATION ---
BASE_DIR = PROJECT_ROOT
RETRIEVED_PATH = os.path.join(BASE_DIR, "data", "processed", "retrieved_results.json")

MODEL_NAME = "gpt-4o"
MAX_CONTEXT_CASES = 5
MAX_CHARS_PER_CASE = 4000

# --- INITIALIZE CLIENT ---
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    organization=os.getenv("OPENAI_ORG"),
    project=os.getenv("OPENAI_PROJECT")
)

# --- LOAD RETRIEVED RESULTS ---
def load_retrieved_cases(path=RETRIEVED_PATH):
    if not os.path.exists(path):
        raise FileNotFoundError(f"❌ Retrieved results not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

# --- FULL PIPELINE ---
def run_full_pipeline(query: str):
    print(f"\n🔍 Query received: '{query}'")
    print("--------------------------------------------------")
    print("1️⃣ Running Graph + Hybrid Retrieval ...")
    hybrid_retrieve(query)  # Automatically updates retrieved_results.json

    print("2️⃣ Loading retrieved results ...")
    cases = load_retrieved_cases()

    if not cases:
        print("⚠️ No retrieved results found.")
        return

    # Prepare context for GPT
    context = ""
    for c in cases[:MAX_CONTEXT_CASES]:
        snippet = c["text"][:MAX_CHARS_PER_CASE].replace("\n", " ")
        context += f"\n\nCASE: {c['case_name']} ({c['year']}, {c['court']})\n{snippet}\n"

    prompt = f"""
You are an AI Legal Research Assistant specializing in Indian criminal law.

User Query:
{query}

You are given relevant case excerpts retrieved via graph-based hybrid search.
Write a structured, citation-aware answer formatted in Markdown with these sections:

### 1. Legal Provisions Involved
### 2. Key Judicial Principles
### 3. Relevant Case Precedents
### 4. Court’s Reasoning and Outcome Logic
### 5. Collective Legal Interpretation

Be concise, factual, and well-formatted.

Context:
{context}

Answer:
"""

    print("3️⃣ Generating GPT-4o response ...")
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "You are a precise and reliable Indian legal assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.4
    )

    answer = response.choices[0].message.content.strip()

    print("\n✅ FINAL GPT-4o RAG ANSWER\n" + "-" * 70)
    print(textwrap.fill(answer, width=95))
    print("-" * 70)
    return answer

# --- Alias expected by FastAPI backend ---
run_rag_gpt = run_full_pipeline

# --- ENTRY POINT ---
if __name__ == "__main__":
    query = input("Enter your legal question: ").strip()
    run_full_pipeline(query)
