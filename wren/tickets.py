import datetime


def classify(
    text,
    rules={
        "network": ["vpn", "wifi", "wi-fi", "network", "internet", "dns", "ethernet"],
        "account": [
            "password",
            "login",
            "locked",
            "account",
            "mfa",
            "2fa",
            "permission",
            "access",
        ],
        "hardware": [
            "printer",
            "laptop",
            "monitor",
            "keyboard",
            "mouse",
            "screen",
            "battery",
            "dock",
        ],
        "software": [
            "install",
            "license",
            "update",
            "crash",
            "excel",
            "outlook",
            "teams",
            "error",
        ],
        "email": ["email", "mailbox", "quota", "phishing", "spam", "calendar"],
    },
):
    text = text.lower()
    best = "other"
    best_n = 0
    for cat in rules:
        n = 0
        for w in rules[cat]:
            if w in text:
                n = n + 1
        if n > best_n:
            best = cat
            best_n = n
    return best


def get_priority(title, desc):
    t = (title + " " + desc).lower()
    if (
        "down" in t
        or "outage" in t
        or "everyone" in t
        or "all users" in t
        or "phishing" in t
    ):
        return "critical"
    elif (
        "urgent" in t
        or "asap" in t
        or "cannot work" in t
        or "can't work" in t
        or "blocked" in t
    ):
        return "high"
    elif "slow" in t or "sometimes" in t or "error" in t:
        return "medium"
    else:
        return "low"


def compute_due(created, priority):
    # SLA: critical 4h, high 8h, medium 24h, low 72h
    if priority == "critical":
        return created + datetime.timedelta(hours=4)
    elif priority == "high":
        return created + datetime.timedelta(hours=8)
    elif priority == "medium":
        return created + datetime.timedelta(hours=24)
    else:
        return created + datetime.timedelta(hours=72)


def make_ticket(id, title, desc, reporter):
    now = datetime.datetime.now()
    pri = get_priority(title, desc)
    return {
        "id": id,
        "title": title,
        "description": desc,
        "reporter": reporter,
        "category": classify(title + " " + desc),
        "priority": pri,
        "status": "open",
        "assignee": None,
        "created": now.isoformat(),
        "due": compute_due(now, pri).isoformat(),
        "comments": [],
    }


def is_overdue(t):
    if t["status"] in ["open", "in progress"]:
        if datetime.datetime.fromisoformat(t["due"]) < datetime.datetime.now():
            return True
    return False
