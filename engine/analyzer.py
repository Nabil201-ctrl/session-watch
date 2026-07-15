"""Look at login events per user and flag weird session behaviour.

Patterns I care about:
- impossible travel (too far, too fast)
- credential stuffing style bursts
- concurrent sessions from far-apart places
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from geo import city_distance_km


@dataclass
class LoginEvent:
    user_id: str
    ts: datetime
    ip: str
    city: str
    device_id: str
    success: bool


@dataclass
class Finding:
    user_id: str
    kind: str
    severity: str
    detail: str


def _parse_ts(value: str) -> datetime:
    # accept "2026-07-14T10:00:00" style
    return datetime.fromisoformat(value.replace("Z", ""))


def load_events(rows: list[dict]) -> list[LoginEvent]:
    events = [
        LoginEvent(
            user_id=r["user_id"],
            ts=_parse_ts(r["ts"]),
            ip=r["ip"],
            city=r["city"],
            device_id=r.get("device_id", "unknown"),
            success=bool(r.get("success", True)),
        )
        for r in rows
    ]
    events.sort(key=lambda e: (e.user_id, e.ts))
    return events


def find_impossible_travel(events: list[LoginEvent], max_kmh: float = 800) -> list[Finding]:
    """If you 'flew' faster than a commercial jet between logins, something's off."""
    findings: list[Finding] = []
    by_user: dict[str, list[LoginEvent]] = {}
    for e in events:
        if e.success:
            by_user.setdefault(e.user_id, []).append(e)

    for user, evs in by_user.items():
        for prev, cur in zip(evs, evs[1:]):
            dist = city_distance_km(prev.city, cur.city)
            if dist is None or dist < 100:
                continue
            hours = (cur.ts - prev.ts).total_seconds() / 3600
            if hours <= 0:
                continue
            speed = dist / hours
            if speed > max_kmh:
                findings.append(
                    Finding(
                        user_id=user,
                        kind="impossible_travel",
                        severity="high",
                        detail=(
                            f"{prev.city} → {cur.city} in {hours:.1f}h "
                            f"(~{dist:.0f} km, ~{speed:.0f} km/h). "
                            f"humans don't teleport; sessions might."
                        ),
                    )
                )
    return findings


def find_fail_bursts(events: list[LoginEvent], window_fails: int = 5) -> list[Finding]:
    findings: list[Finding] = []
    by_user: dict[str, list[LoginEvent]] = {}
    for e in events:
        by_user.setdefault(e.user_id, []).append(e)

    for user, evs in by_user.items():
        fails = [e for e in evs if not e.success]
        if len(fails) >= window_fails:
            ips = sorted({e.ip for e in fails})
            findings.append(
                Finding(
                    user_id=user,
                    kind="fail_burst",
                    severity="medium" if len(fails) < 10 else "high",
                    detail=(
                        f"{len(fails)} failed logins from {len(ips)} ip(s) — "
                        f"stuffing or a user who forgot their password (still worth a look)"
                    ),
                )
            )
    return findings


def find_device_churn(events: list[LoginEvent], min_devices: int = 4) -> list[Finding]:
    findings: list[Finding] = []
    by_user: dict[str, set[str]] = {}
    for e in events:
        if e.success:
            by_user.setdefault(e.user_id, set()).add(e.device_id)

    for user, devices in by_user.items():
        if len(devices) >= min_devices:
            findings.append(
                Finding(
                    user_id=user,
                    kind="device_churn",
                    severity="medium",
                    detail=f"{len(devices)} distinct devices in the window — noisy or shared account",
                )
            )
    return findings


def analyze(events: list[LoginEvent]) -> list[Finding]:
    out = []
    out.extend(find_impossible_travel(events))
    out.extend(find_fail_bursts(events))
    out.extend(find_device_churn(events))
    sev = {"high": 0, "medium": 1, "low": 2}
    out.sort(key=lambda f: (sev.get(f.severity, 9), f.user_id))
    return out
