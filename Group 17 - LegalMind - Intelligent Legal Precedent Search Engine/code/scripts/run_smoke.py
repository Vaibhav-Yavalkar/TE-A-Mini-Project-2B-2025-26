from src.retrieval import SearchEngine

print('Initializing engine...')
eng = SearchEngine()
eng.index()
print('Index built. Running sample search...')
res = eng.search('contract breach', top_k=3)
print('Results:', len(res))
for r in res[:3]:
    print('-', r.get('case_id'), r.get('judgment_year'), r.get('decision_outcome'))
