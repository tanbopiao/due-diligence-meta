"""尽调评估核心算子（纯标准库，无外部依赖）。

输入三维信号等级、证据等级、未闭环项与尽调目的，
输出三维得分、综合分、综合等级、一票降档标记、未闭环归集与处置建议。
"""
from typing import Any, Dict, List

from .model import (
    SIGNAL_SCORE, EVIDENCE_FACTOR, WEIGHTS, CAP_KEYWORDS, DIM_NAMES,
    VALID_SIGNALS, VALID_EVIDENCE, VALID_PURPOSES,
)


def score_dimension(signal: str, evidence: str) -> Dict[str, Any]:
    """单维评分：基准分 × 证据折扣。"""
    if signal not in SIGNAL_SCORE:
        return {"ok": False, "error": f"unknown signal: {signal}"}
    if evidence not in EVIDENCE_FACTOR:
        return {"ok": False, "error": f"unknown evidence: {evidence}"}
    base = SIGNAL_SCORE[signal]
    factor = EVIDENCE_FACTOR[evidence]
    return {"ok": True, "signal": signal, "evidence": evidence,
            "base": base, "factor": factor, "score": round(base * factor, 1)}


def grade(score: float, capped: bool) -> str:
    """综合等级；关键项未闭环时一票封顶 C。"""
    if capped:
        return "C 谨慎接触（关键项未闭环，一票降档封顶）"
    if score >= 85:
        return "A 优先采信"
    if score >= 70:
        return "B 有条件采信"
    if score >= 55:
        return "C 谨慎接触"
    return "D 不建议合作"


def has_cap_block(unclosed: List[Dict[str, Any]]) -> tuple[bool, List[str]]:
    """识别授权/报价/主体类未闭环项，命中即一票降档。"""
    blocked: List[str] = []
    for item in unclosed:
        text = item.get("item", "") if isinstance(item, dict) else str(item)
        if any(k in text for k in CAP_KEYWORDS):
            blocked.append(text)
    return (len(blocked) > 0), blocked


def _advice(composite: float, capped: bool) -> str:
    if capped:
        return "仅保持信息层接触；先索齐授权/报价/主体佐证，不预付、不签独家。"
    if composite >= 85:
        return "三维证据扎实，可进入实质合作洽谈。"
    if composite >= 70:
        return "主体真实但有缺口，小额/分期试水，先补材料再深谈。"
    if composite >= 55:
        return "证据不足，谨慎接触，不投入实质资源。"
    return "主体存疑或红灯未闭环，不建议合作。"


def assess(payload: Dict[str, Any]) -> Dict[str, Any]:
    """主评估入口。

    payload 结构::

        {
          "target": "目标名称",
          "purpose": "tech | business | investment",
          "dimensions": {
            "tech": {"signal": ..., "evidence": ..., "notes": ...},
            "team": {...},
            "biz": {...}
          },
          "unclosed": [{"item": ..., "blocker": ..., "material": ...}]
        }
    """
    if not isinstance(payload, dict):
        return {"ok": False, "error": "payload must be an object/dict"}
    purpose = payload.get("purpose", "business")
    if purpose not in WEIGHTS:
        return {"ok": False, "error": f"unknown purpose: {purpose}"}
    weights = WEIGHTS[purpose]
    dims = payload.get("dimensions", {})
    if not isinstance(dims, dict):
        dims = {}

    dim_scores: Dict[str, Any] = {}
    for key in ("tech", "team", "biz"):
        d = dims.get(key, {})
        if not isinstance(d, dict):
            d = {}
        r = score_dimension(d.get("signal", "empty"), d.get("evidence", "unverified"))
        if not r["ok"]:
            return {"ok": False, "error": r["error"]}
        dim_scores[key] = {**r, "name": DIM_NAMES[key], "notes": d.get("notes", "")}

    composite = round(sum(dim_scores[k]["score"] * weights[k] for k in weights), 1)
    unclosed = payload.get("unclosed", [])
    if not isinstance(unclosed, list):
        unclosed = [str(unclosed)]
    capped, cap_items = has_cap_block(unclosed)
    level = grade(composite, capped)

    return {
        "ok": True,
        "target": payload.get("target", ""),
        "purpose": purpose,
        "weights": weights,
        "dimensions": dim_scores,
        "composite_score": composite,
        "capped": capped,
        "cap_blockers": cap_items,
        "level": level,
        "unclosed": unclosed,
        "advice": _advice(composite, capped),
    }


def rubric() -> Dict[str, Any]:
    """返回评分口径与等级定义，供工具说明与自检使用。"""
    return {
        "signals": list(VALID_SIGNALS),
        "evidences": list(VALID_EVIDENCE),
        "purposes": list(VALID_PURPOSES),
        "signal_score": SIGNAL_SCORE,
        "evidence_factor": EVIDENCE_FACTOR,
        "weights": WEIGHTS,
        "cap_keywords": CAP_KEYWORDS,
        "grades": [
            {"grade": "A 优先采信", "range": ">=85", "posture": "可进入实质合作洽谈"},
            {"grade": "B 有条件采信", "range": "70-84", "posture": "小额/分期试水，先补材料"},
            {"grade": "C 谨慎接触", "range": "55-69", "posture": "仅信息层接触，不预付不签独家"},
            {"grade": "D 不建议合作", "range": "<55", "posture": "不投入资源"},
        ],
    }
