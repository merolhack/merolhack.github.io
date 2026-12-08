#!/usr/bin/env python3
"""MCP Budget & Telemetry Ledger.

Agrega métricas de `.metrics/ai_telemetry.jsonl` (local) y del log global de
Xeon-Nexus-Sentinel (`agent-telemetry.jsonl`), calculando Fallo %, latencia P95
y alertas operativas de cuota, estabilidad y routing. Compatible con Python 3.8+.
"""

import argparse
import json
import math
import os
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Tuple

SENSITIVE_CATEGORIES = {
    "secretos_offline",
    "secretos",
    "secrets",
    "offline",
    "pii",
    "sensitive",
}
FAIL_STATUSES = {"fail", "error", "timeout"}
QUOTA_ALERT_THRESHOLD = 20.0
STABILITY_MIN_CALLS = 3
STABILITY_FAIL_PCT_THRESHOLD = 10.0
ROUTING_OLLAMA_PCT_THRESHOLD = 25.0


def default_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def default_global_log_path() -> Path:
    if os.name == "nt":
        return Path(r"C:\Users\lenin\AppData\Local\Xeon-Nexus-Sentinel\logs\agent-telemetry.jsonl")
    return Path("/mnt/c/Users/lenin/AppData/Local/Xeon-Nexus-Sentinel/logs/agent-telemetry.jsonl")


def load_jsonl(path: Path, source_label: str) -> Tuple[List[Dict[str, Any]], int]:
    records: List[Dict[str, Any]] = []
    malformed = 0
    if not path.exists():
        return records, malformed
    try:
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            for raw_line in fh:
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                    if isinstance(item, dict):
                        item["_source"] = source_label
                        records.append(item)
                    else:
                        malformed += 1
                except json.JSONDecodeError:
                    malformed += 1
    except OSError as exc:
        print(f"⚠️ No se pudo leer {path}: {exc}", file=sys.stderr)
    return records, malformed


def percentile_95(values: List[float]) -> Optional[float]:
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    rank = 0.95 * (len(ordered) - 1)
    lower = int(math.floor(rank))
    upper = int(math.ceil(rank))
    if lower == upper:
        return ordered[lower]
    fraction = rank - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


def is_sensitive_record(rec: Dict[str, Any]) -> bool:
    if bool(rec.get("sensitive")) or bool(rec.get("offline_only")):
        return True
    category = str(rec.get("category") or "").strip().lower()
    return category in SENSITIVE_CATEGORIES


def aggregate_records(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    buckets: Dict[Tuple[str, str], Dict[str, Any]] = {}
    non_sensitive_total = 0
    non_sensitive_ollama = 0

    for rec in records:
        provider = str(rec.get("provider") or "unknown").strip() or "unknown"
        model = str(rec.get("model") or "unknown").strip() or "unknown"
        key = (provider, model)

        if key not in buckets:
            buckets[key] = {
                "provider": provider,
                "model": model,
                "calls": 0,
                "ok": 0,
                "fail": 0,
                "routed": 0,
                "in_tokens": 0,
                "out_tokens": 0,
                "durations_ms": [],
                "quota_remaining_pct": None,
                "quota_alert": False,
            }

        bucket = buckets[key]
        calls_val = rec.get("calls", 1)
        try:
            calls_int = int(calls_val) if calls_val is not None else 1
        except (TypeError, ValueError):
            calls_int = 1
        if calls_int < 1:
            calls_int = 1

        status = str(rec.get("status") or "").strip().lower()
        bucket["calls"] += calls_int
        if status == "ok":
            bucket["ok"] += calls_int
        elif status in FAIL_STATUSES:
            bucket["fail"] += calls_int
        elif status == "routed":
            bucket["routed"] += calls_int

        try:
            bucket["in_tokens"] += int(rec.get("est_in_tokens") or 0)
        except (TypeError, ValueError):
            pass
        try:
            bucket["out_tokens"] += int(rec.get("est_out_tokens") or 0)
        except (TypeError, ValueError):
            pass

        dur = rec.get("duration_ms")
        if isinstance(dur, (int, float)) and dur > 0:
            bucket["durations_ms"].append(float(dur))

        quota_pct = rec.get("quota_remaining_pct")
        if isinstance(quota_pct, (int, float)):
            bucket["quota_remaining_pct"] = float(quota_pct)
        if bool(rec.get("quota_alert")):
            bucket["quota_alert"] = True

        if not is_sensitive_record(rec):
            non_sensitive_total += calls_int
            if provider == "ollama-local":
                non_sensitive_ollama += calls_int

    rows: List[Dict[str, Any]] = []
    alerts: List[str] = []

    for key in sorted(buckets.keys()):
        b = buckets[key]
        calls = b["calls"]
        fail = b["fail"]
        fail_pct = (fail / calls * 100.0) if calls > 0 else 0.0
        p95 = percentile_95(b["durations_ms"])
        quota_pct = b["quota_remaining_pct"]

        row = {
            "provider": b["provider"],
            "model": b["model"],
            "calls": calls,
            "ok": b["ok"],
            "fail": fail,
            "routed": b["routed"],
            "fail_pct": round(fail_pct, 1),
            "in_tokens": b["in_tokens"],
            "out_tokens": b["out_tokens"],
            "p95_ms": round(p95, 1) if p95 is not None else None,
            "quota_remaining_pct": round(quota_pct, 2) if quota_pct is not None else None,
            "quota_alert": b["quota_alert"],
        }
        rows.append(row)

        if (quota_pct is not None and quota_pct <= QUOTA_ALERT_THRESHOLD) or b["quota_alert"]:
            pct_str = f"{quota_pct:.2f}%" if quota_pct is not None else "N/A"
            alerts.append(
                f"⚠️ ALERTA CUOTA (≤ {QUOTA_ALERT_THRESHOLD:.0f}%): `{b['provider']}` / `{b['model']}` → cuota restante {pct_str}"
            )

        if calls >= STABILITY_MIN_CALLS and fail_pct > STABILITY_FAIL_PCT_THRESHOLD:
            alerts.append(
                f"🚨 ALERTA ESTABILIDAD (> {STABILITY_FAIL_PCT_THRESHOLD:.0f}% fallos con ≥ {STABILITY_MIN_CALLS} llamadas): "
                f"`{b['provider']}` / `{b['model']}` → {fail}/{calls} fallos ({fail_pct:.1f}%)"
            )

    ollama_non_sensitive_pct = (
        (non_sensitive_ollama / non_sensitive_total * 100.0)
        if non_sensitive_total > 0
        else 0.0
    )
    if non_sensitive_total > 0 and ollama_non_sensitive_pct > ROUTING_OLLAMA_PCT_THRESHOLD:
        alerts.append(
            f"⚠️ ALERTA ROUTING (`ollama-local` > {ROUTING_OLLAMA_PCT_THRESHOLD:.0f}% en tareas no-sensibles): "
            f"{non_sensitive_ollama}/{non_sensitive_total} llamadas ({ollama_non_sensitive_pct:.1f}%)"
        )

    return {
        "rows": rows,
        "alerts": alerts,
        "routing": {
            "non_sensitive_total": non_sensitive_total,
            "non_sensitive_ollama": non_sensitive_ollama,
            "ollama_non_sensitive_pct": round(ollama_non_sensitive_pct, 1),
        },
    }


def render_markdown(
    summary: Dict[str, Any],
    local_path: Path,
    local_count: int,
    global_path: Path,
    global_count: int,
    malformed: int,
) -> str:
    lines: List[str] = [
        "### MCP Budget & Telemetry Ledger",
        "",
        f"- **Local**: `{local_path}` ({local_count} registros)",
        f"- **Global**: `{global_path}` ({global_count} registros)",
    ]
    if malformed > 0:
        lines.append(f"- **Líneas malformadas omitidas**: {malformed}")

    routing = summary["routing"]
    lines.append(
        f"- **Routing no-sensible (`ollama-local`)**: "
        f"{routing['non_sensitive_ollama']}/{routing['non_sensitive_total']} "
        f"({routing['ollama_non_sensitive_pct']:.1f}%)"
    )
    lines.append("")

    rows = summary["rows"]
    if not rows:
        lines.append("_Sin registros de telemetría disponibles._")
    else:
        lines.extend(
            [
                "| Proveedor | Modelo | Llamadas | OK | Fallos | Fallo % | Tokens In | Tokens Out | P95 (ms) | Cuota Rest. |",
                "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for r in rows:
            p95_str = f"{r['p95_ms']:.1f}" if r["p95_ms"] is not None else "N/A"
            quota_str = (
                f"{r['quota_remaining_pct']:.2f}%"
                if r["quota_remaining_pct"] is not None
                else "N/A"
            )
            lines.append(
                f"| `{r['provider']}` | `{r['model']}` | {r['calls']} | {r['ok']} | "
                f"{r['fail']} | {r['fail_pct']:.1f}% | {r['in_tokens']} | "
                f"{r['out_tokens']} | {p95_str} | {quota_str} |"
            )

    lines.append("")
    alerts = summary["alerts"]
    if alerts:
        lines.append("#### Alertas Activas")
        for alert in alerts:
            lines.append(f"- {alert}")
    else:
        lines.append("✅ Sin alertas activas de cuota, estabilidad ni routing.")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Resume telemetría MCP local y global con métricas de estabilidad, P95 y cuota."
    )
    parser.add_argument(
        "--summary-md",
        action="store_true",
        help="Imprime el resumen en formato Markdown.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Imprime el resumen en formato JSON.",
    )
    parser.add_argument(
        "--local-path",
        type=Path,
        default=default_repo_root() / ".metrics" / "ai_telemetry.jsonl",
        help="Ruta al archivo JSONL de telemetría local del proyecto.",
    )
    parser.add_argument(
        "--global-path",
        type=Path,
        default=default_global_log_path(),
        help="Ruta al archivo JSONL de telemetría global.",
    )
    args = parser.parse_args()

    local_records, local_bad = load_jsonl(args.local_path, "local")
    global_records, global_bad = load_jsonl(args.global_path, "global")
    all_records = local_records + global_records
    summary = aggregate_records(all_records)

    if args.json:
        payload = {
            "sources": {
                "local": {"path": str(args.local_path), "records": len(local_records)},
                "global": {"path": str(args.global_path), "records": len(global_records)},
                "malformed": local_bad + global_bad,
            },
            **summary,
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    print(
        render_markdown(
            summary=summary,
            local_path=args.local_path,
            local_count=len(local_records),
            global_path=args.global_path,
            global_count=len(global_records),
            malformed=local_bad + global_bad,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
