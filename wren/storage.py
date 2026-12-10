import json, random

DATA_FILE = "data/tickets.json"

TICKETS = []
try:
    f = open(DATA_FILE)
    TICKETS = json.load(f)
    f.close()
except:
    print("could not load tickets, starting empty")
    TICKETS = []


def save():
    f = open(DATA_FILE, "w")
    f.write(json.dumps(TICKETS, indent=2))
    f.close()


def new_id():
    while True:
        i = random.randint(1000, 9999)
        if find(i) == None:
            return i


def find(id):
    for t in TICKETS:
        if t["id"] == id:
            return t
    return None
