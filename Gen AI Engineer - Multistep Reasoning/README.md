# Multi-Step Reasoning Agent with Self-Checking

Solves word problems with a LangGraph loop and returns JSON.

```
planner -> executor -> verifier --pass--> answer
   ^                      |
   +------ retry (max 2) -+
```

## Project structure
| File | Purpose |
|---|---|
| `agent.py` | Graph, planner/executor/verifier, `solve()`, CLI |
| `prompts.py` | All prompts |
| `llm.py` | Provider switch (Groq, Anthropic, OpenAI, Gemini) |
| `checks.py` | Python arithmetic check |
| `test_offline.py` | Loop tests with a fake LLM |
| `logs/run_log.jsonl` | Example run output |
| `evaluate.py` | 7 easy and 5 tricky questions, writes `logs/run_log.jsonl` |

## How to run
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            
python agent.py                  # interactive CLI
python evaluate.py               # test suite and logs
```
Put your key in `.env`. To switch provider, change `LLM_PROVIDER`.

## Verification
1. **Arithmetic:** Python recomputes each expression the executor reports (parsed safely, no `eval`).
2. **Independent re-solve:** a second call solves the question without seeing the proposed answer, then the verifier compares both.

If either fails, the reason goes back to the planner. After 2 retries the status is `failed` and the unverified answer is not shown.

## Assumptions
- An end time earlier than the start time means the next day.
- A slot exactly as long as the meeting fits.
- Missing or ambiguous information returns `status: failed` with the reason.

## Example run logs
`logs/run_log.jsonl` holds 12 questions with the final JSON, verifier result and retry flag.
All 12 were correct, with no retries.

## Prompt documentation

### Why the prompts are designed this way
- Planner, executor, re-solver and verifier each have one job, which makes failures easier to trace.
- Each prompt asks for a fixed JSON format, which the code validates with Pydantic.
- Each includes examples to show the expected output.
- The executor writes times as minutes, so Python can recompute the arithmetic.
- The re-solver never sees the proposed answer, so it can't simply agree with it.
- Missing information returns "Cannot be determined" instead of a guess.

### What didn't work well
- For the unanswerable coins question, the planner still planned to solve it using a variable. Only the executor recognised that information was missing.
- The arithmetic check passes automatically when there is nothing to calculate, so it adds no protection there.
- All 12 questions passed on the first attempt, so these tests did not exercise retries with a real model.

### What I would improve with more time
- Let the planner flag unanswerable questions.
- Use a different model for verification, to reduce shared mistakes.
- Add code checks for time-slot constraints.
- Add harder test questions that trigger retries.
- Use each provider's native structured output.

## Limitations
- Both solvers use the same model, so they can make the same mistake.
- The arithmetic check covers only the reported expressions, not whether they model the question correctly.
- Each attempt takes 4 LLM calls.