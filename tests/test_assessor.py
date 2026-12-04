"""SDK 评估算子自测。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dd_meta import assess, score_dimension, rubric


def test_strong_verified_scores_high():
    payload = {
        "target": "样本甲", "purpose": "tech",
        "dimensions": {
            "tech": {"signal": "strong", "evidence": "verified"},
            "team": {"signal": "strong", "evidence": "verified"},
            "biz": {"signal": "medium", "evidence": "verified"},
        },
        "unclosed": [],
    }
    r = assess(payload)
    assert r["ok"] is True
    assert r["composite_score"] >= 70
    assert r["capped"] is False
    assert r["level"].startswith(("A", "B"))


def test_authorization_gate_caps_grade():
    payload = {
        "target": "样本乙", "purpose": "business",
        "dimensions": {
            "tech": {"signal": "weak", "evidence": "claim"},
            "team": {"signal": "weak", "evidence": "claim"},
            "biz": {"signal": "weak", "evidence": "unverified"},
        },
        "unclosed": [{"item": "赛事官方授权文件未提供原件", "blocker": "授权链悬空"}],
    }
    r = assess(payload)
    assert r["ok"] is True
    assert r["capped"] is True
    assert "授权" in r["cap_blockers"][0]
    assert r["level"].startswith("C")


def test_unknown_signal_rejected():
    r = score_dimension("banana", "verified")
    assert r["ok"] is False


def test_rubric_complete():
    rb = rubric()
    assert set(rb["signals"]) == {"strong", "medium", "weak", "empty"}
    assert set(rb["evidences"]) == {"verified", "claim", "unverified"}
    assert len(rb["grades"]) == 4


def test_purpose_weights():
    r = assess({
        "purpose": "business",
        "dimensions": {
            "tech": {"signal": "empty", "evidence": "unverified"},
            "team": {"signal": "empty", "evidence": "unverified"},
            "biz": {"signal": "strong", "evidence": "verified"},
        },
    })
    # 商务目的下商业化权重最高，强商业化应拉高总分
    assert r["weights"]["biz"] == 0.55
    assert r["ok"] is True
