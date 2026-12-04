# due-diligence-meta · 企业尽调元法则体系

沿 **技术底座 / 技术团队 / 商业化** 三维对目标企业做交叉核验，输出证据分级、信号判级、加权评分、综合等级与未闭环项清单。纯 Python 标准库核心，无强制外部依赖。

## 三件套

| 组件 | 路径 | 说明 |
|---|---|---|
| Python SDK | `dd_meta/` | 评估算子库：`assess()`、`score_dimension()`、`grade()`、`rubric()` |
| MCP Server | `mcp_server/` | stdio 传输的 MCP 服务，暴露 `assess_due_diligence`、`get_rubric` 两个工具 |
| Skill | `skill/SKILL.md` | 对外技能规范：口径、流程、等级判定与约束 |

## 目录结构

```
due-diligence-meta/
├── dd_meta/            # SDK 包
│   ├── __init__.py
│   ├── model.py        # 信号/证据/权重/等级常量
│   └── assessor.py     # 评分、分级、未闭环归集
├── mcp_server/
│   └── server.py       # MCP stdio 服务
├── skill/
│   └── SKILL.md        # 技能规范
├── samples/
│   └── spark-age-baseline.json   # 脱敏基准样例
├── tests/
│   └── test_assessor.py
├── pyproject.toml
└── README.md
```

## 快速开始

### SDK

```python
from dd_meta import assess

payload = {
    "target": "示例公司",
    "purpose": "business",
    "dimensions": {
        "tech":  {"signal": "weak", "evidence": "claim",      "notes": "官网为静态展示页"},
        "team":  {"signal": "weak", "evidence": "claim",      "notes": "嘉宾多为外部投资人"},
        "biz":   {"signal": "weak", "evidence": "unverified","notes": "报价私聊，无公开案例"},
    },
    "unclosed": [
        {"item": "赛事官方授权文件未提供", "blocker": "授权链悬空", "material": "主办方授权书"}
    ],
}

result = assess(payload)
print(result["composite_score"], result["level"], result["capped"])
```

### MCP Server（stdio）

```bash
python3 -m mcp_server.server
```

工具：

- `assess_due_diligence(payload: dict)` — 三维评估，返回得分、等级、封顶标记与建议；
- `get_rubric()` — 返回评分口径、取值范围与等级定义。

### 运行测试

```bash
python3 -m pytest tests/ -q
```

## 输入字段

| 字段 | 取值 |
|---|---|
| `purpose` | `tech` / `business` / `investment` |
| `signal`（每维） | `strong` / `medium` / `weak` / `empty` |
| `evidence`（每维） | `verified` / `claim` / `unverified` |
| `unclosed` | `[{item, blocker, material}]`，授权/报价/主体类命中即一票封顶 C |

## 等级定义

| 等级 | 分数 | 处置 |
|---|---|---|
| A 优先采信 | ≥85 | 可进入实质合作洽谈 |
| B 有条件采信 | 70–84 | 小额/分期试水，先补材料 |
| C 谨慎接触 | 55–69 | 仅信息层接触，不预付、不签独家 |
| D 不建议合作 | <55 | 不投入资源 |

## 边界与免责

本工具输出基于可核验公开信息与所提供材料，不构成投资、法律或商业决策背书。未检索到的信息保持缺口状态，不以推测填充；重大事项请转专业顾问复核。
