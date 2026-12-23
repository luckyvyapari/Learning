"""Run the golden questions with the real local models and print the score.

python evaluate.py              (CHAT_MODEL=phi4 python evaluate.py for another model)
"""

import os

from fastapi.testclient import TestClient

from app.server import create_app

ONLY = tuple(os.getenv("ONLY", "g,n,h,f").split(","))  # f was written after the last fix


def main() -> None:
    total = passed = retrieved = answerable = wrong = 0
    seconds = 0.0
    with TestClient(create_app()) as client:
        cases = [c for c in client.get("/api/tests").json() if c["id"].startswith(ONLY)]
        for case in cases:
            result = client.post(f"/api/tests/{case['id']}").json()
            total += 1
            passed += result["passed"]
            seconds += result["seconds"]
            if case["expect"] is not None:
                answerable += 1
                retrieved += result["retrieved"]
            wrong += result["status"] == "answered" and not result["passed"]
            print(f"{case['id']} {'pass' if result['passed'] else 'FAIL'} found={result['retrieved']} "
                  f"{result['status']}: {result['answer'][:90]}")
    print(f"\nPassed {passed}/{total}. Value in sources {retrieved}/{answerable}. "
          f"Wrong answers shown as correct: {wrong}. Average {seconds / total:.1f}s")


if __name__ == "__main__":
    main()
