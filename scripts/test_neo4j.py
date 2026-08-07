from neo4j import GraphDatabase

# Your credentials
NEO4J_URI  = "bolt://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASS = "kglegal123"

# Initialize driver
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASS))

# Simple test query
def test_connection():
    with driver.session() as session:
        result = session.run("RETURN 'Connection successful!' AS message")
        print(result.single()["message"])

if __name__ == "__main__":
    try:
        test_connection()
        print(" Connected to Neo4j successfully!")
    except Exception as e:
        print(" Connection failed:", e)
    finally:
        driver.close()
