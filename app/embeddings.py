import os,pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class LocalVectorIndex:
    def __init__(self, path):
        self.path=path; self.vectorizer=None; self.matrix=None; self.chunks=[]
    def fit(self,chunks):
        self.vectorizer=TfidfVectorizer(lowercase=True,stop_words='english')
        self.matrix=self.vectorizer.fit_transform(chunks); self.chunks=chunks
    def save(self):
        os.makedirs(os.path.dirname(self.path),exist_ok=True)
        pickle.dump({'vectorizer':self.vectorizer,'matrix':self.matrix,'chunks':self.chunks},open(self.path,'wb'))
    def load(self):
        d=pickle.load(open(self.path,'rb')); self.vectorizer=d['vectorizer']; self.matrix=d['matrix']; self.chunks=d['chunks']
    def is_ready(self):
        return self.vectorizer is not None and self.matrix is not None and len(self.chunks)>0
    def top_k(self,q,k=5):
        if not self.is_ready(): return []
        sims=cosine_similarity(self.vectorizer.transform([q]), self.matrix)[0]
        ranked=sorted(enumerate(sims), key=lambda x:x[1], reverse=True)
        return ranked[:k]
    def get_chunk(self,i):
        return self.chunks[i]
