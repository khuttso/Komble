"""Run after manually scoring five entries in the blind worksheet."""
import json
import sys
from pathlib import Path


def compare(sheet, report):
    rows = {r["id"]: r for r in report["cases"]}
    chosen = [r for r in sheet if r["manual_verdict"].strip()]
    if len(chosen) != 5 or len({r["id"] for r in chosen}) != 5:
        raise ValueError("Score exactly five distinct answers")
    lines = ["Item | Human verdict and reason | Judge score and reason | Agreement",
             "---|---|---|---"]
    count = 0
    for item in chosen:
        key = item["id"]
        row = rows[key]
        verdict = item["manual_verdict"].strip().lower()
        reason = item["manual_reason"].strip()
        if verdict not in ("pass", "fail") or not reason or item["response"] != row["result"]:
            raise ValueError("Check verdict, reason and original response for " + key)
        grade = row["judge"]
        agree = (verdict == "pass") == (grade["score"] >= 0.7)
        count += agree
        cells = [key, verdict + " - " + reason, str(grade["score"]) + " - " + grade["reason"],
                 "yes" if agree else "no"]
        lines.append(" | ".join(cell.replace("|", "&#124;").replace("\n", " ") for cell in cells))
    lines.append(f"\nAgreement {count}/5." + (" Revise the rubric and repeat." if count <= 3 else ""))
    return "\n".join(lines)


if __name__ == "__main__":
    print(compare(*(json.loads(Path(p).read_text(encoding="utf-8-sig")) for p in sys.argv[1:])))
