from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List

import requests

from schema import IntakeCase, MedGemmaAssessment

PROMPT_TEMPLATE = """You are MedGemma, a clinical triage assistant for a public demo.
Return ONLY valid JSON with the exact keys:
- risk_level (low, medium, high)
- summary (string)
- recommendations (array of strings)
- warnings (array of strings)
- follow_up_questions (array of strings)
No markdown. No extra keys.

Intake case:
{case_json}
"""

EMERGENCY_KEYWORDS = [
    "chest pain",
    "chest tightness",
    "shortness of breath",
    "difficulty breathing",
    "severe bleeding",
    "loss of consciousness",
    "stroke",
    "suicidal",
]


def build_prompt(case: IntakeCase) -> str:
    return PROMPT_TEMPLATE.format(case_json=case.model_dump_json())


def call_llama_cpp(server_url: str, prompt: str, temperature: float, max_tokens: int, seed: int) -> str:
    payload = {
        "prompt": prompt,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "seed": seed,
        "stop": ["\n\n"],
    }
    response = requests.post(server_url, json=payload, timeout=120)
    response.raise_for_status()
    data = response.json()

    if isinstance(data, dict):
        if "content" in data:
            return data["content"]
        if "choices" in data and data["choices"]:
            choice = data["choices"][0]
            if isinstance(choice, dict):
                if "text" in choice:
                    return choice["text"]
                if "message" in choice and isinstance(choice["message"], dict):
                    return choice["message"].get("content", "")
    raise ValueError("Unexpected response format from llama.cpp server")


def extract_json(text: str) -> Dict[str, Any]:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("No JSON object found in model output")
    candidate = text[start : end + 1]
    return json.loads(candidate)


def apply_guardrails(case: IntakeCase, assessment: MedGemmaAssessment) -> MedGemmaAssessment:
    text_blob = " ".join([case.history] + case.symptoms).lower()
    if any(keyword in text_blob for keyword in EMERGENCY_KEYWORDS):
        if assessment.risk_level != "high":
            assessment.risk_level = "high"
        warning = "Potential emergency symptoms detected. Seek urgent care or call local emergency services."
        if warning not in assessment.warnings:
            assessment.warnings.append(warning)
    return assessment


def parse_assessment(raw_text: str) -> MedGemmaAssessment:
    parsed = extract_json(raw_text)
    return MedGemmaAssessment.model_validate(parsed)


def run_case(
    case: IntakeCase,
    server_url: str,
    temperature: float,
    max_tokens: int,
    seed: int,
) -> Dict[str, Any]:
    prompt = build_prompt(case)
    raw = call_llama_cpp(server_url, prompt, temperature, max_tokens, seed)
    try:
        assessment = parse_assessment(raw)
    except Exception as exc:
        assessment = MedGemmaAssessment(
            risk_level="medium",
            summary="Unable to parse model output; defaulting to safe guidance.",
            recommendations=["Please consult a licensed clinician."],
            warnings=[f"Parsing error: {exc}"],
            follow_up_questions=["Can you clarify your main symptom and its duration?"],
        )
    assessment = apply_guardrails(case, assessment)
    return {"case_id": case.case_id, "assessment": assessment.model_dump()}


def load_cases(path: str) -> List[IntakeCase]:
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    return [IntakeCase.model_validate(item) for item in data]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run MedGemma demo cases against llama.cpp server")
    parser.add_argument("--cases", default="demo_cases.json", help="Path to demo_cases.json")
    parser.add_argument(
        "--server-url",
        default="http://localhost:8080/completion",
        help="llama.cpp server completion endpoint",
    )
    parser.add_argument("--temperature", type=float, default=0.2)
    parser.add_argument("--max-tokens", type=int, default=512)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cases = load_cases(args.cases)
    results = []
    for case in cases:
        result = run_case(case, args.server_url, args.temperature, args.max_tokens, args.seed)
        results.append(result)
        print(json.dumps(result, indent=2))
    print("\nAll cases complete.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
