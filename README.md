<div align="center">

# ⚖️ Hybrid Knowledge Graph-Enhanced RAG Framework for Verifiable & Explainable Legal Assistance

### A Neuro-Symbolic Legal AI Framework integrating Knowledge Graphs, Hybrid Retrieval, and Retrieval-Augmented Generation (RAG) for Transparent Legal Reasoning

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Neo4j](https://img.shields.io/badge/Neo4j-Graph_Database-008CC1)
![spaCy](https://img.shields.io/badge/spaCy-NLP-success)
![Sentence Transformers](https://img.shields.io/badge/Sentence--Transformers-Embeddings-orange)
![BM25](https://img.shields.io/badge/BM25-Lexical_Retrieval-red)
![RAG](https://img.shields.io/badge/RAG-Legal_AI-purple)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

# 📖 Overview

Legal AI systems often struggle with **hallucinations**, **poor explainability**, and **lack of citation-backed reasoning**. While Large Language Models excel at contextual understanding, they generally fail to provide transparent evidence for their responses. Conversely, Knowledge Graphs provide interpretable symbolic reasoning but lack deep semantic understanding.

This project bridges these two paradigms by introducing a **Hybrid Knowledge Graph-Enhanced Retrieval-Augmented Generation (RAG) Framework**, combining symbolic reasoning with neural retrieval to deliver accurate, explainable, and citation-grounded legal assistance.

The framework constructs a **Neo4j-based Legal Knowledge Graph** from judicial documents, statutes, and amendments, then combines:

- Lexical Retrieval (BM25)
- Dense Semantic Retrieval
- Knowledge Graph Traversal
- Adaptive Fusion & Re-Ranking
- Retrieval-Augmented Generation (RAG)

to generate legally grounded responses with supporting evidence and reasoning paths.

---

# ✨ Key Features

- 📚 Neo4j-powered Legal Knowledge Graph
- ⚖️ Entity-aware legal reasoning
- 🔍 Hybrid Retrieval (Lexical + Semantic + Graph)
- 🧠 Adaptive Fusion & Re-Ranking (HFA-R)
- 🤖 Retrieval-Augmented Generation (RAG)
- 📑 Citation-grounded legal answers
- 🌐 Interactive Knowledge Graph visualization
- 📈 Explainable AI with reasoning traces
- 🚀 Modular and scalable architecture
- 📊 Designed for legal research and judicial assistance

---

# 🏗️ System Architecture

The proposed architecture follows a multi-layer neuro-symbolic pipeline that integrates structured legal knowledge with contextual language understanding.

<p align="center">
<img src="assets/architecture.png" width="95%">
</p>

The framework consists of six major layers:

| Layer | Description |
|--------|-------------|
| Data Source | Collects judgments, statutes, amendments, and legal documents |
| Preprocessing | Cleans text, extracts entities, normalizes legal references |
| Knowledge Graph | Stores entities and relationships using Neo4j |
| Hybrid Retrieval | Combines lexical, dense, and graph retrieval |
| RAG Layer | Generates citation-aware legal responses |
| User Interface | Chatbot, graph visualization, reasoning trace, inline citations |

---

# 🔄 End-to-End Workflow

The complete workflow transforms raw legal documents into explainable legal answers through a hybrid retrieval pipeline.

<p align="center">
<img src="assets/pipeline.png" width="80%">
</p>

The workflow consists of the following stages:

1. User submits a legal query.
2. Legal entities (case, statute, judge) are extracted.
3. Neo4j graph filters contextually relevant cases.
4. BM25 retrieves lexical matches.
5. Sentence Transformers retrieve semantic matches.
6. Adaptive Fusion combines retrieval scores.
7. Graph Reinforcement boosts legally significant nodes.
8. Diversity-aware re-ranking removes redundant results.
9. Top-K evidence is selected.
10. The RAG layer generates citation-grounded legal answers.

---

# 🧩 Hybrid Knowledge Graph-Enhanced RAG Framework

The proposed framework combines symbolic reasoning from Knowledge Graphs with neural reasoning from Large Language Models.

<p align="center">
<img src="assets/framework.png" width="75%">
</p>

The framework performs:

- Query understanding
- Legal entity extraction
- Knowledge Graph filtering
- Semantic encoding
- Hybrid score fusion
- Citation-grounded answer generation

Unlike conventional RAG pipelines, the proposed framework injects **graph-derived legal context** alongside semantic retrieval results, improving factual consistency and explainability.

---

# 🧠 Knowledge Graph Construction

Legal entities extracted from judgments are represented as interconnected graph nodes inside Neo4j.

Supported node types include:

| Node Type | Description |
|-----------|-------------|
| Case | Judicial decisions |
| Statute | IPC, CrPC and other legal provisions |
| Judge | Judicial authorities |
| Amendment | Legislative amendments |

Relationship types include:

| Relation | Meaning |
|----------|---------|
| APPLIES | Case applies a statute |
| CITES | Case references another case |
| AUTHORED_BY | Judge authored a judgment |
| DISTINGUISHES | Case differentiates another precedent |

This symbolic representation enables graph traversal, precedent discovery, and explainable legal reasoning.

---

# 🌐 Legal Knowledge Graph Visualization

The generated Neo4j graph captures thousands of legal relationships between statutes, cases, and judges.

<p align="center">
<img src="assets/graph.png" width="90%">
</p>

High-degree statute nodes (such as **Section 302 IPC**) naturally emerge as central hubs due to their extensive judicial references, enabling efficient graph traversal and context-aware legal retrieval.

---
# 🔍 Hybrid Retrieval Pipeline

Traditional retrieval methods often fail to capture the complex relationships present in legal documents. To address this, the proposed framework employs a **Hybrid Retrieval Pipeline** that combines lexical, semantic, and graph-based retrieval into a unified scoring mechanism.

The retrieval process consists of four complementary modules:

| Module | Purpose |
|---------|----------|
| **Lexical Retrieval (BM25)** | Finds exact keyword and statutory matches |
| **Dense Retrieval** | Retrieves semantically similar cases using sentence embeddings |
| **Graph Retrieval** | Traverses the Neo4j Knowledge Graph to discover related legal entities |
| **Adaptive Fusion & Re-Ranking** | Combines retrieval scores and ranks the most relevant evidence |

The retrieved passages collectively form the context supplied to the RAG layer for legal reasoning.

---

# ⚙️ Hybrid Fusion and Adaptive Re-Ranking (HFA-R)

The proposed **Hybrid Fusion and Adaptive Re-Ranking (HFA-R)** algorithm is the core contribution of this project.

Unlike traditional ranking strategies, HFA-R dynamically combines lexical similarity, semantic similarity, and graph importance to improve retrieval quality.

The ranking process follows four major stages:

### 1️⃣ Graph Filtering

Relevant legal entities are first identified from the user query.

Examples include:

- Case Names
- Judges
- IPC Sections
- CrPC Sections
- Constitutional Articles

Neo4j traversal filters only the most relevant portions of the legal knowledge graph before retrieval begins.

---

### 2️⃣ Dual Retrieval

Two retrieval strategies execute simultaneously.

**Lexical Retrieval**

- BM25
- TF-IDF matching
- Exact statutory references
- Keyword precision

**Semantic Retrieval**

- Sentence Transformers
- Context-aware similarity
- Legal language understanding
- Semantic embeddings

---

### 3️⃣ Adaptive Score Fusion

Both retrieval scores are combined using adaptive weighting.

The framework automatically balances:

- Lexical precision
- Semantic similarity
- Graph relevance

rather than relying on a fixed ranking strategy.

---

### 4️⃣ Graph Reinforcement & Diversity Re-Ranking

Before selecting the final evidence:

- Highly connected legal entities receive graph reinforcement.
- Duplicate or nearly identical cases are penalized.
- Diverse yet legally relevant precedents are promoted.

This significantly improves the quality of the retrieved legal context.

---

# 📌 HFA-R Workflow

<p align="center">
<img src="assets/pipeline.png" width="75%">
</p>

The complete retrieval workflow performs:

```
User Query
      │
      ▼
Entity Extraction
      │
      ▼
Neo4j Graph Filtering
      │
      ▼
 ┌──────────────┐
 │ BM25 Search  │
 └──────────────┘
        +
 ┌────────────────────┐
 │ Semantic Retrieval │
 └────────────────────┘
        │
        ▼
Adaptive Fusion
        │
        ▼
Graph Reinforcement
        │
        ▼
Diversity Re-Ranking
        │
        ▼
Top-K Evidence
        │
        ▼
RAG Generation
```

---

# 🤖 Retrieval-Augmented Generation (RAG)

After retrieval, the selected legal passages are passed to the RAG layer.

The RAG module performs:

- Query understanding
- Context injection
- Citation-aware prompt construction
- LLM-based legal reasoning
- Structured answer generation

Unlike conventional LLM pipelines, every generated answer is grounded in retrieved legal evidence, improving factual accuracy and reducing hallucinations.

The final response includes:

- Relevant statutes
- Supporting judicial precedents
- Inline citations
- Explainable reasoning
- Graph-supported context

---

# 💻 Technology Stack

| Category | Technologies |
|-----------|--------------|
| Programming Language | Python |
| Graph Database | Neo4j |
| NLP | spaCy |
| Embeddings | Sentence Transformers |
| Lexical Retrieval | BM25 |
| Semantic Search | MiniLM |
| Graph Query Language | Cypher |
| Backend | Python |
| Frontend | HTML, CSS, JavaScript |
| Data Storage | JSON |
| Visualization | Neo4j Bloom / Graph Visualization |
| AI Framework | Retrieval-Augmented Generation (RAG) |

---
# 🖥️ User Interface

The framework provides an interactive interface that combines legal reasoning with knowledge graph visualization, allowing users to explore retrieved evidence alongside AI-generated responses.

Features include:

- 💬 Natural language legal chatbot
- 📖 Citation-aware legal answers
- 🌐 Interactive Neo4j Knowledge Graph
- 🔍 Statute and case search
- 📌 Evidence visualization
- 🧠 Explainable reasoning traces

---

# 📸 Demo

<p align="center">
<img src="assets/ui.png" width="95%">
</p>

The interface displays:

- Retrieved legal provisions
- Relevant judicial precedents
- Graph relationships
- AI-generated explanation
- Citation-grounded responses

---

# 🔎 Sample Query

```text
Section 302 IPC
```

### Retrieved Information

- Applicable statutory provisions
- Related judicial precedents
- Connected judges
- Graph relationships
- Supporting legal principles

The Hybrid Retrieval pipeline retrieves the most relevant evidence before forwarding it to the RAG layer for answer generation.

---

# 📊 Experimental Results

The proposed framework was evaluated on an Indian legal corpus consisting of criminal judgments and statutory documents.

Evaluation focused on:

- Retrieval effectiveness
- Graph quality
- Explainability
- Citation grounding
- Retrieval diversity
- Semantic relevance

---

# 🏆 Retrieval Performance

| Model | Lexical | Semantic | Graph | Adaptive Fusion | Explainability |
|--------|:-------:|:--------:|:-----:|:---------------:|:--------------:|
| BM25 | ✅ | ❌ | ❌ | ❌ | Low |
| Dense Retrieval | ❌ | ✅ | ❌ | ❌ | Medium |
| Graph Retrieval | ❌ | ❌ | ✅ | ❌ | High |
| **Hybrid HFA-R (Proposed)** | ✅ | ✅ | ✅ | ✅ | **Very High** |

---

# 📈 Advantages of the Proposed Framework

| Capability | Conventional Retrieval | Proposed Framework |
|------------|-----------------------|--------------------|
| Keyword Search | ✅ | ✅ |
| Semantic Search | ❌ | ✅ |
| Knowledge Graph | ❌ | ✅ |
| Citation Grounding | ❌ | ✅ |
| Explainability | Low | High |
| Multi-source Retrieval | ❌ | ✅ |
| Graph Traversal | ❌ | ✅ |
| Diversity-aware Ranking | ❌ | ✅ |

---

# ⚖️ Knowledge Graph Statistics

The generated Neo4j Knowledge Graph represents legal entities and their relationships in a structured graph database.

Supported entities include:

| Entity Type | Description |
|-------------|-------------|
| Cases | Judicial decisions |
| Statutes | IPC, CrPC, CPC provisions |
| Judges | Judicial authorities |
| Amendments | Legislative amendments |

Supported relationships include:

| Relationship | Description |
|--------------|-------------|
| APPLIES | Case applies a statute |
| CITES | Case cites another case |
| AUTHORED_BY | Judge authored a case |
| DISTINGUISHES | Distinguishes another precedent |

---

# 🌐 Knowledge Graph Visualization

<p align="center">
<img src="assets/graph.png" width="90%">
</p>

The graph enables:

- Precedent discovery
- Statute traversal
- Judicial influence analysis
- Citation exploration
- Context-aware retrieval

---

# 🧩 Explainability

Unlike conventional Legal QA systems, every response generated by the framework is backed by retrieved legal evidence.

The framework provides:

- 📑 Supporting statutes
- ⚖️ Relevant precedents
- 🌐 Graph reasoning path
- 📌 Citation-grounded evidence
- 🧠 Transparent retrieval pipeline

This significantly improves trustworthiness while reducing hallucinations commonly observed in standalone LLM-based systems.

---

# 📋 Core Components

| Module | Responsibility |
|----------|----------------|
| Preprocessing | Text cleaning and normalization |
| Entity Extraction | Legal entity recognition |
| Relation Extraction | Semantic relationship discovery |
| Knowledge Graph | Symbolic legal representation |
| Graph Filtering | Entity-aware graph traversal |
| BM25 Retrieval | Lexical search |
| Dense Retrieval | Semantic similarity search |
| Adaptive Fusion | Score combination |
| Graph Reinforcement | Degree-based ranking |
| Diversity Re-ranking | Redundancy reduction |
| RAG Layer | Citation-aware answer generation |
| User Interface | Visualization and interaction |

---

# 🎯 Key Contributions

✔ Hybrid Knowledge Graph + RAG architecture

✔ Neuro-symbolic legal reasoning

✔ Adaptive Fusion and Re-Ranking (HFA-R)

✔ Citation-grounded answer generation

✔ Explainable AI pipeline

✔ Neo4j-based legal knowledge graph

✔ Hybrid retrieval using lexical, semantic, and graph search

✔ Interactive visualization for transparent legal reasoning

---

# 📌 Current Limitations

- Limited to the current legal corpus.
- Focused primarily on Indian criminal law.
- Retrieval quality depends on entity extraction accuracy.
- Large Knowledge Graphs require additional computational resources.
- Real-time legal updates are not yet supported.

---
# 🚀 Future Enhancements

The framework provides a strong foundation for explainable legal AI and can be extended in several directions:

- 🌍 Multi-jurisdiction legal support
- 🗣️ Multilingual legal question answering
- ⚖️ Support for civil, constitutional, and corporate law
- ☁️ Cloud deployment with scalable microservices
- 📄 PDF and legal document upload support
- 🔄 Continuous Knowledge Graph updates
- 📊 Advanced graph analytics and visualization
- 🤖 Fine-tuned domain-specific Legal LLM integration
- 📱 Mobile-friendly web interface
- 🔍 Real-time legal database synchronization

---

# 🤝 Contributing

Contributions are always welcome!

If you'd like to improve this project:

1. Fork the repository
2. Create a new feature branch

```bash
git checkout -b feature/NewFeature
```

3. Commit your changes

```bash
git commit -m "Add new feature"
```

4. Push the branch

```bash
git push origin feature/NewFeature
```

5. Open a Pull Request

---

# 📚 Citation

If you use this work in your research, please cite:

```bibtex
@project{HybridLegalRAG2025,
  title={A Hybrid Knowledge Graph-Enhanced RAG Framework for Verifiable and Explainable Legal Assistance},
  author={Hrithik Kumaran K.G. and Manoj Kumar S.R. and Vishal N},
  year={2025},
  institution={Vellore Institute of Technology, Chennai},
  type={B.Tech Project}
}
```

---

# 📄 License

This project is released under the **MIT License**.

Feel free to use, modify, and distribute this project for academic and research purposes.

See the `LICENSE` file for complete details.

---

# 👨‍💻 Author

<div align="center">

<img src="https://avatars.githubusercontent.com/<your-github-username>" width="120" style="border-radius:50%;" />

## Vishal N

**B.Tech Computer Science and Engineering**  
Vellore Institute of Technology (VIT), Chennai

[![GitHub](https://img.shields.io/badge/GitHub-Profile-black?logo=github)](https://github.com/<your-github-username>)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Profile-blue?logo=linkedin)](https://linkedin.com/in/<your-linkedin>)

</div>

# 🙏 Acknowledgements

This work was carried out as part of the Bachelor of Technology program in Computer Science and Engineering at **Vellore Institute of Technology (VIT), Chennai**.

The project draws inspiration from recent advancements in:

- Knowledge Graphs
- Retrieval-Augmented Generation (RAG)
- Explainable Artificial Intelligence (XAI)
- Information Retrieval
- Legal Natural Language Processing

We acknowledge the open-source community and the developers of:

- Python
- Neo4j
- spaCy
- Sentence Transformers
- BM25
- Hugging Face
- LangChain
- OpenAI APIs

whose tools and libraries made this research possible.

---

# ⭐ Support

If you found this project useful:

- ⭐ Star this repository
- 🍴 Fork it
- 🛠️ Contribute improvements
- 📢 Share it with others

---

<div align="center">

## ⚖️ Hybrid Knowledge Graph-Enhanced RAG Framework

### Towards Transparent, Explainable, and Verifiable Legal Artificial Intelligence

**Built with ❤️ using Python, Neo4j, NLP, Knowledge Graphs, and Retrieval-Augmented Generation**

⭐ **If you found this project useful, consider giving it a star!**

</div>