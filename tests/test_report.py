"""报告格式化模块自测。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dd_meta import assess
from dd_meta.report import render_text, render_markdown


def _result():
    return assess({
        "target": "样本甲", "purpose": "business",
        "dimensions": {
            "tech": {"signal": "medium", "evidence": "verified", "notes": "有官网"},
            "team": {"signal": "weak", "evidence": "claim"},
            "biz": {"signal": "weak", "evidence": "unverified"},
        },
        "unclosed": [{"item": "报价条款未提供"}],
    })


def test_text_report_contains_key_fields():
    r = _result()
    text = render_text(r)
    assert "样本甲" in text
    assert "综合分" in text
    assert "技术底座" in text
    assert "处置建议" in text


def test_markdown_report_has_table():
    r = _result()
    md = render_markdown(r)
    assert "## 三维得分" in md
    assert "| 维度 | 得分 |" in md
    assert "报价条款未提供" in md


def test_render_failed_result():
    failed = {"ok": False, "error": "unknown purpose: x"}
    assert "评估未通过" in render_text(failed)
    assert "评估未通过" in render_markdown(failed)
