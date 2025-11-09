from flask import Flask, render_template, request, redirect, url_for, jsonify, session
import os
from . import create_app
from .parsing import load_file, chunk_text
from .embeddings import LocalVectorIndex
from .qa import answer_query, summarize_topic
from .exam import build_exam, grade_exam
from .utils import render_md, list_uploaded_files

app = create_app()
INDEX_PKL = os.path.join(app.config["STORAGE_FOLDER"], "index.pkl")


def get_index():
    idx = LocalVectorIndex(INDEX_PKL)
    if os.path.exists(INDEX_PKL):
        try:
            idx.load()
        except Exception:
            pass
    return idx


def build_index_from_uploads():
    texts = []
    for p in list_uploaded_files(app.config["UPLOAD_FOLDER"]):
        try:
            t = load_file(p)
            texts += chunk_text(t)
        except Exception as e:
            print("read error", p, e)
    if not texts:
        return 0
    idx = LocalVectorIndex(INDEX_PKL)
    idx.fit(texts)
    idx.save()
    return len(texts)


@app.get("/")
def index():
    idx = get_index()
    files = [os.path.basename(p) for p in list_uploaded_files(app.config["UPLOAD_FOLDER"])]
    return render_template("index.html", has_index=idx.is_ready(), files=files)


@app.post("/upload")
def upload():
    f = request.files.get("file")
    if not f or f.filename == "":
        return redirect(url_for("index"))
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    path = os.path.join(app.config["UPLOAD_FOLDER"], f.filename)
    f.save(path)
    build_index_from_uploads()
    return redirect(url_for("index"))


@app.post("/rebuild")
def rebuild():
    n = build_index_from_uploads()
    return jsonify({"ok": True, "chunks": n})


@app.get("/chat")
def chat_page():
    idx = get_index()
    if not idx.is_ready():
        return redirect(url_for("index"))
    return render_template("chat.html")


@app.post("/ask")
def ask():
    data = request.get_json(force=True)
    q = data.get("q", "").strip()
    if not q:
        return jsonify({"ok": False, "error": "empty"}), 400
    idx = get_index()
    if not idx.is_ready():
        return jsonify({"ok": False, "error": "index not ready"}), 400
    res = answer_query(q, idx, k=5)
    md = (
        f"**Antwort:** {res['answer']}\n\n**Quellen:**\n"
        + "\n".join([f"- {s[:200]}..." for s in res["sources"]])
    )
    return jsonify({"ok": True, "html": render_md(md)})


@app.post("/summary")
def summary():
    data = request.get_json(force=True)
    topic = data.get("topic", "").strip()
    if not topic:
        return jsonify({"ok": False, "error": "empty"}), 400
    idx = get_index()
    if not idx.is_ready():
        return jsonify({"ok": False, "error": "index not ready"}), 400
    s = summarize_topic(topic, idx, k=5)
    md = f"### Zusammenfassung zu **{topic}**\n\n{s}"
    return jsonify({"ok": True, "html": render_md(md)})


@app.get("/exam")
def exam_page():
    idx = get_index()
    if not idx.is_ready():
        return redirect(url_for("index"))
    qs = build_exam(idx, count=8)
    session["exam"] = qs
    return render_template("exam.html", questions=qs)


@app.post("/submit_exam")
def submit_exam():
    qs = session.get("exam", [])
    ans = [request.form.get(f"q{i}", "") for i in range(len(qs))]
    result = grade_exam(qs, ans)
    session.pop("exam", None)
    return render_template("results.html", result=result)


def cli_entry():
    import argparse

    p = argparse.ArgumentParser(prog="studybuddy", description="StudyBuddy CLI")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("rebuild-index")
    m = sub.add_parser("make-exam")
    m.add_argument("--count", type=int, default=8)
    args = p.parse_args()

    if args.cmd == "rebuild-index":
        n = build_index_from_uploads()
        print(f"[OK] rebuilt index with {n} chunks")
    elif args.cmd == "make-exam":
        idx = get_index()
        if not idx.is_ready():
            print("[ERR] index not ready")
            raise SystemExit(2)
        qs = build_exam(idx, count=args.count)
        for i, q in enumerate(qs, 1):
            if q["type"] == "mc":
                print(f"{i}) {q['stem']}")
                for j, opt in enumerate(q["options"], 1):
                    print(f"   {j}. {opt}")
                print(f"   [Answer: {q['answer']}]")
            else:
                print(f"{i}) {q['stem']}")
                print(f"   [Answer: {q['answer']}]")
    else:
        p.print_help()
