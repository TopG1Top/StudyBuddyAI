import re
from .embeddings import LocalVectorIndex

def _sents(t):
    return [s for s in re.split(r'(?<=[.!?])\s+', t.strip()) if s.strip()]

def answer_query(q, index: LocalVectorIndex, k=5):
    hits=index.top_k(q,k)
    sources=[index.get_chunk(i) for i,_ in hits]
    qw=set(re.findall(r'[A-Za-zÄÖÜäöüß0-9]+', q.lower()))
    scored=[]
    for src in sources:
        for s in _sents(src):
            w=set(re.findall(r'[A-Za-zÄÖÜäöüß0-9]+', s.lower()))
            sc=len(qw & w)
            if sc: scored.append((sc,s))
    scored.sort(reverse=True)
    answer=' '.join([s for _,s in scored[:3]]) or 'Siehe Quellen unten.'
    return {'answer':answer,'sources':sources,'matches':len(scored)}

def summarize_topic(topic, index: LocalVectorIndex, k=5):
    hits=index.top_k(topic,k)
    sents=[]
    for i,_ in hits:
        ss=_sents(index.get_chunk(i))
        if ss: sents.append(ss[0])
    return ' '.join(sents[:5]) if sents else 'Keine relevanten Abschnitte gefunden.'
