# LegalMind – System Architecture
## Intelligent Legal Precedent Search System

**Version:** 1.0 | **Status:** Enterprise-Ready Design | **Last Updated:** February 2025

---

## 1. Problem Definition

### 1.1 Business Context
Traditional legal research relies on keyword-based search (Boolean operators, exact phrase matching), which often:
- Misses semantically similar cases with different terminology
- Returns irrelevant results due to lexical ambiguity
- Fails to capture contextual and jurisdictional nuances
- Requires extensive manual filtering and ranking

### 1.2 Solution Approach
**LegalMind** applies ML/NLP to transform unstructured legal judgment text into semantic representations, enabling:
- **Semantic search**: Match queries by meaning, not just keywords
- **Dimensionality reduction**: Efficient computation via PCA
- **Intelligent ranking**: ML-based relevance scoring
- **Citation-aware retrieval**: Graph-based precedent discovery

### 1.3 Target Users
- Legal practitioners, law students, researchers
- Courts and tribunals for precedent lookup
- Legal tech platforms (API integration)

---

## 2. System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           LEGALMIND – LAYERED ARCHITECTURE                        │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │ PRESENTATION LAYER                                                           ││
│  │  • Streamlit Web UI  • Query Input  • Results Display  • Filters & Controls  ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                        │                                         │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │ APPLICATION LAYER                                                            ││
│  │  • Search Orchestrator  • Ranking Engine  • Session State  • API Facade      ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                        │                                         │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │ CORE / ML LAYER                                                              ││
│  │  • Preprocessing Pipeline  • TF-IDF Extractor  • PCA Reducer  • Similarity   ││
│  │  • Classifier (LR/MLP)  • Citation Graph  • A* Search (Future)               ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                        │                                         │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │ DATA LAYER                                                                   ││
│  │  • Raw Dataset (CSV)  • Processed Index  • TF-IDF Matrix  • PCA Model        ││
│  │  • Citation Graph (NetworkX)  • Metadata Store                               ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Module Breakdown

### 3.1 Data Layer

| Module | Responsibility | Key Components |
|--------|----------------|----------------|
| `data_loader` | Load raw CSV, validate schema | `LegalDataset`, `load_dataset()` |
| `data_preprocessor` | Clean text, normalize, segment | `TextPreprocessor`, `clean_judgment()` |
| `data_store` | Caching, persistence | Processed index, pickle/joblib |

### 3.2 Core ML Layer

| Module | Responsibility | Algorithms |
|--------|----------------|------------|
| `preprocessing` | Tokenization, stopword removal, stemming | NLTK, Regex |
| `feature_extraction` | TF-IDF vectors | `TfidfVectorizer` (scikit-learn) |
| `dimensionality_reduction` | PCA | `PCA` (scikit-learn) |
| `similarity` | Cosine / semantic similarity | `cosine_similarity` |
| `classifier` | Relevance classification | Logistic Regression, MLP |
| `citation_graph` | Graph construction, A* search | NetworkX |

### 3.3 Application Layer

| Module | Responsibility | Key Functions |
|--------|----------------|---------------|
| `search_engine` | Orchestrate retrieval pipeline | `search()`, `rank_results()` |
| `ranking` | Combine similarity + classifier + graph | Weighted scoring |
| `observations` | Extract supporting/opposing observations | Heuristic / future NER |

### 3.4 Presentation Layer

| Component | Responsibility |
|-----------|----------------|
| Query Input | Case description text area |
| Search Button | Trigger retrieval |
| Results Panel | Ranked list with scores |
| Observation Cards | Supporting / Opposing |
| Filters | Year, topic, court |

---

## 4. ML Pipeline Design

### 4.1 Training / Indexing Pipeline (Offline)

```
Raw CSV
    │
    ▼
┌─────────────────┐
│ Data Loader     │  Validate, parse judgment_year, legal_topic
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Preprocessor    │  Clean HTML/URLs, lowercase, tokenize, stem
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ TF-IDF          │  max_features=10000, ngram_range=(1,2), sublinear_tf
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ PCA             │  n_components=100–500, explained_variance ≥ 0.85
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Persist         │  Save vectorizer, pca_model, reduced_matrix, metadata
└─────────────────┘
```

### 4.2 Query / Retrieval Pipeline (Online)

```
User Query
    │
    ▼
┌─────────────────┐
│ Same Preprocess │  Clean, tokenize (consistent with training)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ TF-IDF Transform│  Use fitted vectorizer
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ PCA Transform   │  Project query into reduced space
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Similarity      │  Cosine similarity vs. all documents
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Rank & Filter   │  Top-K, optional year/topic filters
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Observations    │  Extract supporting/opposing (heuristic or NER)
└─────────────────┘
```

---

## 5. Data Flow

### 5.1 Dataset Schema (Current)
| Column | Type | Description |
|--------|------|-------------|
| `case_id` | str | Unique identifier |
| `judgment_text` | str | Full judgment (PETITIONER, RESPONDENT, CITATION, JUDGMENT, etc.) |
| `judgment_year` | str/int | Year of judgment |
| `legal_topic` | str | Legal domain/category |
| `text_length` | int | Length of judgment text |
| `citation_count` | int | Number of citations in the judgment |

### 5.2 Preprocessing Rules
- Remove URLs, HTML tags, excessive whitespace
- Normalize dates (DD/MM/YYYY)
- Lowercase for TF-IDF (configurable)
- Tokenize: word-level, optional bigrams
- Remove stopwords (legal + generic)
- Optional stemming (Porter/Lancaster)

---

## 6. Extensibility Points

| Extension | Interface | Notes |
|-----------|-----------|-------|
| Embedding upgrade | `EmbeddingProvider` ABC | Swap TF-IDF for BERT/Legal-BERT |
| Advanced ranking | `RankingStrategy` | Add learning-to-rank, BM25 |
| Citation graph | `GraphProvider` | A* on citation edges |
| Explainability | `ExplainabilityModule` | LIME, SHAP for “why this result” |
| Multilingual | `LanguageDetector` | Hindi/English support |
| API | FastAPI wrapper | REST/GraphQL for integration |

---

## 7. Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| Language | Python 3.10+ | Core runtime |
| ML/NLP | scikit-learn, NLTK | TF-IDF, PCA, LR, preprocessing |
| Deep Learning | PyTorch / TensorFlow (optional) | MLP classifier |
| Graph | NetworkX | Citation graph, A* |
| UI | Streamlit | Web interface |
| Visualization | Plotly, matplotlib | Charts, similarity heatmaps |
| Config | YAML, pydantic | Configuration management |

---

## 8. Deployment Considerations

- **Lightweight**: Single Python process, no heavy infra
- **Stateless**: Pre-built index loaded at startup
- **Scalable**: Index can be sharded; API can scale horizontally
- **Container-ready**: Dockerfile for containerized deployment
