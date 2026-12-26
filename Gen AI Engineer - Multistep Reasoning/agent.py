"""Planner -> Executor -> Verifier agent built with LangGraph. Run: python agent.py"""
import json
from typing import TypedDict

from langchain_core.output_parsers import JsonOutputParser
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

import prompts
from checks import check_arithmetic
from llm import get_llm

MAX_RETRIES = 2


class Plan(BaseModel):
    plan: list[str]


class Step(BaseModel):
    expression: str
    result: float


class Solution(BaseModel):
    solvable: bool
    answer: str
    explanation: str
    calculations: list[Step] = []


class Verdict(BaseModel):
    approved: bool
    issues: str = ""


class State(TypedDict, total=False):
    question: str
    plan: list[str]
    solution: Solution
    checks: list[dict]
    retries: int
    feedback: str
    error: str
    passed: bool
    retry: bool


def check(name, passed, details):
    return {"check_name": name, "passed": passed, "details": details}


def build_agent(llm):
    def ask(system, payload, schema):
        reply = llm.invoke([("system", system), ("human", json.dumps(payload))])
        return schema.model_validate(JsonOutputParser().invoke(reply))

    def planner(state):
        try:
            payload = {"question": state["question"], "feedback": state.get("feedback", "")}
            return {"plan": ask(prompts.PLANNER, payload, Plan).plan, "error": ""}
        except Exception as error:  # bad JSON or API error: count it as a failed attempt
            return {"error": f"planner: {error}"}

    def executor(state):
        if state["error"]:
            return {}
        try:
            payload = {"question": state["question"], "plan": state["plan"]}
            return {"solution": ask(prompts.EXECUTOR, payload, Solution)}
        except Exception as error:
            return {"error": f"executor: {error}"}

    def verifier(state):
        results, error = [], state["error"]
        if not error:
            solution = state["solution"]
            results.append(check("arithmetic", *check_arithmetic(solution.calculations)))
            try:
                question = {"question": state["question"]}
                independent = ask(prompts.RESOLVER, question, Solution)
                verdict = ask(prompts.VERIFIER, {
                    **question,
                    "proposed": solution.model_dump(),
                    "independent": independent.model_dump(),
                }, Verdict)
                results.append(check("independent_resolve", verdict.approved,
                                     verdict.issues or "answers agree"))
            except Exception as exception:
                error = f"verifier: {exception}"
        if error:
            results.append(check("execution", False, error[:300]))

        passed = all(r["passed"] for r in results)
        retry = not passed and state["retries"] < MAX_RETRIES
        return {
            "checks": state["checks"] + results,
            "passed": passed,
            "retry": retry,
            "retries": state["retries"] + retry,
            "feedback": "; ".join(r["details"] for r in results if not r["passed"]),
        }

    graph = StateGraph(State)
    graph.add_node("planner", planner)
    graph.add_node("executor", executor)
    graph.add_node("verifier", verifier)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "executor")
    graph.add_edge("executor", "verifier")
    graph.add_conditional_edges("verifier", lambda s: "planner" if s["retry"] else END)
    return graph.compile()


def format_result(state):
    """Turn the final graph state into the required JSON schema."""
    solution = state.get("solution")
    if state["passed"]:
        answer, explanation = solution.answer, solution.explanation
        status = "success" if solution.solvable else "failed"
    else:
        answer, status = "Could not produce a verified answer", "failed"
        failed = state["checks"][-1]["check_name"]
        explanation = f"The result did not pass verification ({failed}) after {state['retries']} retries."
    return {
        "answer": answer,
        "status": status,
        "reasoning_visible_to_user": explanation,
        "metadata": {
            "plan": " -> ".join(state.get("plan", [])),
            "checks": state["checks"],
            "retries": state["retries"],
        },
    }


def solve(question: str, llm=None) -> dict:
    if not question.strip():
        raise ValueError("question must not be empty")
    agent = build_agent(llm or get_llm())
    return format_result(agent.invoke({"question": question, "checks": [], "retries": 0}))


if __name__ == "__main__":
    model = get_llm()
    print("Type a question (empty line to quit).")
    while question := input("> ").strip():
        print(json.dumps(solve(question, model), indent=2, ensure_ascii=False))
