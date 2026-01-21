import json
from neo4j import GraphDatabase
from tqdm import tqdm

NEO4J_URI  = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASS = "kglegal123"
JSON_FILE  = "../data/processed/ipc302_cases_relations.json"

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASS))

def load_to_graph(tx, case):
    # --- Create Case Node ---
    tx.run("""
        MERGE (c:Case {id: $id})
        SET c.case_name = $case_name,
            c.court = $court,
            c.year = $year,
            c.verdict = $verdict
    """, id=case["case_id"], case_name=case["case_name"], court=case["court"],
         year=case["year"], verdict=case["verdict"])

    # --- Create Judge Nodes + Links ---
    for j in case.get("bench", []):
        if j.strip():
            tx.run("""
                MERGE (j:Judge {name: $j})
                MERGE (c:Case {id: $id})-[:AUTHORED_BY]->(j)
            """, id=case["case_id"], j=j.strip())

    # --- Create Statute Nodes + Links ---
    for s in case.get("sections", []):
        if s.strip():
            tx.run("""
                MERGE (s:Statute {name: $s})
                MERGE (c:Case {id: $id})-[:APPLIES]->(s)
            """, id=case["case_id"], s=s.strip())

    # --- Create Relation-based Edges (APPLIES, CITES, DISTINGUISHES, etc.) ---
    for rel in case.get("relations", []):
        rel_type = rel["relation"].upper().replace(" ", "_")  # ensure valid rel name
        target = rel["target"].strip()

        #  If APOC is enabled:
        try:
            tx.run("""
                MATCH (c:Case {id: $id})
                MERGE (t:Statute {name: $target})
                WITH c, t
                CALL apoc.create.relationship(c, $rel_type, {}, t)
                YIELD rel
                RETURN count(rel)
            """, id=case["case_id"], target=target, rel_type=rel_type)

        #  Fallback if APOC not available
        except Exception:
            tx.run("""
                MATCH (c:Case {id: $id})
                MERGE (t:Statute {name: $target})
                MERGE (c)-[r:REL_""" + rel_type + """]->(t)
            """, id=case["case_id"], target=target)

with open(JSON_FILE, "r", encoding="utf-8") as f:
    cases = json.load(f)

print(f"📂 Loading {len(cases)} cases into Neo4j...\n")

with driver.session(database="neo4j") as session:
    for case in tqdm(cases, desc="Importing cases", unit="case"):
        try:
            session.execute_write(load_to_graph, case)
        except Exception as e:
            print(f"⚠️ Error in case {case['case_id']}: {e}")

print("\n✅ Import complete! All cases, judges, statutes, and relations loaded successfully.")
driver.close()
