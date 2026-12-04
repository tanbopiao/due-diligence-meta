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


def test_evidence_discount_order():
    """同一信号下，证据越硬分值越高：verified > claim > unverified。"""
    v = score_dimension("strong", "verified")["score"]
    c = score_dimension("strong", "claim")["score"]
    u = score_dimension("strong", "unverified")["score"]
    assert v > c > u


def test_all_purpose_weights():
    """三种目的的三维权重向量齐全且归一。"""
    for purpose, expect in {
        "tech": {"tech": 0.45, "team": 0.25, "biz": 0.30},
        "business": {"tech": 0.25, "team": 0.20, "biz": 0.55},
        "investment": {"tech": 0.35, "team": 0.30, "biz": 0.35},
    }.items():
        r = assess({"purpose": purpose, "dimensions": {}})
        assert r["ok"] is True
        assert r["weights"] == expect
        assert abs(sum(expect.values()) - 1.0) < 1e-9


def test_empty_payload_does_not_crash():
    """空输入走默认 empty/unverified，不崩。"""
    r = assess({})
    assert r["ok"] is True
    assert r["composite_score"] < 55
    assert r["level"].startswith("D")


def test_cap_keywords_each_hit():
    """报价/合同/主体三类关键词各自触发封顶。"""
    for kw in ["报价", "合同", "主体"]:
        r = assess({"dimensions": {}, "unclosed": [{"item": f"{kw}材料缺失"}]})
        assert r["capped"] is True
        assert r["level"].startswith("C")


def test_notes_passthrough():
    """维度备注透传到结果。"""
    r = assess({
        "dimensions": {"tech": {"signal": "weak", "evidence": "claim", "notes": "静态展示页"}},
    })
    assert r["ok"] is True
    assert r["dimensions"]["tech"]["notes"] == "静态展示页"


def test_tolerates_malformed_inputs():
    """非标结构容错：非 dict payload、非标 dimensions、非标 unclosed 不崩。"""
    assert assess("not-a-dict")["ok"] is False
    r1 = assess({"dimensions": "oops", "unclosed": 123})
    assert r1["ok"] is True
    r2 = assess({"dimensions": {"tech": "bad"}})
    assert r2["ok"] is True


def test_unknown_purpose_rejected():
    assert assess({"purpose": "nope"})["ok"] is False


def test_unknown_evidence_rejected():
    assert score_dimension("weak", "guess")["ok"] is False
