"""A release gate: decisions against expected results."""

CASES = [(1000, "accept"), (-5, "reject"), (0, "reject"), (20_00_000, "review"), (500, "accept")]


def system(amount):
    if amount <= 0:
        return "reject"
    return "review" if amount > 10_00_000 else "accept"


def evaluate(function, cases, minimum=0.9):
    results = [(expected, function(value)) for value, expected in cases]
    accuracy = sum(e == g for e, g in results) / len(results)
    false_accepts = sum(g == "accept" and e != "accept" for e, g in results)
    return {"accuracy": accuracy, "false_accepts": false_accepts,
            "release": accuracy >= minimum and false_accepts == 0}


print(evaluate(system, CASES))
print(evaluate(lambda amount: "accept", CASES))
