from pypdf import PdfReader
from docx import Document
import os,re

def read_txt(p):
    return open(p,'r',encoding='utf-8',errors='ignore').read()

def read_pdf(p):
    r=PdfReader(p); return '\n'.join([pg.extract_text() or '' for pg in r.pages])

def read_docx(p):
    d=Document(p); return '\n'.join([p.text for p in d.paragraphs])

def load_file(p):
    ext=os.path.splitext(p)[1].lower()
    if ext in ('.txt','.md'): return read_txt(p)
    if ext=='.pdf': return read_pdf(p)
    if ext=='.docx': return read_docx(p)
    raise ValueError('unsupported')

def clean_text(t):
    t=re.sub(r'\r\n?','\n',t)
    t=re.sub(r'[ \t]+',' ',t)
    return t.strip()

def chunk_text(t,max_len=1000,overlap=150):
    t=clean_text(t)
    paras=[p.strip() for p in re.split(r'\n{2,}',t) if p.strip()]
    chunks=[]
    for p in paras:
        if len(p)<=max_len: chunks.append(p)
        else:
            s=0
            while s<len(p):
                e=min(s+max_len,len(p)); chunks.append(p[s:e])
                if e==len(p): break
                s=max(0,e-overlap)
    return chunks
