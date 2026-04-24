# LegalMind – Implementation Guide

## Quick Start

### 1. Environment Setup
```bash
cd "d:\miniproject sem 6\legal"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. NLTK Data (Required for preprocessing)
```bash
python scripts/download_nltk.py
```

### 2b. Clean Dataset (Optional – remove corrupted/garbled text)
```bash
python scripts/clean_dataset.py
```
Output: `final_legal_dataset_cleaned.csv`. To use it, set `paths.raw_dataset: "final_legal_dataset_cleaned.csv"` in `config/config.yaml`, or replace `final_legal_dataset.csv` with the cleaned file.

### 3. Build Index (Optional – speeds up first search)
```bash
python scripts/build_index.py
```

### 4. Run Application
```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## Project Structure

```
legal/
├── app.py                 # Streamlit entry point
├── config/
│   └── config.yaml        # Configuration
├── data/                  # (created) Processed data
├── models/                # (created) TF-IDF, PCA models
├── cache/                 # (created) Document matrix cache
├── docs/
│   ├── ARCHITECTURE.md
│   ├── IMPLEMENTATION_GUIDE.md
│   └── REVIEW_40_PROGRESS.md
├── scripts/
│   ├── download_nltk.py
│   └── build_index.py
├── src/
│   ├── config/            # Configuration loader
│   ├── data/              # Data loader
│   ├── core/              # Preprocessing, TF-IDF, PCA, similarity
│   └── retrieval/         # Search engine orchestration
├── final_legal_dataset.csv
└── requirements.txt
```

---

## Module Responsibilities

| Module | File | Purpose |
|--------|------|---------|
| Config | `src/config/settings.py` | Load YAML, expose paths and ML params |
| Data Loader | `src/data/loader.py` | Load CSV, validate, return texts/metadata |
| Preprocessing | `src/core/preprocessing.py` | Clean text, tokenize, stopword removal |
| TF-IDF | `src/core/feature_extraction.py` | TfidfVectorizer fit/transform |
| PCA | `src/core/dimensionality_reduction.py` | PCA fit/transform |
| Similarity | `src/core/similarity.py` | Cosine similarity, ranking |
| Search Engine | `src/retrieval/search_engine.py` | End-to-end search orchestration |

---

## Configuration (config/config.yaml)

| Key | Default | Description |
|-----|---------|-------------|
| `preprocessing.lowercase` | true | Lowercase text |
| `preprocessing.ngram_range` | [1,2] | Unigrams and bigrams |
| `tfidf.max_features` | 10000 | Max vocabulary size |
| `tfidf.sublinear_tf` | true | Use log(1+tf) |
| `pca.n_components` | 200 | PCA dimensions |
| `retrieval.top_k` | 10 | Results per query |
| `retrieval.apply_pca` | true | Use PCA for retrieval |

---

## Extending the System

### Add Legal-BERT Embeddings
1. Create `src/core/embeddings.py` implementing an `EmbeddingProvider` interface.
2. In `SearchEngine`, replace TF-IDF with embeddings; optionally keep PCA for dimension reduction.

### Add Citation Graph (A* Search)
1. Parse `CITATION:` section from judgment text to extract case IDs.
2. Build NetworkX directed graph with edges `case_a -> case_b` if `a` cites `b`.
3. Implement A* on graph with heuristic = semantic distance to query.
4. Combine graph-based scores with TF-IDF similarity in ranking.

### Add Logistic Regression / MLP Classifier
1. Use a relevance label column as target (if present in the dataset).
2. Train classifier on TF-IDF (or PCA-reduced) features.
3. In `SearchEngine.search()`, combine similarity score with classifier probability as final rank.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `LookupError: NLTK stopwords` | Run `python scripts/download_nltk.py` |
| `FileNotFoundError: final_legal_dataset.csv` | Ensure CSV is in project root |
| Slow first search | Run `python scripts/build_index.py` before starting app |
| Out of memory | Reduce `tfidf.max_features`, `pca.n_components`, or dataset size |
