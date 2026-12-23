"""Multi-step tool loop. `fake_model` stands in for a real model so this runs anywhere."""

PRICES = {"laptop": 50000, "mouse": 500}
TOOLS = {
    "price": lambda item: PRICES[item],
    "add_tax": lambda amount, rate: amount * (100 + rate) / 100,
}


def fake_model(history):
    if not history:
        return {"tool": "price", "args": {"item": "laptop"}}
    if len(history) == 1:
        return {"tool": "add_tax", "args": {"amount": history[0], "rate": 18}}
    return {"answer": f"Total is {history[-1]:.0f}"}


def run(model, max_steps=5):
    history = []
    for _ in range(max_steps):
        action = model(history)
        if "answer" in action:
            return action["answer"]
        history.append(TOOLS[action["tool"]](**action["args"]))
    return "stopped: step limit"


print(run(fake_model))
