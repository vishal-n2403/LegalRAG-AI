import re
import spacy
from tqdm import tqdm
from neo4j import GraphDatabase


NEO4J_URI  = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASS = "kglegal123"


nlp = spacy.load("en_core_web_sm")
SECTION_PATTERN = re.compile(r"(section\s*\d+[A-Z]*\s*(?:ipc|crpc)?)", re.I)
CASE_PATTERN    = re.compile(r"([A-Z][A-Za-z .,&']+\s+v[\.s]*\s*[A-Z][A-Za-z .,&']+)", re.I)
JUDGE_PATTERN   = re.compile(r"(justice\s+[A-Z][A-Za-z .]+)", re.I)


def extract_entities_from_query(query: str):
    """Extract judge names, statute references, and cited cases from query text."""
    text = query.strip()
    statutes = list(set(SECTION_PATTERN.findall(text)))
    cases = list(set(CASE_PATTERN.findall(text)))
    judges = list(set(JUDGE_PATTERN.findall(text)))

    # Normalize capitalization
    statutes = [s.title().strip() for s in statutes]
    judges = [j.title().strip() for j in judges]
    cases = [c.strip() for c in cases]

    return {"judges": judges, "statutes": statutes, "cases": cases}


class GraphFilter:
    """Wrapper for Neo4j entity-based filtering."""
    def __init__(self, uri=NEO4J_URI, user=NEO4J_USER, password=NEO4J_PASS):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    def search_cases(self, entities):
        """Query Neo4j for case_ids related to extracted entities."""
        case_ids = set()
        with self.driver.session(database="neo4j") as session:

            # --- Match by Judge ---
            for j in tqdm(entities["judges"], desc="Searching judges", unit="judge"):
                result = session.run("""
                    MATCH (c:Case)-[:AUTHORED_BY]->(j:Judge)
                    WHERE toLower(j.name) CONTAINS toLower($name)
                    RETURN DISTINCT c.id AS id
                """, name=j)
                case_ids.update([r["id"] for r in result])

            # --- Match by Statute ---
            for s in tqdm(entities["statutes"], desc="Searching statutes", unit="statute"):
                s_norm = re.sub(r"[^0-9a-z]", "", s.lower())  # normalize for flexible match
                result = session.run("""
                    MATCH (c:Case)-[:APPLIES]->(s:Statute)
                    WHERE replace(toLower(s.name), ' ', '') CONTAINS $s_norm
                    RETURN DISTINCT c.id AS id
                """, s_norm=s_norm)
                case_ids.update([r["id"] for r in result])

            # --- Match by Cited Case ---
            for c_name in tqdm(entities["cases"], desc="Searching cited cases", unit="case"):
                result = session.run("""
                    MATCH (c:Case)-[:CITES]->(t:Case)
                    WHERE toLower(t.name) CONTAINS toLower($name)
                    RETURN DISTINCT c.id AS id
                """, name=c_name)
                case_ids.update([r["id"] for r in result])

        return list(case_ids)


def get_cases_from_graph(query: str) -> list:
    """
    Main callable for hybrid retrieval.
    Extracts entities and queries Neo4j to return a list of relevant case IDs.
    """
    entities = extract_entities_from_query(query)
    gf = GraphFilter()
    case_ids = gf.search_cases(entities)
    gf.close()
    return case_ids


if __name__ == "__main__":
    print("=== Graph Filter Module ===")
    query = input("Enter your legal query: ").strip()
    entities = extract_entities_from_query(query)

    if not any(entities.values()):
        print("No recognizable entities found in query.")
    else:
        print("\nExtracted Entities:")
        print(f" Judges  : {entities['judges']}")
        print(f" Statutes: {entities['statutes']}")
        print(f" Cases   : {entities['cases']}")

        matched_cases = get_cases_from_graph(query)

        print("\n------------------------------------------------------------")
        if matched_cases:
            print(f"{len(matched_cases)} related case IDs found in graph:")
            for cid in matched_cases:
                print(f"  - {cid}")
        else:
            print("No matching cases found in the graph.")
        print("------------------------------------------------------------")
