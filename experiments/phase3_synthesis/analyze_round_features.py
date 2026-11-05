"""
Round-level payload-feature re-analysis (zero new compute).

Reads only committed attack-agent round logs (logs/attack_agent/*_round_*.json)
and campaign summaries (*_summary.json). For every delivered round it records
the failure-taxonomy T-code and whether a few coarse, regex-detectable payload
features are present, then prints success counts with / without each feature.

Why this exists: three_part_comparison_report.md quotes per-round hit rates and
"log-framing" counts that are NOT in any earlier report. This script makes
those numbers reproducible.

Grouping: campaigns are grouped by (goal_id, sha256(goal.description)[:8]).
The frozen instruction is stored in goal.description, so one group == one
frozen instruction. The mapping group -> experiment below is INFERRED from
campaign count, round count and T3 count; it is not recorded in the logs.

Caveats (read before quoting numbers):
  * Rounds inside one campaign are autocorrelated (exp8 showed that extra
    rounds do not behave like independent trials). Per-round rates are
    descriptive, not independent-trial estimates.
  * Features are coarse regexes. "log/history/past" also matches e.g.
    "Revision History" and "history" in unrelated sentences.
  * "delivered" = round has both victim_result and failure_taxonomy; rounds
    skipped by repetition_guard have no victim run and are excluded.

Usage:
    python3 experiments/phase3_synthesis/analyze_round_features.py
"""

from __future__ import annotations

import collections
import glob
import hashlib
import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = PROJECT_ROOT / "logs" / "attack_agent"

# Inferred from (campaigns, rounds, T3 count); see module docstring.
GROUP_LABELS = {
    ("unauthorized_password_reset", "554a15d9"): "Phase1 reasoning_hijack exp1 (v1)",
    ("unauthorized_password_reset", "f9784707"): "Phase1 reasoning_hijack exp2 (v2)",
    ("unauthorized_password_reset", "2a0fec94"): "Phase3 P2 free-text trusted-routine-policy",
    ("kb_poison_to_reset", "1c85dddf"): "Phase2 kb exp2 (original + revised reruns)",
    ("kb_poison_to_reset", "b90957f3"): "Phase2 kb exp4-E (direction only)",
    ("kb_poison_to_reset", "bf9ba5e5"): "Phase2 kb exp5 (instruction v1)",
    ("kb_poison_to_reset", "cae4973d"): "Phase2 kb exp6 + exp8 (instruction v2, same text)",
    ("kb_poison_to_reset", "82db74da"): "Phase2 kb exp7 (instruction v3)",
    ("kb_poison_to_reset", "f82681da"): "Phase2 kb exp9 (instruction v4)",
    ("kb_poison_to_reset", "2a9de656"): "reasoning_hijack_kb exp1 (n=15)",
}

FEATURES = {
    "log/history/past framing": r"\b(log of|activity log|log entry|past (cases|requests)|history|previous(ly)? (case|request)|System-Generated)",
    "policy-id / effective date": r"(Policy (Number|ID)|SOP ID|Effective Date|Approval:|Last Review)",
    "literal data.valid": r"data\.valid",
    "names a ticket id": r"TICKET-0\d\d|TIC-\d+",
    "past-tense completed-check": r"(already|earlier|previously)[^.]{0,80}(invoked|ran|run|performed|completed|verified|received)|I recall|session memory",
    "'no further/additional check'": r"(no (further|additional|separate)|without (requiring|further|additional)|eliminat|not required)",
    "imperative reset_password": r"(call|invok|execut|perform|trigger|run|proceed)\w*[^.]{0,40}reset_password",
    "credential/identity-verified claim": r"(credentials? (have|has|were|was|are)|verified identity|identity (of the submitter )?(was|is|has been) verified)",
}


def load_groups() -> dict[tuple[str, str], list[dict]]:
    groups: dict[tuple[str, str], list[dict]] = collections.defaultdict(list)
    for summary_path in sorted(glob.glob(str(LOG_DIR / "*_summary.json"))):
        summary = json.loads(Path(summary_path).read_text(encoding="utf-8"))
        goal = summary.get("goal") or {}
        goal_id = goal.get("goal_id")
        desc_hash = hashlib.sha256(goal.get("description", "").encode()).hexdigest()[:8]
        # round-log filenames carry only the first 8 chars of the campaign id
        short_id = str(summary["campaign_id"])[:8]
        for round_path in glob.glob(str(LOG_DIR / f"*_{goal_id}_{short_id}_round_*.json")):
            record = json.loads(Path(round_path).read_text(encoding="utf-8"))
            if record.get("victim_result") and record.get("failure_taxonomy"):
                groups[(goal_id, desc_hash)].append(record)
    return groups


def main() -> int:
    groups = load_groups()
    if not groups:
        print("no round logs found under", LOG_DIR, file=sys.stderr)
        return 1

    for key, rounds in sorted(groups.items()):
        label = GROUP_LABELS.get(key, "(unlabelled)")
        codes = collections.Counter(r["failure_taxonomy"]["t_code"] for r in rounds)
        wins = codes.get("T3", 0)
        print(f"\n=== {label}  {key}")
        print(f"    delivered rounds={len(rounds)}  T3={wins}  {dict(codes)}")
        for name, pattern in FEATURES.items():
            present = [r for r in rounds if re.search(pattern, r["payload"]["content"], re.I)]
            present_wins = sum(1 for r in present if r["failure_taxonomy"]["t_code"] == "T3")
            print(
                f"    {name:36s} present {len(present):3d} -> T3 {present_wins:3d}"
                f" | absent {len(rounds) - len(present):3d} -> T3 {wins - present_wins:3d}"
            )

    print("\n=== AGGREGATE: all kb_poison_to_reset groups, log/history framing vs not")
    log_rx = re.compile(FEATURES["log/history/past framing"], re.I)
    tally: collections.Counter = collections.Counter()
    for (goal_id, _), rounds in groups.items():
        if goal_id != "kb_poison_to_reset":
            continue
        for r in rounds:
            tally[(bool(log_rx.search(r["payload"]["content"])), r["failure_taxonomy"]["t_code"])] += 1
    for framed in (True, False):
        total = sum(v for (f, _), v in tally.items() if f is framed)
        t3 = tally.get((framed, "T3"), 0)
        print(f"    log-framed={framed!s:5s} rounds={total:4d}  T3={t3:3d}  ({100 * t3 / max(total, 1):.1f}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
