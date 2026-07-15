import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))

from analyzer import LoginEvent, find_impossible_travel


def test_lagos_to_london_is_flagged():
    events = [
        LoginEvent("u1", datetime(2026, 7, 14, 8, 0), "1.1.1.1", "lagos", "d1", True),
        LoginEvent("u1", datetime(2026, 7, 14, 8, 45), "2.2.2.2", "london", "d2", True),
    ]
    hits = find_impossible_travel(events)
    assert len(hits) == 1
    assert hits[0].kind == "impossible_travel"
