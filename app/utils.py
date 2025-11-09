from markdown import markdown
import os,glob

def render_md(s):
    return markdown(s, extensions=['fenced_code','tables'])

def list_uploaded_files(folder):
    paths=[]
    for ext in ('*.txt','*.md','*.pdf','*.docx'):
        paths+=glob.glob(os.path.join(folder, ext))
    return sorted(paths)
