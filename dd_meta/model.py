"""尽调元法则常量与口径定义。

信号等级（signal）：
    strong / medium / weak / empty
证据等级（evidence）：
    verified  两个及以上独立来源可核
    claim     对方或单方宣传主张
    unverified 公开渠道未检索到，待验证
"""

# 信号等级基准分（0-100）
SIGNAL_SCORE = {
    "strong": 85,
    "medium": 65,
    "weak": 40,
    "empty": 20,
}

# 证据等级折扣
EVIDENCE_FACTOR = {
    "verified": 1.0,
    "claim": 0.75,
    "unverified": 0.5,
}

# 按尽调目的的三维权重：技术底座 / 技术团队 / 商业化
WEIGHTS = {
    "tech": {"tech": 0.45, "team": 0.25, "biz": 0.30},
    "business": {"tech": 0.25, "team": 0.20, "biz": 0.55},
    "investment": {"tech": 0.35, "team": 0.30, "biz": 0.35},
}

# 触发一票降档的未闭环关键词（授权链 / 报价合同 / 主体存疑）
CAP_KEYWORDS = ["授权", "报价", "合同", "主体", "注册", "身份存疑"]

DIM_NAMES = {
    "tech": "技术底座",
    "team": "技术团队",
    "biz": "商业化",
}

VALID_SIGNALS = tuple(SIGNAL_SCORE.keys())
VALID_EVIDENCE = tuple(EVIDENCE_FACTOR.keys())
VALID_PURPOSES = tuple(WEIGHTS.keys())
