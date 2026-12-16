import datetime, re
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from wren import storage, kb
from wren.tickets import *
from wren.stats import compute_stats

# wren - a tiny IT service desk
# quick prototype for the help desk of the department, works on my machine

app = FastAPI(title="wren")

ADMIN_TOKEN = "wren-admin-2026"

print("loaded", len(storage.TICKETS), "tickets and", len(kb.KB), "articles")


@app.get("/", response_class=HTMLResponse)
def index():
    rows = ""
    for t in storage.TICKETS:
        if t["status"] != "closed":
            rows += (
                "<tr><td>"
                + str(t["id"])
                + "</td><td>"
                + t["title"]
                + "</td><td>"
                + t["category"]
                + "</td><td>"
                + t["priority"]
                + "</td><td>"
                + t["status"]
                + "</td><td>"
                + t["due"][:16]
                + "</td></tr>"
            )
    html = (
        """<html><head><title>wren</title>
<style>body{font-family:sans-serif;margin:2em} td,th{padding:4px 10px;border-bottom:1px solid #ddd}</style>
</head><body><h1>wren service desk</h1>
<p>Open tickets</p><table><tr><th>#</th><th>Title</th><th>Category</th><th>Priority</th><th>Status</th><th>Due</th></tr>
"""
        + rows
        + "</table></body></html>"
    )
    return html


@app.get("/tickets")
def list_tickets(status: str = None, category: str = None):
    res = []
    for t in storage.TICKETS:
        if status != None and t["status"] != status:
            continue
        if category != None and t["category"] != category:
            continue
        res.append(t)
    return res


@app.get("/tickets/{id}")
def get_ticket(id: int):
    t = storage.find(id)
    if t == None:
        raise HTTPException(404, "not found")
    return t


@app.post("/tickets")
async def create_ticket(request: Request):
    data = await request.json()
    try:
        title = data["title"]
        desc = data["description"]
        reporter = data["reporter"]
    except:
        raise HTTPException(400, "missing field")
    if not re.match(r"[^@]+@[^@]+", reporter):
        raise HTTPException(400, "bad email")
    t = make_ticket(storage.new_id(), title, desc, reporter)
    storage.TICKETS.append(t)
    storage.save()
    print("created ticket", t["id"], t["category"], t["priority"])
    return t


@app.post("/tickets/{id}/status")
async def set_status(id: int, request: Request):
    if request.headers.get("X-Admin-Token") != ADMIN_TOKEN:
        raise HTTPException(403, "forbidden")
    data = await request.json()
    t = storage.find(id)
    if t == None:
        raise HTTPException(404, "not found")
    st = data.get("status")
    if st not in ["open", "in progress", "resolved", "closed"]:
        raise HTTPException(400, "bad status")
    t["status"] = st
    if "assignee" in data:
        t["assignee"] = data["assignee"]
    storage.save()
    return t


@app.post("/tickets/{id}/comments")
async def add_comment(id: int, request: Request):
    data = await request.json()
    t = storage.find(id)
    if t == None:
        raise HTTPException(404, "not found")
    c = {
        "author": data.get("author", "anonymous"),
        "text": data["text"],
        "at": datetime.datetime.now().isoformat(),
    }
    t["comments"].append(c)
    storage.save()
    return t


@app.post("/tickets/{id}/reclassify")
async def reclassify(id: int, request: Request):
    if request.headers.get("X-Admin-Token") != ADMIN_TOKEN:
        raise HTTPException(403, "forbidden")
    t = storage.find(id)
    if t == None:
        raise HTTPException(404, "not found")
    t["category"] = classify(t["title"] + " " + t["description"])
    t["priority"] = get_priority(t["title"], t["description"])
    storage.save()
    return t


@app.get("/kb/search")
def kb_search(q: str):
    return kb.search(q)


@app.get("/kb/{article}")
def kb_article(article: str):
    if article in kb.KB:
        return {"id": article, "text": kb.KB[article]}
    raise HTTPException(404, "no such article")


@app.get("/stats")
def stats():
    return compute_stats(storage.TICKETS)


@app.get("/overdue")
def overdue():
    res = []
    for t in storage.TICKETS:
        if is_overdue(t):
            res.append(t)
    return res
