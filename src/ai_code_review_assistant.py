from __future__ import annotations

from pathlib import Path

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_ollama import ChatOllama


SECURITY_SCHEMA = {
    "title": "security_scan",
    "type": "object",
    "properties": {
        "is_safe": {
            "type": "boolean",
            "description": "True when the code appears benign and does not contain destructive or suspicious behavior.",
        },
        "severity": {
            "type": "string",
            "description": "One of low, medium, or high.",
        },
        "risk_reason": {
            "type": "string",
            "description": "A short explanation of the main security concern, or 'None' when no issue is found.",
        },
    },
    "required": ["is_safe", "severity", "risk_reason"],
}


def read_code_from_file(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def build_review_chain(model_name: str = "llama3.1"):
    llm = ChatOllama(model=model_name)
    parser = StrOutputParser()
    security_llm = llm.with_structured_output(SECURITY_SCHEMA)

    security_prompt = PromptTemplate.from_template(
        "You are an application security reviewer performing static analysis on Python code.\n"
        "Check the code for destructive shell commands, dangerous filesystem behavior, data exfiltration, or clearly unsafe execution patterns.\n"
        "Return structured output using the provided schema.\n"
        "If the code is benign, set is_safe to true, severity to low, and risk_reason to 'None'.\n\n"
        "Code:\n{code}"
    )

    explanation_prompt = PromptTemplate.from_template(
        "Write one concise sentence describing what this Python code does.\n\n"
        "Code:\n{code}"
    )

    reviewer_prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a professional code reviewer helping a beginner improve Python code.",
            ),
            (
                "human",
                "Code:\n{code}\n\n"
                "Summary: {explanation}\n"
                "Line count: {line_count}\n"
                "Security scan: {security_scan}\n\n"
                "Write a short review with:\n"
                "1. What the code does well\n"
                "2. One or two practical improvements\n"
                "3. A revised version only if the fix is small",
            ),
        ]
    )

    security_review_prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a professional application security reviewer.",
            ),
            (
                "human",
                "Code:\n{code}\n\n"
                "Summary: {explanation}\n"
                "Security scan: {security_scan}\n\n"
                "Write a professional rejection message that:\n"
                "- explains why the code is unsafe\n"
                "- names the main risk clearly\n"
                "- gives one safer direction without providing harmful instructions",
            ),
        ]
    )

    security_chain = security_prompt | security_llm
    explanation_chain = explanation_prompt | llm | parser
    reviewer_chain = reviewer_prompt | llm | parser
    security_review_chain = security_review_prompt | llm | parser

    def choose_review(state: dict) -> str:
        chain = reviewer_chain if state["security_scan"]["is_safe"] else security_review_chain
        return chain.invoke(state)

    return (
        RunnablePassthrough.assign(
            explanation=explanation_chain,
            line_count=RunnableLambda(lambda x: len(x["code"].splitlines())),
            security_scan=security_chain,
        )
        | RunnablePassthrough.assign(review=RunnableLambda(choose_review))
    )


def review_code(code: str, model_name: str = "llama3.1") -> dict:
    chain = build_review_chain(model_name=model_name)
    return chain.invoke({"code": code})

