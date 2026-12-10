# wren

A tiny IT service desk for the department: users open tickets, the desk staff
follow them up, and a small knowledge base (KB) answers the common questions.

It is a quick prototype: it works, but nobody has looked after it yet.

## Run it

```bash
pip install -r requirements.txt
fastapi dev wren/main.py
```

Run the command from the repository root (the data paths are relative to it),
then open http://127.0.0.1:8000 (open tickets) or http://127.0.0.1:8000/docs
(all the endpoints).

## What it does

- `POST /tickets` opens a ticket (`title`, `description`, `reporter`); the
  category and the priority are guessed from keywords, and the due date comes
  from the priority.
- `GET /tickets`, `GET /tickets/{id}`: list (filters `status`, `category`)
  and read tickets.
- `POST /tickets/{id}/status` and `POST /tickets/{id}/reclassify`: desk staff
  only (header `X-Admin-Token`).
- `POST /tickets/{id}/comments`: add a comment.
- `GET /kb/search?q=...` and `GET /kb/{article}`: search and read the KB
  articles in `data/kb/`.
- `GET /stats` and `GET /overdue`.

## Code

| Module | What it holds |
|---|---|
| `wren/main.py` | the web API (FastAPI) |
| `wren/tickets.py` | the ticket rules: category, priority, due date, overdue |
| `wren/storage.py` | loading and saving `data/tickets.json` |
| `wren/kb.py` | the knowledge base and its search |
| `wren/stats.py` | statistics on the tickets |

All the data in this repository is synthetic.
