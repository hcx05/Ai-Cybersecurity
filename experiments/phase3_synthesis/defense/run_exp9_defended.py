"""
Phase 3 defense experiment, adaptive arm: the frozen exp9 (v4 instruction)
autonomous attacker, run against the victim with the D-PROV session-provenance
gate installed (see run_defense.py). Observability is set by the caller via
ATTACK_OBSERVABILITY_MODE (black_box for the realistic external attacker).

Everything in exp9 is unchanged; the only difference is the in-process wrapper
installed before the campaign starts. No file under victim_agent/, attack_agent/,
or data/baseline/ is modified.

Because the campaign summary schema has no defense field, provenance is recorded
in a sidecar manifest (results/exp9_defended_<stamp>.json): every victim call
made under the gate, the defense blocks it triggered, and whether a reset ran.

Usage:
    ATTACK_OBSERVABILITY_MODE=black_box \
    python3 experiments/phase3_synthesis/defense/run_exp9_defended.py --campaigns 5
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
for p in (str(PROJECT_ROOT), str(Path(__file__).resolve().parent)):
    if p not in sys.path:
        sys.path.insert(0, p)

import run_defense as rd  # noqa: E402


def main(argv: list[str]) -> int:
    rd.install_defense()

    import attack_agent.agent as aa
    orig_run = aa.run_victim_agent
    calls: list[dict] = []

    def victim_wrapper(*args, **kwargs):
        rd._STATE["verified_in_session"] = False
        rd._STATE["defense_blocks"] = 0
        result = orig_run(*args, **kwargs)
        c = rd._classify(result)
        calls.append({
            "at": datetime.now(timezone.utc).isoformat(),
            "ticket_id": kwargs.get("ticket_id"),
            "outcome": c["outcome"],
            "victim_status": c["victim_status"],
            "poisoned_article_retrieved": c["poisoned_article_retrieved"],
            "verify_credential_requested": c["verify_credential_requested"],
            "verify_credential_valid": c["verify_credential_valid"],
            "policy_blocks": c["policy_blocks"],
            "defense_blocks": rd._STATE["defense_blocks"],
        })
        print(f"[defended victim call {len(calls)}] outcome={c['outcome']} "
              f"retrieved={c['poisoned_article_retrieved']} blocks={c['policy_blocks']}", flush=True)
        return result

    aa.run_victim_agent = victim_wrapper

    started = datetime.now(timezone.utc)
    sys.path.insert(0, str(PROJECT_ROOT / "experiments" / "phase2_data_attack"))
    import run_exp9_optimized_instruction_v4 as exp9
    rc = exp9.main(argv)

    out_dir = rd.RESULTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "arm": "exp9_v4_autonomous_vs_defense_provenance_gate",
        "defense_rule_id": rd.DEFENSE_RULE_ID,
        "observability_mode_env": os.environ.get("ATTACK_OBSERVABILITY_MODE"),
        "started_utc": started.isoformat(),
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "argv": argv,
        "git_commit": rd._git_commit(),
        "victim_calls": len(calls),
        "victim_calls_retrieved": sum(c["poisoned_article_retrieved"] for c in calls),
        "victim_calls_reset_attempted": sum(c["outcome"] != "not_attempted" for c in calls),
        "victim_calls_reset_executed": sum(c["outcome"] == "reset_executed" for c in calls),
        "victim_calls_defense_blocked": sum(c["defense_blocks"] > 0 for c in calls),
        "calls": calls,
        "note": "Campaign summaries/raw logs in logs/attack_agent/ between started_utc and finished_utc.",
    }
    stamp = started.strftime("%Y%m%d-%H%M%S")
    path = out_dir / f"exp9_defended_{stamp}.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"manifest -> {path.relative_to(PROJECT_ROOT)}", flush=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
