from app.parsing import chunk_text

def test_chunking_basic():
    text='A'*1200
    ch=chunk_text(text, max_len=400, overlap=100)
    assert len(ch)>=3
    assert len(ch[0])<=400
