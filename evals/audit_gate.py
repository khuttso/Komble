"""Live gate. Run from repository root with python -m evals.audit_gate."""
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import yaml
from project.backend.app import grounding, index
from project.backend.app.config import setting
from project.backend.app.llm import ModelGateway
from .judge import judge


def valid(case, result):
    if case["expect"] == "refusal":
        return not result["grounded"] and result["reason"] == "below_threshold"
    text = result["answer"]
    if case["type"] == "format" and len(re.findall(r"[.!?]+(?:\s|$)", text)) != 1:
        return False
    return (result["grounded"]
            and set(case["must_cite"]) <= {c["document"] for c in result["citations"]}
            and all(t.casefold() in text.casefold() for t in case["must_mention"]))


def main():
    cases = yaml.safe_load(Path("evals/golden.yaml").read_text())["cases"]
    if Counter(c["type"] for c in cases) != dict(factual=3, reasoning=2, edge=2, refusal=2, format=1):
        raise SystemExit("Invalid golden set mix")
    writer, reviewer = setting("OPENROUTER_TEXT_MODEL"), setting("JUDGE_MODEL")
    if not setting("OPENROUTER_API_KEY") or not writer or not reviewer or writer.split("/")[0] == reviewer.split("/")[0]:
        raise SystemExit("Configure the provider key and two different-provider free models from distinct families")
    client = ModelGateway(model=reviewer)
    index.build()
    rows = []
    for case in cases:
        row = {"id": case["id"], "passed": False}
        stage = "answer"
        try:
            result = grounding.answer(case["question"])
            row["result"] = result
            if valid(case, result):
                sources = [c["excerpt"] for c in result["citations"]] or list(dict(index.documents()).values())
                stage = "judge"
                grade = judge(client, case["question"], result["answer"], sources)
                row["judge"] = grade.model_dump()
                row["passed"] = grade.score >= 0.7
            else:
                row["failure"] = "route, citation, term or format"
        except Exception as exc:
            row["failure"] = stage + " " + type(exc).__name__
            from project.backend.app.llm import ModelError
            if isinstance(exc, ModelError):
                row["failure"] += f" HTTP {exc.status}"
                match = re.search(r"HTTP (\d{3})", str(exc))
                if match:
                    row["failure"] += " upstream " + match.group(1)
                elif "did not finish" in str(exc):
                    reason = re.search(r"\((length|content_filter|tool_calls|other)\)", str(exc))
                    row["failure"] += " incomplete output " + (reason.group(1) if reason else "unknown")
                elif "zero-price" in str(exc):
                    row["failure"] += " model unavailable"

        rows.append(row)
        print("PASS" if row["passed"] else "FAIL", row["id"], row.get("failure", "judge"))
    directory = Path("project/runtime/audit")
    directory.mkdir(parents=True, exist_ok=True)
    name = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ.json")
    (directory / name).write_text(json.dumps(dict(writer=writer, judge=reviewer, cases=rows), indent=2))
    blind = [{"id": c["id"], "question": c["question"], "response": r["result"],
              "manual_verdict": "", "manual_reason": ""}
             for c, r in zip(cases, rows) if "judge" in r]
    (directory / "score-first.json").write_text(json.dumps(blind, indent=2))
    count = sum(r["passed"] for r in rows)
    print(f"{count}/10 passed | pass rate {count/10:.2f} | threshold 0.7")
    return int(count < 7)


if __name__ == "__main__":
    raise SystemExit(main())
