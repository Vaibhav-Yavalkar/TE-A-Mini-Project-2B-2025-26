# LegalMind - Intelligent Legal Precedent Search System

LegalMind is a Streamlit-based legal retrieval system for finding relevant precedents from natural-language case descriptions and uploaded PDF documents.

The current version is a hybrid legal search and presentation system with:
- TF-IDF for text features
- PCA for dimensionality reduction
- cosine similarity for semantic matching
- BM25 for lexical matching
- citation graph reranking for legal authority signals
- optional learned relevance reranking on top of retrieved candidates
- explainability output for judge-facing transparency
- login and signup access control with local SQLite storage
- clickable law section descriptions with a local legal reference library
- a redesigned modern legal dashboard UI

## Overview

The project is built for mini-project level legal case retrieval demonstrations where the audience should be able to see:
- how a legal query is processed
- how the retrieval pipeline ranks cases
- what law sections are suggested
- why a retrieved case was matched
- how the UI can present legal intelligence in a clean and professional way

Unlike traditional keyword-only legal retrieval systems, LegalMind uses a hybrid ML-informed pipeline that combines text vectorization, lexical search, reranking, citation features, and explainability.

## Current Capabilities

The app currently supports:
- login/signup landing page before entering the workspace
- local account storage using SQLite
- typed legal queries
- PDF upload for petitions or judgments
- hybrid ranking with multiple scoring signals
- optional ML reranker that can blend with the existing rule-based score
- display of model training evaluation metrics (Accuracy, F1, etc.) in the pipeline trace
- clickable law section descriptions
- supporting and opposing reasoning summaries
- explainability features for matched cases
- live pipeline output for demos and review
- redesigned minimal legal dashboard interface

## Current Retrieval Pipeline

1. Query intake from typed text, uploaded PDF text, or both
2. Preprocessing and language pipeline cleanup
3. TF-IDF vectorization
4. PCA compression
5. Hybrid retrieval using cosine similarity and BM25
6. Citation graph reranking using inferred precedent links
7. Optional learned relevance reranking over the candidate set
8. Final score calculation with law overlap, citation strength, topic bonus, graph bonus, and optional learned relevance blending
9. Explainability output for the top result set

## Features

- Natural-language legal search
- PDF upload and text extraction with `pypdf`
- Hybrid retrieval with TF-IDF, PCA, cosine similarity, and BM25
- Citation-aware reranking using inferred legal citation links
- Optional learned relevance reranker trained from pseudo-labeled case pairs
- Real-time training metrics reporting (Accuracy, F1, Precision, Recall, ROC AUC) for the trained reranker
- Explainability panel with matched features
- Supporting and opposing observations from retrieved judgments
- Suggested law sections for top-ranked results
- Click-to-expand law section descriptions
- Login/signup authentication using local SQLite
- Premium legal-themed Streamlit UI with a modern minimal dashboard
- Result filters for year, topic, decision outcome, and number of outputs

## Tech Stack

| Layer | Technology |
|-------|------------|
| Language | Python 3.10+ |
| Data | pandas, numpy |
| ML / NLP | scikit-learn, NLTK, lime |
| Retrieval | TF-IDF, PCA, cosine similarity, BM25 |
| ML Reranker | scikit-learn HistGradientBoostingClassifier |
| Graph | networkx |
| UI | Streamlit |
| Visualization | Plotly |
| PDF Handling | pypdf |
| Auth Storage | SQLite |
| Config | YAML + JSON |

## Quick Start

### 1. Open the project

```powershell
cd "d:\miniproject sem 6\legal"
```

### 2. Create and activate a virtual environment

```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Download NLTK data

```powershell
python scripts\download_nltk.py
```

### 5. Run the app

```powershell
streamlit run app.py
```

If `streamlit` is not recognized, use:

```powershell
python -m streamlit run app.py
```

Open `http://localhost:8501` in your browser.

### 6. Train the optional learned reranker

If you want to activate the learned relevance model, train it with:

```powershell
python scripts\train_relevance_reranker.py
```

This saves the model to:

`models/legal_relevance_reranker.joblib`

If the model file exists, the search engine loads it automatically. If not, the app safely falls back to the original hybrid ranking logic.

## Login and Access

The app now opens on a login/signup landing page.

- New users can create an account directly from the UI
- Existing users can log in to access the legal search workspace
- Accounts are stored locally in a lightweight SQLite database file:

`legalmind_users.db`

This keeps the project simple and avoids any heavy external database requirement.

## Law Section Descriptions

Suggested and case-level law sections are now clickable in the UI.

- Clicking a law section shows a short description
- Descriptions are loaded from:

`config/law_sections.json`

- If a section is not yet present in the lookup file, the app shows a safe fallback explanation

This makes the results easier to understand during demos, reviews, and presentations.

## Dataset

The app currently loads the dataset configured in [config/config.yaml](config/config.yaml), which defaults to:

`final_legal_dataset_completed.csv`

If you change the dataset file, the app uses the configured path and the loader fallback logic in [src/data/loader.py](src/data/loader.py).

## Configuration

Main runtime settings are stored in [config/config.yaml](config/config.yaml).

You can adjust:
- preprocessing options
- TF-IDF vocabulary settings
- PCA dimensions
- retrieval top-k and similarity behavior
- UI defaults such as result count and query length

Law section reference data is stored in:

- [config/law_sections.json](config/law_sections.json)

## Project Structure

```text
legal/
|-- app.py
|-- config/
|   |-- config.yaml
|   `-- law_sections.json
|-- docs/
|   |-- ARCHITECTURE.md
|   |-- FUTURE_EXTENSIONS.md
|   |-- IMPLEMENTATION_GUIDE.md
|   |-- JUDGE_TEST_QUERIES.md
|   `-- REVIEW_40_PROGRESS.md
|-- scripts/
|   |-- build_index.py
|   |-- clean_dataset.py
|   |-- download_nltk.py
|   |-- run_smoke.py
|   |-- smoke_check_deps.py
|   `-- smoke_run.py
|-- src/
|   |-- api/
|   |-- auth/
|   |-- config/
|   |-- core/
|   |-- data/
|   |-- explainability/
|   `-- retrieval/
|-- final_legal_dataset_completed.csv
|-- legalmind_users.db
`-- requirements.txt
```

## Important Files

- [app.py](app.py): main Streamlit interface, auth gate, search UI, results dashboard, and pipeline views
- [src/auth/storage.py](src/auth/storage.py): lightweight local authentication using SQLite
- [config/law_sections.json](config/law_sections.json): local law section title and description lookup
- [src/retrieval/search_engine.py](src/retrieval/search_engine.py): hybrid retrieval, reranking, and trace generation
- [src/retrieval/reranker.py](src/retrieval/reranker.py): optional learned relevance reranker and shared reranker features
- [src/retrieval/graph.py](src/retrieval/graph.py): inferred citation graph builder
- [src/explainability/explainer.py](src/explainability/explainer.py): result explanation logic
- [src/core/bm25.py](src/core/bm25.py): BM25 retriever
- [src/core/pdf_utils.py](src/core/pdf_utils.py): PDF text extraction helper
- [src/data/loader.py](src/data/loader.py): dataset loading and metadata handling

## Output Shown in the App

The UI is now organized as a modern legal dashboard with:
- login/signup landing page
- branded legal workspace hero section
- structured matter intake area
- refined sidebar filters and live session view
- redesigned result cards with tabs
- clickable law-section explanation panels
- legal guidance and reasoning area
- pipeline trace dashboard for demos
- optional learned reranker status and score blending when a trained model is available

The app can display:
- query intake and preprocessing details
- TF-IDF and retrieval-stage information
- citation graph statistics
- learned model evaluation metrics inside the live pipeline trace dashboard
- final ranked cases
- suggested law sections
- law section descriptions
- explainability features for top matches
- supporting and opposing observations

## Documentation

- [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [IMPLEMENTATION_GUIDE.md](docs/IMPLEMENTATION_GUIDE.md)
- [FUTURE_EXTENSIONS.md](docs/FUTURE_EXTENSIONS.md)
- [REVIEW_40_PROGRESS.md](docs/REVIEW_40_PROGRESS.md)

## Notes

- First run can take longer because the retrieval artifacts may need to be built or refreshed.
- PDF upload requires the dependencies in [requirements.txt](requirements.txt).
- The current system is a hybrid ML-based legal retrieval project rather than a pure keyword-only system.
- The learned reranker is optional by design so existing search behavior is not harmed when the model artifact is absent.
- Authentication is local to the machine and intended for lightweight project use.
- Law section descriptions can be expanded anytime by editing [config/law_sections.json](config/law_sections.json).

## License

Engineering Mini Project - Third Year.
