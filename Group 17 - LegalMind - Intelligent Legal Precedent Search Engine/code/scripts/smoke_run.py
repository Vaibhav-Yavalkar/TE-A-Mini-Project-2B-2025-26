import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.retrieval.search_engine import SearchEngine

print('Creating search engine (use_cache=True)')
engine = SearchEngine(use_cache=True)
print('Indexing (should load cache/models)')
engine.index()
print('Running sample search...')
results = engine.search(query='contract breach', top_k=3)
print(f'Results count: {len(results)}')
for r in results:
    print(r['rank'], r['case_id'], r['similarity_score'])
