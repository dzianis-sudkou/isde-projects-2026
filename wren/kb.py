import os

KB_DIR = "data/kb"

KB = {}
for name in os.listdir(KB_DIR):
    if name.endswith(".md"):
        fh = open(os.path.join(KB_DIR, name))
        KB[name[:-3]] = fh.read()
        fh.close()


def title(article):
    return KB[article].splitlines()[0].replace("# ", "")


def search(q, n=5):
    words = q.lower().split()
    results = []
    for k in KB:
        score = 0
        for w in words:
            score = score + KB[k].lower().count(w)
        if score > 0:
            results.append({"id": k, "title": title(k), "score": score})
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:n]
