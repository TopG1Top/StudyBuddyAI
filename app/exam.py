import re,random
from .qa import _sents

def _cloze(sent):
    words=re.findall(r'[A-Za-zÄÖÜäöüß0-9]{5,}',sent)
    if not words: return sent,''
    t=random.choice(words)
    return re.sub(rf'\b{re.escape(t)}\b','_____',sent,flags=re.IGNORECASE,count=1), t

def _mc(sent, pool):
    words=re.findall(r'[A-Za-zÄÖÜäöüß0-9]{5,}',sent)
    if not words:
        c,t=_cloze(sent); opts=[t]+random.sample(pool[:20] or ['Alpha','Beta','Gamma','Delta'], k=3); random.shuffle(opts); return c,opts,t
    ans=random.choice(words)
    d=[w for w in pool if w.lower()!=ans.lower()]
    if len(d)<3: d+=['System','Modell','Prozess','Netzwerk','Daten']
    opts=[ans]+random.sample(d,k=3); random.shuffle(opts)
    stem=re.sub(rf'\b{re.escape(ans)}\b','_____',sent,flags=re.IGNORECASE,count=1)
    return stem,opts,ans

def build_exam(index,count=8):
    all_s=[]
    for ch in index.chunks[:min(40,len(index.chunks))]: all_s+=_sents(ch)
    all_s=[s for s in all_s if len(s)>40]
    random.shuffle(all_s)
    vocab=re.findall(r'[A-Za-zÄÖÜäöüß0-9]{5,}',' '.join(all_s))
    qs=[]
    for i in range(min(count,len(all_s))):
        s=all_s[i]
        if i%2==0:
            stem,opts,ans=_mc(s,vocab); q={'type':'mc','stem':stem,'options':opts,'answer':ans}
        else:
            stem,ans=_cloze(s); q={'type':'cloze','stem':stem,'answer':ans}
        qs.append(q)
    return qs

def grade_exam(qs, user):
    score=0; details=[]
    for q,ua in zip(qs,user):
        corr=str(q['answer']).strip(); ok=False
        if q['type']=='mc': ok=(ua.strip().lower()==corr.lower())
        else: ok=ua.strip().lower()[:4]==corr.lower()[:4]
        if ok: score+=1
        details.append({'question':q,'your':ua,'correct':corr,'ok':ok})
    return {'score':score,'total':len(qs),'details':details}
