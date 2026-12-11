#!/usr/bin/env python3
"""carry_over_reported 单元测试（离线，不碰网）。

场景：Evan 规则 2026-12-11——官网抓取失败且上一次是官网数据时维持上次值；
上一次已是推估、或本次官网抓取成功、或没有旧数据时不沿用。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_conditions import carry_over_reported  # noqa: E402

PREV = {
    "kiroro-resort": {"depth": 185, "depth_kind": "resort", "rep": {"summit": 185, "base": 65}},
    "tambara-ski-park": {"depth": 4, "depth_kind": "est", "rep": None},
    "sapporo-teine": {"depth": 120, "depth_kind": "resort", "rep": {"summit": 120, "base": 50}},
}
FAILED = {"kiroro-resort", "tambara-ski-park", "sky-valley-ski-area"}


def _by_id():
    return {
        "kiroro-resort": {"depth": 57, "depth_kind": "est"},
        "tambara-ski-park": {"depth": 4, "depth_kind": "est"},
        "sky-valley-ski-area": {"depth": 30, "depth_kind": "est"},
        "sapporo-teine": {"depth": 999, "depth_kind": "est"},
    }


def test_carryover_when_prev_is_resort():
    b = _by_id()
    n = carry_over_reported(b, PREV, "2026-12-11T03:28:49+09:00", FAILED)
    k = b["kiroro-resort"]
    assert n == 1, n
    assert k["depth"] == 185
    assert k["depth_kind"] == "resort"
    assert k["rep"] == {"summit": 185, "base": 65}
    assert k["rep_carried"] == "2026-12-11T03:28:49+09:00"


def test_no_carryover_when_prev_not_resort():
    b = _by_id()
    carry_over_reported(b, PREV, "t", FAILED)
    assert b["tambara-ski-park"]["depth_kind"] == "est"
    assert b["tambara-ski-park"]["depth"] == 4
    assert "rep_carried" not in b["tambara-ski-park"]


def test_untouched_when_fetch_ok():
    b = _by_id()
    carry_over_reported(b, PREV, "t", FAILED)
    # teine 本次官網抓取成功（不在 failed_ids），即使舊檔是 resort 也不動模型值
    assert b["sapporo-teine"] == {"depth": 999, "depth_kind": "est"}


def test_missing_prev_does_nothing():
    b = {"sky-valley-ski-area": {"depth": 30, "depth_kind": "est"}}
    assert carry_over_reported(b, {}, None, FAILED) == 0
    assert b["sky-valley-ski-area"]["depth_kind"] == "est"


def test_depth_recomputed_from_rep():
    prev = {"x": {"depth": None, "depth_kind": "resort", "rep": {"summit": None, "base": 80}}}
    b = {"x": {"depth": 1, "depth_kind": "est"}}
    assert carry_over_reported(b, prev, "t", {"x"}) == 1
    assert b["x"]["depth"] == 80
    assert b["x"]["depth_kind"] == "resort"


if __name__ == "__main__":
    fails = 0
    for name in sorted(globals()):
        fn = globals()[name]
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except AssertionError as exc:
                fails += 1
                print(f"FAIL {name}: {exc}")
    raise SystemExit(1 if fails else 0)
