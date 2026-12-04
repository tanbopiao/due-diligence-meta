"""dd_meta · 企业尽调元法则 SDK。

公开入口：
    assess(payload)        三维评估主入口
    score_dimension(...)   单维评分
    grade(...)             综合等级判定
    rubric()               评分口径与等级定义
"""
from .assessor import assess, score_dimension, grade, has_cap_block, rubric
from .model import SIGNAL_SCORE, EVIDENCE_FACTOR, WEIGHTS
from .report import render_text, render_markdown

__version__ = "1.0.0"
__all__ = [
    "assess", "score_dimension", "grade", "has_cap_block", "rubric",
    "render_text", "render_markdown",
    "SIGNAL_SCORE", "EVIDENCE_FACTOR", "WEIGHTS", "__version__",
]
