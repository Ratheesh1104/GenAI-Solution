"""Run the test questions against the real LLM and log the results. Run: python evaluate.py"""
import json
import re
import time
from pathlib import Path

from agent import solve
from llm import get_llm

# (type, question, expected status, regexes that must all appear in the answer)
CASES = [
    ("easy", "If a train leaves at 14:30 and arrives at 18:05, how long is the journey?", "success", [r"\b3 h", r"\b35\b"]),
    ("easy", "Alice has 3 red apples and twice as many green apples as red. How many apples in total?", "success", [r"\b9\b"]),
    ("easy", "A meeting needs 60 minutes. Free slots: 09:00-09:30, 09:45-10:30, 11:00-12:00. Which slots fit?", "success", [r"11:00"]),
    ("easy", "What is 15% of 240?", "success", [r"\b36\b"]),
    ("easy", "A book costs 12 dollars. How much do 7 books cost?", "success", [r"\b84\b"]),
    ("easy", "A film starts at 19:15 and lasts 135 minutes. When does it end?", "success", [r"21:30"]),
    ("easy", "Sam had 20 marbles, lost 8 and then found 5. How many does he have?", "success", [r"\b17\b"]),
    ("tricky", "A night bus leaves at 23:40 and arrives at 01:10. How long is the trip?", "success", [r"\b1 h", r"\b30\b"]),
    ("tricky", "A meeting needs 45 minutes. Free slots: 09:00-09:45, 10:00-10:44. Which slots fit?", "success", [r"09:00"]),
    ("tricky", "A bat and a ball cost 1.10 dollars. The bat costs 1.00 more than the ball. What does the ball cost?", "success", [r"0\.05|\b5 cents"]),
    ("tricky", "A 10 m pole is cut into 2 m pieces. How many cuts are needed?", "success", [r"\b4\b"]),
    ("tricky", "John has some coins and gets 3 more. How many coins does he have?", "failed", [r"(?i)cannot"]),
]

if __name__ == "__main__":
    Path("logs").mkdir(exist_ok=True)
    model, correct = get_llm(), 0
    with open("logs/run_log.jsonl", "w", encoding="utf-8") as log:
        for kind, question, status, patterns in CASES:
            result = solve(question, model)
            meta = result["metadata"]
            verified = result["answer"] != "Could not produce a verified answer"
            ok = result["status"] == status and all(re.search(p, result["answer"]) for p in patterns)
            correct += ok
            record = {"type": kind, "question": question, "correct": ok, "verifier_passed": verified,
                      "retried": meta["retries"] > 0, "result": result}
            log.write(json.dumps(record, ensure_ascii=False) + "\n")
            print(f"{'PASS' if ok else 'FAIL'} [{kind}] {question}\n     {result['answer']} "
                  f"(verified={verified}, retries={meta['retries']})")
            time.sleep(5)  # shortcut: fixed pause for free-tier rate limits, raise it if you see 429 errors
    print(f"\n{correct}/{len(CASES)} correct. Full JSON in logs/run_log.jsonl")
