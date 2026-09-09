"""
Lab RAG-1 — Retrieval recall@k, and the exact-identifier blind spot
===================================================================
Pure standard library. Runs free, offline, in under a second.

A RAG answer is only as good as the passage you retrieved. So the first number
to measure is RECALL@k: of your real questions, for how many did the
answer-bearing passage make the top k results? A wrong answer with low recall
is a RETRIEVAL failure — no prompt can fix a passage the model never saw.

This lab simulates one possible failure of semantic ("dense") retrieval:
it matches meaning but smears exact identifiers — error codes, method names,
SKUs. A mock dense retriever (matches only ordinary words) misses every
identifier query. A lexical retriever (exact tokens) catches them. Fusing the
two — hybrid retrieval — beats either alone, because they miss *different*
questions.

Try this:
  1. Run it. Watch dense recall collapse on the 'identifier' slice.
  2. Add a doc + an identifier query and measure whether hybrid still wins.
  3. Notice recall@1 vs recall@3: ranking matters even when the passage is found.

From the AI Search / RAG Engineer course — aiengineerdojo.com
"""
import re
from collections import defaultdict

# A tiny corpus. Each value is one retrievable passage.
DOCS = {
    "d1": "How to paginate results: pass the page and per_page query parameters to list endpoints.",
    "d2": "The export endpoint vault.export streams a full backup of your vault as newline-delimited JSON.",
    "d3": "Error ERR_4021 means the API key lacks the export scope; grant vault:export and retry the request.",
    "d4": "Rotating encryption keys: call rotate_keys monthly; old keys stay valid for twenty-four hours.",
    "d5": "Rate limits are one hundred requests per minute per token; bursts smooth over a ten second window.",
    "d6": "Webhooks deliver events over HTTPS; verify the signature header before trusting the payload.",
    "d0": "How do I page through a long list of results? This overview links to the parameter reference.",
    "d7": "Refunds: issue a refund from the dashboard within thirty days of the original transaction.",
}

# A tiny "semantic" map so the dense retriever can match MEANING across different
# words (the thing a real embedding does and a keyword search can't).
SYNONYMS = {
    "reverse": "refund", "undo": "refund", "refunds": "refund", "refund": "refund",
    "purchase": "transaction", "order": "transaction", "charge": "transaction",
}

# (query, gold passage that truly answers it, slice tag)
QUERIES = [
    ("how do I page through a long list of results?", "d1", "concept"),
    ("how often should I rotate encryption keys?",    "d4", "concept"),
    ("what is the request rate limit?",               "d5", "concept"),
    ("reverse my last order",                          "d7", "concept"),
    ("vault.export",                                   "d2", "identifier"),
    ("ERR_4021",                                       "d3", "identifier"),
    ("rotate_keys",                                    "d4", "identifier"),
]

# Tokenizer: keep identifiers whole (vault.export, err_4021, per_page, rotate_keys).
def tokens(s):
    return re.findall(r"[a-z0-9]+(?:[._][a-z0-9]+)*", s.lower())

# A "meaning word" is plain alphabetic — no dot, underscore, or digit.
# The mock dense retriever sees only these, so exact identifiers vanish for it
# This is an illustrative assumption, not a measurement of real embeddings.
def meaning_words(s):
    return {t for t in tokens(s) if re.fullmatch(r"[a-z]+", t) and len(t) >= 3}

def concepts(s):
    # map meaning words to shared concepts, so "reverse an order" ≈ "refund a transaction"
    return {SYNONYMS.get(w, w) for w in meaning_words(s)}

def dense_rank(q):
    qs = concepts(q)
    scored = [(len(qs & concepts(t)), did) for did, t in DOCS.items()]
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [did for s, did in scored if s > 0]   # a retriever with no matching terms returns nothing

def lexical_rank(q):
    qs = set(tokens(q))
    scored = [(len(qs & set(tokens(t))), did) for did, t in DOCS.items()]
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [did for s, did in scored if s > 0]

def rrf(*rankings, k=60):
    """Reciprocal rank fusion: rank is comparable across retrievers, raw scores are not."""
    score = defaultdict(float)
    for ranking in rankings:
        for i, did in enumerate(ranking):
            score[did] += 1.0 / (k + i + 1)
    return [did for did, _ in sorted(score.items(), key=lambda x: -x[1])]

def hybrid_rank(q):
    return rrf(dense_rank(q), lexical_rank(q))

def recall_at_k(ranker, k, slice_tag=None):
    hits = total = 0
    for q, gold, tag in QUERIES:
        if slice_tag and tag != slice_tag:
            continue
        total += 1
        if gold in ranker(q)[:k]:
            hits += 1
    return hits / total if total else 0.0

def report(name, ranker):
    overall = recall_at_k(ranker, 3)
    concept = recall_at_k(ranker, 3, "concept")
    ident   = recall_at_k(ranker, 3, "identifier")
    at1     = recall_at_k(ranker, 1)
    print(f"  {name:8}  recall@3 {overall:.2f}   (concept {concept:.2f} · identifier {ident:.2f})   recall@1 {at1:.2f}")

if __name__ == "__main__":
    print("Retrieval quality on", len(QUERIES), "synthetic questions, sliced by type:\n")
    report("dense",  dense_rank)
    report("lexical", lexical_rank)
    report("hybrid", hybrid_rank)
    print("\nOur simulated dense retriever matches meaning (it caught 'reverse my last order' → the refund doc")
    print("with no shared words) but deliberately drops exact identifiers — vault.export,")
    print("ERR_4021, rotate_keys — it never retrieves them. Lexical is the mirror image:")
    print("it nails identifiers but misses the paraphrase. They fail on DIFFERENT")
    print("questions, so hybrid (RRF of both) beats either alone. And a wrong answer on")
    print("a low-recall slice is a RETRIEVAL failure — fix it upstream, not in the prompt.")
