"""Checks the agent loop with a fake LLM: no API key or internet needed. Run: python test_offline.py"""
import json

from langchain_core.language_models.fake_chat_models import FakeListChatModel

from agent import MAX_RETRIES, solve
from checks import safe_eval


def reply(**data):
    return json.dumps(data)


def solution(result):
    return reply(solvable=True, answer=str(result), explanation="3 red and 6 green.",
                 calculations=[{"expression": "3+3*2", "result": result}])


PLAN, OK = reply(plan=["compute"]), reply(approved=True, issues="")

assert safe_eval("(18*60+5)-(14*60+30)") == 215
try:
    safe_eval("__import__('os')")
    raise AssertionError("unsafe expression was accepted")
except ValueError:
    pass

# Passes first time
out = solve("q", FakeListChatModel(responses=[PLAN, solution(9), solution(9), OK]))
assert out["status"] == "success" and out["metadata"]["retries"] == 0

# Wrong arithmetic is caught, then fixed on retry
out = solve("q", FakeListChatModel(responses=[PLAN, solution(8), solution(9), OK,
                                              PLAN, solution(9), solution(9), OK]))
assert out["answer"] == "9" and out["metadata"]["retries"] == 1

# Bad output every time: fails safely after the retry limit
out = solve("q", FakeListChatModel(responses=["not json"]))
assert out["status"] == "failed" and out["metadata"]["retries"] == MAX_RETRIES

print("All offline tests passed")
