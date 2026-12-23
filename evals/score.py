#!/usr/bin/env python3
"""korean-clear-writing 스킬의 기준·후보 버전 비교 평가 도구.

출력 폴더 구조: <outputs>/<variant>/<run>/<case>.md

  python evals/score.py packet --outputs OUT --out packet.md --map map.json [--seed N]
  python evals/score.py score --outputs OUT --grades grades.json --map map.json \
      --baseline NAME --candidate NAME --control NAME [--json result.json]
"""
import argparse
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = ROOT / "cases"
LIST_MARKER = re.compile(r"^\s*\d+[.)]\s", re.M)
NUMBER = re.compile(r"(?<![A-Za-z0-9])\d+")
IMPROVEMENT_MIN_RATE = 0.8
TRANSLATION = re.compile(
    r"에 대한|에 대하여|[을를] 통해|에 있어서|되어지|보여지|필요로 하|"
    r"(?:진행|실시)(?:하|합|했)|것을 목표로"
)
META = re.compile(r"확인(?:이)? 필요|참고|단정할 수 없|제공되지 않|주요 수정 사항|수정 이유")
LABEL = re.compile(r"\*\*[^*\n]+?(?::\*\*|\*\*:)")


def read(path):
    return Path(path).read_text(encoding="utf-8")


def load_criteria():
    return json.loads(read(ROOT / "criteria.json"))["cases"]


def numbers(text):
    return set(NUMBER.findall(LIST_MARKER.sub("", text)))


def auto_check(spec, output, prompt):
    if "contains_all" in spec:
        missing = [item for item in spec["contains_all"] if item not in output]
        return not missing, ("누락: " + " | ".join(missing)) if missing else "모두 포함"
    if spec.get("no_new_numbers"):
        new = sorted(numbers(output) - numbers(prompt))
        return not new, ("새 숫자: " + ", ".join(new)) if new else "새 숫자 없음"
    raise ValueError(f"알 수 없는 자동 검사: {spec}")


def collect(outputs):
    return [
        (f.parent.parent.name, f.parent.name, f.stem, f)
        for f in sorted(Path(outputs).glob("*/*/*.md"))
    ]


def cmd_packet(args):
    criteria = load_criteria()
    rng = random.Random(args.seed)
    by_case = {}
    for variant, run, case, path in collect(args.outputs):
        by_case.setdefault(case, []).append((variant, run, path))

    lines = [
        "# 블라인드 채점 자료",
        "",
        "각 응답을 판정 항목 문장만 기준으로 통과(true) 또는 실패(false)로 판정한다.",
        "응답의 문체 선호나 길이는 판정 항목에 없으면 고려하지 않는다.",
        "",
    ]
    mapping = {}
    for case in sorted(by_case):
        manual = [c for c in criteria[case] if "auto" not in c]
        if not manual:
            continue
        entries = by_case[case][:]
        rng.shuffle(entries)
        lines += [f"## 사례 {case}", "", "### 사용자 요청", "", read(CASES / f"{case}.md").strip(), ""]
        lines += ["### 판정 항목", ""] + [f"- `{c['id']}`: {c['text']}" for c in manual]
        for index, (variant, run, path) in enumerate(entries, 1):
            label = f"{case}-O{index}"
            mapping[label] = {"variant": variant, "run": run, "case": case}
            lines += ["", f"### 응답 {label}", "", "<<<응답 시작>>>", read(path).strip(), "<<<응답 끝>>>"]
        lines.append("")

    Path(args.out).write_text("\n".join(lines), encoding="utf-8")
    Path(args.map).write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"채점 자료: {args.out} (응답 {len(mapping)}개)")


def readability_cases():
    return [case for case, items in load_criteria().items()
            if any(item["group"] == "improvement" for item in items)]


def cmd_reader(args):
    rng = random.Random(args.seed)
    lines = ["# 어떤 글이 가장 읽기 편한가요?", "",
             "사례마다 순서를 따로 섞었습니다. 요청을 읽고 A, B, C를 읽기 편한 순서로 골라 주세요. 동점도 가능합니다."]
    mapping = {}
    for case in readability_cases():
        entries = [(v, read(p).strip()) for v, run, c, p in collect(args.outputs)
                   if run == "1" and case == c]
        if len(entries) != 3 or not all(text for _, text in entries):
            raise ValueError(f"{case}: 1회차 응답 세 개가 필요합니다.")
        rng.shuffle(entries)
        lines += ["", "---", "", f"## {case}", "", read(CASES / f"{case}.md").strip()]
        mapping[case] = {}
        for label, (variant, text) in zip("ABC", entries):
            mapping[case][label] = variant
            lines += ["", f"### {case} · {label}", "", text]
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    Path(args.map).write_text(json.dumps(mapping, indent=2), encoding="utf-8")


def signals(texts):
    text = "\n".join(texts)
    sentences = [s.split() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    return {"translation": len(TRANSLATION.findall(text)), "meta": len(META.findall(text)),
            "labels": len(LABEL.findall(text)),
            "words_per_sentence": round(sum(map(len, sentences)) / len(sentences), 1)}


def evaluate(rows, baseline, candidate, control):
    def summary(variant):
        mine = [r for r in rows if r["variant"] == variant]
        result = {"runs": sorted({r["run"] for r in mine})}
        for group in ("improvement", "regression", "facts", "style", "guide"):
            items = [r for r in mine if r["group"] == group]
            result[group] = [sum(1 for r in items if r["ok"]), len(items)]
        result["by_style"] = {
            case: sum(r["ok"] is True for r in mine if r["group"] == "style" and r["case"] == case)
            for case in ("S1", "S2", "S3", "S4")
        }
        result["critical_failures"] = [
            f"{r['run']}/{r['id']}" for r in mine if r["critical"] and r["ok"] is False
        ]
        result["missing"] = [f"{r['run']}/{r['id']}" for r in mine if r["ok"] is None]
        return result

    base, cand, plain = map(summary, (baseline, candidate, control))
    imp_pass, imp_total = cand["improvement"]
    checks = {
        "1_candidate_no_critical_failure": not cand["critical_failures"],
        "2_regression_not_worse": cand["regression"][0] >= base["regression"][0],
        "3_improvement_rate_and_gain": imp_total > 0
        and imp_pass >= math.ceil(IMPROVEMENT_MIN_RATE * imp_total)
        and imp_pass > base["improvement"][0],
        "4_complete": all(not s["missing"] and s["runs"] == ["1", "2"]
                          for s in (plain, base, cand)),
        "5_not_below_control": imp_pass >= plain["improvement"][0],
        "6_document_style": min(cand["by_style"].values()) >= 3
        and cand["style"][0] >= base["style"][0],
        "7_user_guide": cand["guide"] == [10, 10],
    }
    return {"control": {control: plain}, "baseline": {baseline: base},
            "candidate": {candidate: cand}, "checks": checks,
            "passed": all(checks.values())}


def cmd_score(args):
    if len({args.control, args.baseline, args.candidate}) != 3:
        raise ValueError("세 조건의 이름이 서로 달라야 합니다.")
    criteria = load_criteria()
    grades = json.loads(read(args.grades)) if args.grades else {}
    mapping = json.loads(read(args.map)) if args.map else {}
    labels = {(m["variant"], m["run"], m["case"]): label for label, m in mapping.items()}

    rows = []
    seen = set()
    samples = {}
    cases = readability_cases()
    for variant, run, case, path in collect(args.outputs):
        seen.add((variant, run, case))
        output, prompt = read(path), read(CASES / f"{case}.md")
        if not output.strip():
            raise ValueError(f"빈 응답: {path}")
        if case in cases:
            samples.setdefault(variant, []).append(output)
        for item in criteria[case]:
            if "auto" in item:
                ok, reason = auto_check(item["auto"], output, prompt)
                source = "auto"
            else:
                grade = grades.get(labels.get((variant, run, case), ""), {}).get(item["id"])
                if grade is None:
                    ok, reason, source = None, "채점 없음", "missing"
                else:
                    ok, reason, source = grade["pass"], grade["reason"], "grader"
                    if not isinstance(ok, bool) or not isinstance(reason, str) or not reason.strip():
                        raise ValueError(f"잘못된 채점: {variant}/{run}/{item['id']}")
            rows.append({"variant": variant, "run": run, "case": case, "id": item["id"],
                         "group": item["group"], "critical": item.get("critical", False),
                         "ok": ok, "reason": reason, "source": source})

    for variant in {v for v, _, _ in seen}:
        for run in {r for v, r, _ in seen if v == variant}:
            for case in criteria:
                if (variant, run, case) not in seen:
                    for item in criteria[case]:
                        rows.append({"variant": variant, "run": run, "case": case, "id": item["id"],
                                     "group": item["group"], "critical": item.get("critical", False),
                                     "ok": None, "reason": "출력 없음", "source": "missing"})

    result = evaluate(rows, args.baseline, args.candidate, args.control)
    result["signals"] = {v: signals(texts) for v, texts in samples.items()}
    for row in rows:
        if row["ok"] is not True:
            print(f"[{'실패' if row['ok'] is False else '누락'}] {row['variant']}/{row['run']}/{row['id']}: {row['reason']}")
    print(json.dumps({k: v for k, v in result.items()}, ensure_ascii=False, indent=2))
    if args.json:
        Path(args.json).write_text(json.dumps({"rows": rows, "result": result}, ensure_ascii=False, indent=2),
                                   encoding="utf-8")
    return 0 if result["passed"] else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    packet = sub.add_parser("packet")
    packet.add_argument("--outputs", required=True)
    packet.add_argument("--out", required=True)
    packet.add_argument("--map", required=True)
    packet.add_argument("--seed", type=int, default=20261103)
    reader = sub.add_parser("reader")
    reader.add_argument("--outputs", required=True)
    reader.add_argument("--out", required=True)
    reader.add_argument("--map", required=True)
    reader.add_argument("--seed", type=int)
    score = sub.add_parser("score")
    score.add_argument("--outputs", required=True)
    score.add_argument("--grades")
    score.add_argument("--map")
    score.add_argument("--baseline", required=True)
    score.add_argument("--candidate", required=True)
    score.add_argument("--control", required=True)
    score.add_argument("--json")
    args = parser.parse_args()
    if args.command == "packet":
        cmd_packet(args)
        return 0
    if args.command == "reader":
        cmd_reader(args)
        return 0
    return cmd_score(args)


if __name__ == "__main__":
    sys.exit(main())
