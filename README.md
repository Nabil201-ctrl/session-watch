# session-watch

**Auth security + account takeover detection**

Login anomaly engine: impossible travel, fail bursts, device churn. Python does the analysis; TypeScript serves the API.

| | |
|---|---|
| **Repo name** | `session-watch` |
| **One-liner** | Detect impossible travel and login abuse from session events |
| **Languages** | Python + TypeScript |
| **Keywords** | `account-takeover`, `authentication`, `session-security`, `impossible-travel`, `fintech-security`, `fraud` |
| **Level** | Intermediate → strong portfolio piece |

---

## Why this exists

Banks and SaaS both care about “was this really the user?”  
This project sits between pure cybersecurity and fintech fraud.

You demonstrate:

- geo math (haversine) applied to security
- multi-signal correlation per user
- dual-language service design

---

## Logic

### Impossible travel
Two successful logins far apart in short time → compute km and km/h.  
If speed &gt; ~800 km/h (commercial jet ceiling for demos), flag it.

Lagos → London in 45 minutes is not a flight. It’s a stolen session or VPN hop worth reviewing.

### Fail burst
Many failed logins on one account → credential stuffing or lockout risk.

### Device churn
Too many distinct `device_id`s in the window → shared account or attacker rotating devices.

---

## Flowchart

```text
 login stream (JSON)
         │
         v
 ┌──────────────────┐
 │ TypeScript API   │  POST /analyze
 └────────┬─────────┘
          │
          v
 ┌──────────────────┐
 │ analyzer.py      │
 │  ├ travel check  │
 │  ├ fail bursts   │
 │  └ device churn  │
 └────────┬─────────┘
          v
   findings[] sorted by severity
```

---

## Build & run

```bash
cd Documents/Github/session-watch

# Python direct
python3 engine/cli.py -i sample_data/logins.json

# TypeScript CLI
cd api && npm install
npx ts-node analyze.ts ../sample_data/logins.json

# API
npx ts-node server.ts
curl -s -X POST http://127.0.0.1:3855/analyze \
  -H 'content-type: application/json' \
  -d @../sample_data/logins.json
```

### Test

```bash
python3 -c "
import sys; sys.path.insert(0,'engine')
from tests.test_analyzer import test_lagos_to_london_is_flagged
test_lagos_to_london_is_flagged(); print('ok')
"
```

---

## Sample findings (expected)

- `u_nabil` — impossible_travel (Lagos → London ~45m)
- `u_sara` — fail_burst
- `u_ken` — device_churn (4 devices)

---

## Resume bullets

- Implemented impossible-travel detection using haversine distance
- Correlated fail bursts and device churn for ATO signals
- Python analysis engine behind a TypeScript HTTP edge

## Interview line

> “I didn’t just alert on failed logins. I reconstructed a user’s path in space and time and asked if the path was physically plausible.”

## Extend it

- Real MaxMind GeoIP instead of city labels
- Risk score 0–100 combining findings
- Push high severity to `fraud-pulse` as a feature
- MFA step-up webhook
