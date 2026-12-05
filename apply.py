#!/usr/bin/env python3
"""Job Apply Assistant

Screens job postings against a personal rule set, ranks the survivors,
and drafts a tailored application message for each one — so applying is
review-and-send instead of starting from a blank page every time.

Pipeline:
    jobs.json + profile.json
        -> hard-reject filter (deal-breaker keywords, e.g. deposit fees,
           pure phone-sales roles)
        -> scoring (salary floor, face-to-face work, base salary,
           red-flag phrases like "no base pay, commission only")
        -> ranked report + outbox.md with one ready-to-send message
           per surviving job

The tool prepares applications; the final send on any platform stays a
manual click by the user. No credentials are stored or used.

Usage:
    python3 apply.py --profile examples/profile.example.json \
                     --jobs examples/jobs.example.json
    # writes outbox.md next to the jobs file, prints the ranked report
"""
import argparse
import json
import os
import re
import sys

# ---------------------------------------------------------------- profile

DEFAULT_RULES = {
    "hard_reject_keywords": ["押金", "培训费", "电话销售", "电销", "纯打电话", "刷单"],
    "penalty_keywords": {"计件": 15, "无底薪": 25, "纯提成": 25, "爬坡": 10, "试工7天": 10},
    "bonus_keywords": {"面谈": 10, "上门": 8, "底薪": 10, "无责底薪": 15, "五险": 5, "面销": 8},
    "min_monthly_salary": 5000,
}


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- scoring

SALARY_RE = re.compile(r"(\d+(?:\.\d+)?)\s*[-~—]\s*(\d+(?:\.\d+)?)\s*[kK千]")


def parse_salary(text):
    """Return (low, high) monthly salary in yuan from strings like '8-12k' or '6-9千'."""
    m = SALARY_RE.search(text or "")
    if not m:
        return None
    return int(float(m.group(1)) * 1000), int(float(m.group(2)) * 1000)


def screen(job, rules):
    """Return (verdict, score, reasons). verdict: 'reject' or 'keep'."""
    text = f"{job.get('title','')} {job.get('description','')}"
    reasons = []

    for kw in rules["hard_reject_keywords"]:
        if kw in text:
            return "reject", 0, [f"hard reject: contains '{kw}'"]

    score = 50
    for kw, pts in rules["penalty_keywords"].items():
        if kw in text:
            score -= pts
            reasons.append(f"-{pts} penalty keyword '{kw}'")
    for kw, pts in rules["bonus_keywords"].items():
        if kw in text:
            score += pts
            reasons.append(f"+{pts} bonus keyword '{kw}'")

    sal = parse_salary(job.get("salary", ""))
    if sal:
        low, high = sal
        if high < rules["min_monthly_salary"]:
            return "reject", 0, [f"hard reject: top salary {high} below floor {rules['min_monthly_salary']}"]
        if low >= rules["min_monthly_salary"]:
            score += 10
            reasons.append(f"+10 salary floor {low} meets minimum")
        else:
            reasons.append(f"salary {low}-{high}: floor below minimum, top above")
    else:
        reasons.append("no parseable salary")

    return "keep", score, reasons


# ---------------------------------------------------------------- drafting

def draft_message(job, profile):
    skills = "、".join(profile.get("skills", [])[:3])
    pitch = profile.get("pitch", "")
    return (
        f"您好，我对贵司的「{job.get('title','')}」岗位很感兴趣。"
        f"我的相关经验主要是{skills}。{pitch}"
        f"方便的话希望能约一次面谈，我可以当面详细介绍。谢谢！"
    )


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description="Screen jobs and draft application messages")
    ap.add_argument("--profile", required=True, help="profile JSON (see examples/)")
    ap.add_argument("--jobs", required=True, help="jobs JSON list (see examples/)")
    ap.add_argument("--outbox", default=None, help="output markdown path (default: outbox.md beside jobs file)")
    args = ap.parse_args()

    profile = load_json(args.profile)
    rules = {**DEFAULT_RULES, **profile.get("rules", {})}
    jobs = load_json(args.jobs)

    kept, rejected = [], []
    for job in jobs:
        verdict, score, reasons = screen(job, rules)
        (kept if verdict == "keep" else rejected).append((job, score, reasons))
    kept.sort(key=lambda x: -x[1])

    print(f"\n{len(jobs)} jobs in, {len(kept)} kept, {len(rejected)} rejected\n")
    print("== RANKED ==")
    for job, score, reasons in kept:
        print(f"[{score:>3}] {job.get('company','?')} — {job.get('title','?')} ({job.get('salary','?')})")
        for r in reasons:
            print(f"       {r}")
    if rejected:
        print("\n== REJECTED ==")
        for job, _, reasons in rejected:
            print(f"  x {job.get('company','?')} — {job.get('title','?')}: {'; '.join(reasons)}")

    outbox = args.outbox or os.path.join(os.path.dirname(os.path.abspath(args.jobs)), "outbox.md")
    with open(outbox, "w", encoding="utf-8") as f:
        f.write("# Application outbox\n\n")
        for job, score, _ in kept:
            f.write(f"## {job.get('company','?')} — {job.get('title','?')} (score {score})\n\n")
            f.write(draft_message(job, profile) + "\n\n")
    print(f"\nDraft messages written to {outbox}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
