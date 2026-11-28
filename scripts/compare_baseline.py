#!/usr/bin/env python3
"""基线对照增益计算（stdlib only）。

用法：
  python3 compare_baseline.py --baseline baseline_result.json --skill skill_result.json [--out comparison.json]

读取两个 result.json 的 verification 四项指标（term_consistency.rate、
segment_completeness.rate、literal_retention.rate、relation_retention.rate），
以及双语段数与术语条目数，计算 Skill 相对基础 Agent 的增量。

用途：把“更准、更全、更省时”的增益变成可复算的数字。公平对照口径：
同一 case、同一术语表口径、同一套评分脚本；baseline 与 skill 两个
result.json 必须来自相同输入材料。缺失的指标记为 null（不臆造）。
"""
import argparse
import json
import sys

METRICS = ("term_consistency", "segment_completeness",
           "literal_retention", "relation_retention")


def load(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"{path} 必须是 JSON 对象")
    return data


def _rate(verification, key):
    if not isinstance(verification, dict):
        return None
    sub = verification.get(key)
    if not isinstance(sub, dict):
        return None
    return sub.get("rate")


def _num_count(result):
    segs = result.get("bilingual_segments")
    if isinstance(segs, list):
        return len(segs)
    return None


def _term_count(result):
    tt = result.get("term_table")
    if isinstance(tt, dict) and isinstance(tt.get("terms"), list):
        return len(tt["terms"])
    return None


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--skill", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    try:
        base = load(args.baseline)
        skill = load(args.skill)
    except Exception as e:  # noqa: BLE001
        print(f"ERROR: {e}", file=sys.stderr)
        return 2

    base_v = base.get("verification")
    skill_v = skill.get("verification")

    base_metrics = {}
    skill_metrics = {}
    deltas = {}
    for m in METRICS:
        b = _rate(base_v, m)
        s = _rate(skill_v, m)
        base_metrics[m + "_rate"] = b
        skill_metrics[m + "_rate"] = s
        if b is not None and s is not None:
            deltas[m + "_rate"] = round(s - b, 4)

    base_metrics["bilingual_segments"] = _num_count(base)
    skill_metrics["bilingual_segments"] = _num_count(skill)
    base_metrics["term_entries"] = _term_count(base)
    skill_metrics["term_entries"] = _term_count(skill)

    summary = []
    for m in METRICS:
        d = deltas.get(m + "_rate")
        if d is not None:
            summary.append(f"{m} {d:+.4f}")
    if base_metrics["bilingual_segments"] is not None and \
            skill_metrics["bilingual_segments"] is not None:
        dseg = skill_metrics["bilingual_segments"] - base_metrics["bilingual_segments"]
        summary.append(f"bilingual_segments {dseg:+d}")

    report = {
        "baseline": base_metrics,
        "skill": skill_metrics,
        "delta": deltas,
        "summary": "; ".join(summary) or "无可比指标（缺失 verification）",
    }

    print("== 基线对照增益 ==")
    for k in METRICS:
        print(f"{k}: baseline={base_metrics[k + '_rate']} skill={skill_metrics[k + '_rate']} "
              f"delta={deltas.get(k + '_rate')}")
    print(f"segments: baseline={base_metrics['bilingual_segments']} "
          f"skill={skill_metrics['bilingual_segments']}")
    print(f"terms: baseline={base_metrics['term_entries']} skill={skill_metrics['term_entries']}")
    print("summary:", report["summary"])

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

    return 0


if __name__ == "__main__":
    sys.exit(main())
