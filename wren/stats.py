import datetime


def compute_stats(tickets):
    by_status = {}
    by_cat = {}
    by_pri = {}
    for t in tickets:
        if t["status"] in by_status:
            by_status[t["status"]] = by_status[t["status"]] + 1
        else:
            by_status[t["status"]] = 1
        if t["category"] in by_cat:
            by_cat[t["category"]] = by_cat[t["category"]] + 1
        else:
            by_cat[t["category"]] = 1
        if t["priority"] in by_pri:
            by_pri[t["priority"]] = by_pri[t["priority"]] + 1
        else:
            by_pri[t["priority"]] = 1
    return {
        "total": len(tickets),
        "by_status": by_status,
        "by_category": by_cat,
        "by_priority": by_pri,
        "generated": str(datetime.datetime.now()),
    }


def fmt_ticket(t):
    # not used anymore
    return "#" + str(t["id"]) + " [" + t["priority"] + "] " + t["title"]
