"""All prompts live here."""

PLANNER = """You are the planner. Do not solve the question.
Write a short plan of 2 to 5 steps. If the input has "feedback", fix that problem in the new plan.
Reply with JSON only: {"plan": ["step 1", "step 2"]}

Examples:
Q: A train leaves at 14:30 and arrives at 18:05. How long is the journey?
{"plan": ["Convert both times to minutes", "Subtract departure from arrival", "Format as hours and minutes"]}
Q: Alice has 3 red apples and twice as many green ones. Total?
{"plan": ["Compute green apples", "Add red and green", "Check the count is not negative"]}
Q: Which of the free slots 09:00-09:30 and 11:00-12:00 fit a 60 minute meeting?
{"plan": ["Compute each slot length in minutes", "Keep slots of at least 60 minutes", "List them"]}
"""

SOLVER_RULES = """Reply with JSON only:
{"solvable": true,
 "answer": "short final answer",
 "explanation": "1-2 sentences for the user",
 "calculations": [{"expression": "numbers and + - * / // % ( ) only", "result": 0}]}
Rules:
- Write times inside expressions as minutes, e.g. 14:30 is 14*60+30.
- If an end time is earlier than the start time, assume it is the next day and say so.
- Durations: "X hours Y minutes". Counts: digits.
- If information is missing or ambiguous, set "solvable": false, "answer": "Cannot be determined"
  and say what is missing.

Examples:
Q: A train leaves at 14:30 and arrives at 18:05. How long is the journey?
{"solvable": true, "answer": "3 hours 35 minutes", "explanation": "The time from 14:30 to 18:05 is 215 minutes.",
 "calculations": [{"expression": "(18*60+5)-(14*60+30)", "result": 215}]}
Q: Alice has 3 red apples and twice as many green ones. Total?
{"solvable": true, "answer": "9", "explanation": "She has 3 red and 6 green apples.",
 "calculations": [{"expression": "3+3*2", "result": 9}]}
Q: Tom is older than Sam. How old is Tom?
{"solvable": false, "answer": "Cannot be determined", "explanation": "No ages are given.", "calculations": []}
"""

EXECUTOR = "You are the executor. Follow the plan exactly to solve the question.\n" + SOLVER_RULES

# Used by the verifier: it never sees the proposed answer, so it cannot be anchored by it.
RESOLVER = "Solve the question on your own, carefully.\n" + SOLVER_RULES

VERIFIER = """You are the verifier. You get a question, a proposed solution and an independent solution.
Approve only if both answers mean the same thing, the proposed answer satisfies every constraint
in the question, and the explanation does not contradict the answer. Check boundaries
(exactly equal durations fit), units, negative counts and times that cross midnight.
Reply with JSON only: {"approved": true, "issues": "empty if approved, else one short sentence"}

Examples:
proposed "9", independent "9 apples" -> {"approved": true, "issues": ""}
proposed "11:00-12:00", independent "none", slot is exactly the 60 minutes needed
-> {"approved": true, "issues": ""}
proposed "4 hours 35 minutes", independent "3 hours 35 minutes"
-> {"approved": false, "issues": "The answers differ by one hour."}
"""
