"""Embed a list of texts with a sentence-transformers model, with an on-disk cache.

Used as a library:  vecs = embed(model_key, texts, role='query'|'doc', kind='code'|'text')

Vectors are L2-normalised float32. The cache lives in .cache/work/exp/emb and is
keyed by model, role, kind and the text itself, so re-runs only embed new texts.
"""
import hashlib, os, sqlite3
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
CACHE = os.path.join(ROOT, '.cache', 'work', 'exp', 'emb')

# prefix[(role, kind)] -> string put in front of the text. Taken from each model's card.
MODELS = {
    'minilm': dict(name='sentence-transformers/all-MiniLM-L6-v2', max_len=512, batch=128, prefix={}),
    'bge-small': dict(name='BAAI/bge-small-en-v1.5', max_len=512, batch=128,
                      prefix={('query', 'code'): 'Represent this sentence for searching relevant passages: ',
                              ('query', 'text'): 'Represent this sentence for searching relevant passages: '}),
    'jina-code': dict(name='jinaai/jina-code-embeddings-0.5b', max_len=1024, batch=16, fp16=True,
                      prefix={('query', 'code'): 'Find an equivalent code snippet given the following code snippet:\n',
                              ('doc', 'code'): 'Candidate code snippet:\n',
                              ('query', 'text'): 'Find the most relevant code snippet given the following query:\n',
                              ('doc', 'text'): 'Candidate code snippet:\n'}),
    'qwen3': dict(name='Qwen/Qwen3-Embedding-0.6B', max_len=1024, batch=16, fp16=True,
                  prefix={('query', 'code'): 'Instruct: Given a piece of source code, retrieve the description of the performance optimization that applies to it\nQuery:',
                          ('query', 'text'): 'Instruct: Given a description of code, retrieve the description of the performance optimization that applies to it\nQuery:'}),
}

_loaded = {}


def _model(key):
    if key not in _loaded:
        import torch
        from sentence_transformers import SentenceTransformer
        cfg = MODELS[key]
        kw = {'torch_dtype': torch.float16} if cfg.get('fp16') else {}
        m = SentenceTransformer(cfg['name'], device='cuda', model_kwargs=kw, tokenizer_kwargs={'padding_side': 'left'} if cfg.get('fp16') else {})
        m.max_seq_length = cfg['max_len']
        _loaded[key] = m
    return _loaded[key]


def _db(key):
    os.makedirs(CACHE, exist_ok=True)
    db = sqlite3.connect(os.path.join(CACHE, f'{key}.sqlite'))
    db.execute('create table if not exists e (h text primary key, v blob)')
    return db


def embed(key, texts, role='doc', kind='text', prefix=None):
    cfg = MODELS[key]
    pre = cfg['prefix'].get((role, kind), '') if prefix is None else prefix
    full = [pre + t for t in texts]
    hs = [hashlib.sha1(t.encode('utf8')).hexdigest() for t in full]
    db = _db(key)
    have = {}
    uniq = list(dict.fromkeys(hs))
    for i in range(0, len(uniq), 900):
        chunk = uniq[i:i + 900]
        for h, v in db.execute(f'select h, v from e where h in ({",".join("?" * len(chunk))})', chunk):
            have[h] = np.frombuffer(v, dtype=np.float32)
    todo = {}
    for h, t in zip(hs, full):
        if h not in have:
            todo[h] = t
    if todo:
        m = _model(key)
        items = sorted(todo.items(), key=lambda kv: -len(kv[1]))  # longest first: stable memory, fewer pads
        vecs = m.encode([t for _, t in items], batch_size=cfg['batch'], normalize_embeddings=True,
                        show_progress_bar=len(items) > 500, convert_to_numpy=True).astype(np.float32)
        db.executemany('insert or replace into e values (?, ?)', [(h, v.tobytes()) for (h, _), v in zip(items, vecs)])
        db.commit()
        for (h, _), v in zip(items, vecs):
            have[h] = v
    return np.stack([have[h] for h in hs])
