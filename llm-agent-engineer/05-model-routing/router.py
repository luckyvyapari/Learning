"""Cascade: cheap model first, escalate when the check fails."""

PRICE = {"small": 1, "big": 10}


def small_model(text):
    return {"total": 118} if "clean" in text else {"total": 181}


def big_model(text):
    return {"total": 118}


def valid(result):
    return result["total"] == 100 + 18


def route(text):
    result, cost = small_model(text), PRICE["small"]
    if valid(result):
        return "small", cost
    result, cost = big_model(text), cost + PRICE["big"]
    return ("big", cost) if valid(result) else ("human", cost)


calls = [route(t) for t in ["clean 1", "clean 2", "clean 3", "messy"]]
print(calls, "total cost", sum(c for _, c in calls), "vs all big", 4 * PRICE["big"])
