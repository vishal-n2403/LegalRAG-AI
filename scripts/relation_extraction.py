import json
from tqdm import tqdm
import spacy
from spacy.matcher import PhraseMatcher


import re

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


IN_FILE  = "../data/processed/ipc302_cases_hybrid.json"
OUT_FILE = "../data/processed/ipc302_cases_relations.json"

nlp = spacy.load("en_core_web_sm", disable=["ner", "lemmatizer", "attribute_ruler"])
if "senter" not in nlp.pipe_names and "parser" not in nlp.pipe_names:
    nlp.add_pipe("sentencizer")

VERB_REL = {
    # Case ↔ Case
    "cites": ("CITES", {"CASE_NAME"}),
    "cited": ("CITES", {"CASE_NAME"}),
    "refers": ("CITES", {"CASE_NAME"}),
    "referred": ("CITES", {"CASE_NAME"}),
    "relied": ("CITES", {"CASE_NAME"}),
    "followed": ("CITES", {"CASE_NAME"}),
    "distinguished": ("DISTINGUISHES", {"CASE_NAME"}),
    "overruled": ("DISTINGUISHES", {"CASE_NAME"}),

    # Case ↔ Statute
    "applies": ("APPLIES", {"STATUTE"}),
    "applied": ("APPLIES", {"STATUTE"}),
    "charged": ("APPLIES", {"STATUTE"}),
    "convicted": ("APPLIES", {"STATUTE"}),
    "punishable": ("APPLIES", {"STATUTE"}),

    # Case ↔ Judge
    "delivered": ("AUTHORED_BY", {"JUDGE"}),
    "pronounced": ("AUTHORED_BY", {"JUDGE"}),
    "authored": ("AUTHORED_BY", {"JUDGE"}),
}

def norm(s: str) -> str:
    """Normalize whitespace."""
    return " ".join(s.split()).strip()

def is_close(verb_tok, ent_span, max_dist: int = 6) -> bool:
    """Check syntactic or token proximity between verb and entity."""
    root = ent_span.root
    if abs(root.i - verb_tok.i) <= max_dist:
        return True
    if root.is_ancestor(verb_tok) or verb_tok.is_ancestor(root):
        return True
    return False

def build_phrase_matcher(nlp, case):
    """Build PhraseMatcher for existing entity mentions."""
    pm = PhraseMatcher(nlp.vocab, attr="LOWER")
    judges   = [j for j in case.get("bench", []) if j]
    statutes = [s for s in case.get("sections", []) if s]
    cases    = [c for c in case.get("citations", []) if c]
    if judges:
        pm.add("JUDGE", [nlp.make_doc(j) for j in judges])
    if statutes:
        pm.add("STATUTE", [nlp.make_doc(s) for s in statutes])
    if cases:
        pm.add("CASE_NAME", [nlp.make_doc(c) for c in cases])
    return pm

def extract_relations_for_case(case):
    text = case.get("text", "")
    if not text.strip():
        return []

    doc = nlp(text)
    matcher = build_phrase_matcher(nlp, case)

    # Map sentences → found entities
    sent_to_spans = {sent: [] for sent in doc.sents}
    matches = matcher(doc)
    for mid, start, end in matches:
        label = doc.vocab.strings[mid]
        span = doc[start:end]
        sent_to_spans[span.sent].append((label, span))

    triples = set()

    for sent, ent_list in sent_to_spans.items():
        if not ent_list:
            continue
        for tok in sent:
            if tok.pos_ != "VERB":
                continue
            lemma = tok.lemma_.lower()
            if lemma not in VERB_REL:
                continue

            rel_type, allowed_targets = VERB_REL[lemma]
            for label, ent_span in ent_list:
                if label not in allowed_targets:
                    continue
                if not is_close(tok, ent_span):
                    continue
                target = norm(ent_span.text)

                 # 🔹 Normalize statute names only
                if label == "STATUTE":
                    target = normalize_statute_name(target)

                context = norm(sent.text)
                triples.add((rel_type, target, context))


        # Heuristic: “under Section ...” → APPLIES relation
        sent_lower = sent.text.lower()
        if "under" in sent_lower:
            for label, ent_span in ent_list:
                if label == "STATUTE":
                    target = normalize_statute_name(norm(ent_span.text))
                    context = norm(sent.text)
                    triples.add(("APPLIES", target, context))

    # Convert to list
    rels = [{"relation": r, "target": t, "context": c} for (r, t, c) in sorted(triples)]
    return rels

def deduplicate_relations(relations, max_contexts=3):
    """
    Merge duplicate (relation,target) pairs.
    Retain up to `max_contexts` representative sentences.
    """
    unique = {}
    for r in relations:
        key = (r["relation"], r["target"])
        if key not in unique:
            unique[key] = {"relation": r["relation"], "target": r["target"], "contexts": [r["context"]]}
        else:
            if len(unique[key]["contexts"]) < max_contexts:
                unique[key]["contexts"].append(r["context"])
    # Add frequency as confidence score
    for u in unique.values():
        u["count"] = len(u["contexts"])
    return list(unique.values())

def main():
    with open(IN_FILE, "r", encoding="utf-8") as f:
        cases = json.load(f)

    print(f"🔍 Running dependency-aware relation extraction on {len(cases)} cases...\n")

    for case in tqdm(cases, desc="Extracting relations", unit="case"):
        raw_rels = extract_relations_for_case(case)
        case["relations"] = deduplicate_relations(raw_rels)

    with open(OUT_FILE, "w", encoding="utf-8") as out:
        json.dump(cases, out, indent=4, ensure_ascii=False)

    # Summary
    total = sum(len(c.get("relations", [])) for c in cases)
    by_type = {}
    for c in cases:
        for r in c.get("relations", []):
            by_type[r["relation"]] = by_type.get(r["relation"], 0) + 1

    print(f"\n✅ Saved to {OUT_FILE}")
    print(f"📈 Total unique relations: {total}")
    print(f"📊 By type: {by_type}")

if __name__ == "__main__":
    main()
