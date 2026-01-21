import os
import re
import json
import spacy
from spacy.pipeline import EntityRuler
from tqdm import tqdm  



def normalize_statute_name(name: str) -> str:
    """
    More robustly normalize section references.
    Finds the number first, then the Act.
    """
    name_lower = name.lower()
    
    # 1. Find the section number FIRST (this is the most important part)
    # This will find '302' in "Section 302 IPC" and "302 IPC"
    sec_match = re.search(r'(\d+[A-Z]*)', name)
    
    if not sec_match:
        return name.title()  # No number found, can't normalize
        
    sec_num = sec_match.group(1)
    
    # 2. Now, determine the Act
    if 'crpc' in name_lower or 'criminal procedure' in name_lower:
        suffix = 'CrPC'
    elif 'ipc' in name_lower or 'penal code' in name_lower:
        suffix = 'IPC'
    elif 'evidence' in name_lower:
        suffix = 'Evidence Act'
    # ---
    # Add other common acts here as your project expands
    # elif 'ni act' in name_lower:
    #     suffix = 'NI Act'
    # ---
    else:
        # Default to IPC *only* as a last resort for this project's scope
        # In a larger system, you might return an 'Unknown Act' label
        suffix = 'IPC'
        
    return f"Section {sec_num} {suffix}"

# --- Test Cases ---
# print(f"'Section 302'       -> {normalize_statute_name('Section 302')}")
# print(f"'sec. 302 ipc'      -> {normalize_statute_name('sec. 302 ipc')}")
# print(f"'S. 498-A'          -> {normalize_statute_name('S. 498-A')}") # Your old code would fail
# print(f"'397 CrPC'          -> {normalize_statute_name('397 CrPC')}")   # Your old code would fail
# print(f"'s. 32 evidence'    -> {normalize_statute_name('s. 32 evidence')}")


# --- CONFIG ---
RAW_DIR = "../data/raw"
OUT_FILE = "../data/processed/ipc302_cases_hybrid.json"


nlp = spacy.load("en_core_web_trf")  # use "en_core_web_sm" if memory limited
ruler = nlp.add_pipe("entity_ruler", before="ner")

patterns = [
    # Statutes (IPC/CrPC)
    {"label": "STATUTE", "pattern": [{"LOWER": "section"}, {"IS_DIGIT": True}, {"LOWER": "ipc"}]},
    {"label": "STATUTE", "pattern": [{"LOWER": "section"}, {"IS_DIGIT": True}, {"LOWER": "crpc"}]},
    {"label": "STATUTE", "pattern": [{"LOWER": "section"}, {"IS_DIGIT": True}]},
    # Case names
    {"label": "CASE_NAME", "pattern": [{"IS_TITLE": True, "OP": "+"}, {"LOWER": {"IN": ["v.", "vs", "versus"]}}, {"IS_TITLE": True, "OP": "+"}]},
    # Judges
    {"label": "JUDGE", "pattern": [{"LOWER": {"IN": ["hon’ble", "hon'ble"]}, "OP": "?"}, {"LOWER": {"IN": ["justice", "mr.", "ms."]}}, {"IS_TITLE": True, "OP": "+"}]}
]
ruler.add_patterns(patterns)


def extract_basic_fields(text):
    """Regex-based anchored extraction for court/year only."""
    header = "\n".join(text.splitlines()[:20])
    court_match = re.search(r"(Supreme Court Of India|High Court[^\n]{0,60})", header, re.I)
    court = court_match.group(1).strip().title() if court_match else "Unknown"

    years = re.findall(r"(19\d{2}|20\d{2})", header)
    year = int(years[0]) if years else None
    return court, year


def extract_entities(text):
    """spaCy-driven entity extraction for judges, statutes, cases."""
    doc = nlp(text)
    nodes = {"Case": set(), "Judge": set(), "Statute": set()}
    citations = set()

    for ent in doc.ents:
        if ent.label_ == "CASE_NAME":
            if len(ent.text.split()) > 2 and " v" in ent.text.lower():
                nodes["Case"].add(ent.text.strip())
                if "v." in ent.text or "vs" in ent.text.lower():
                    citations.add(ent.text.strip())
        elif ent.label_ == "STATUTE":
            nodes["Statute"].add(normalize_statute_name(ent.text))
        elif ent.label_ == "JUDGE":
            nodes["Judge"].add(ent.text.strip().title())

    return {k: sorted(v) for k, v in nodes.items()}, sorted(citations)


def extract_verdict(text):
    """Simple verdict summarizer – takes last few lines or key sentence."""
    tail = text[-1500:]
    m = re.search(r"(petition|appeal|case).*?(allowed|dismissed|disposed|annulled|remanded)", tail, re.I | re.S)
    if m:
        sent = m.group(0)
    else:
        lines = [l.strip() for l in tail.splitlines() if l.strip()]
        sent = " ".join(lines[-5:])
    return sent.strip()



def extract_metadata(case_id, text):
    court, year = extract_basic_fields(text)
    nodes, citations = extract_entities(text)
    verdict = extract_verdict(text)

    header = "\n".join(text.splitlines()[:40])
    top_match = re.search(r"([A-Z][A-Za-z .,&']+\s+v[\.s]*\s*[A-Z][A-Za-z .,&']+)", header)
    case_name = top_match.group(1).strip() if top_match else (nodes["Case"][0] if nodes["Case"] else "Unknown")

    meta = {
        "case_id": case_id,
        "court": court,
        "year": year,
        "case_name": case_name,
        "bench": nodes["Judge"],
        "sections": nodes["Statute"],
        "citations": citations,
        "verdict": verdict,
        "text": text
    }
    return meta


def preprocess():
    files = [f for f in os.listdir(RAW_DIR) if f.endswith(".txt")]
    total = len(files)
    print(f"📂 Found {total} raw case files.\n")

    data = []
    for fname in tqdm(files, desc="⚖️ Processing cases", unit="case"):
        case_id = fname[:-4]
        with open(os.path.join(RAW_DIR, fname), "r", encoding="utf-8") as f:
            text = f.read()

        entry = extract_metadata(case_id, text)
        data.append(entry)

    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as out:
        json.dump(data, out, indent=4, ensure_ascii=False)

    print(f"\n✅ Completed processing {len(data)} cases → {OUT_FILE}")


if __name__ == "__main__":
    preprocess()
