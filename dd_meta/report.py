"""评估结果报告格式化。

把 assess() 的结构化结果渲染为人类可读文本 / Markdown，
供 CLI、MCP 摘要与对外交付复用。纯标准库。
"""
from typing import Any, Dict


def _dim_line(key: str, d: Dict[str, Any]) -> str:
    name = d.get("name", key)
    return f"- {name}: {d.get('score')} 分（信号 {d.get('signal')} / 证据 {d.get('evidence')}）"


def render_text(result: Dict[str, Any]) -> str:
    """渲染为纯文本摘要。"""
    if not result.get("ok", False):
        return f"评估未通过：{result.get('error', '未知错误')}"

    lines = [
        f"尽调评估报告 · {result.get('target') or '未命名目标'}",
        f"目的：{result.get('purpose')}　综合分：{result.get('composite_score')}　等级：{result.get('level')}",
        f"一票封顶：{'是' if result.get('capped') else '否'}",
        "",
        "三维得分：",
    ]
    for key in ("tech", "team", "biz"):
        dim = result.get("dimensions", {}).get(key, {})
        if dim:
            lines.append(_dim_line(key, dim))

    unclosed = result.get("unclosed") or []
    if unclosed:
        lines += ["", "未闭环项："]
        for item in unclosed:
            text = item.get("item", "") if isinstance(item, dict) else str(item)
            lines.append(f"- {text}")

    lines += ["", "处置建议：" + result.get("advice", "")]
    return "\n".join(lines)


def render_markdown(result: Dict[str, Any]) -> str:
    """渲染为 Markdown 报告。"""
    if not result.get("ok", False):
        return f"**评估未通过**：{result.get('error', '未知错误')}"

    md = [
        f"# 尽调评估报告 · {result.get('target') or '未命名目标'}",
        "",
        f"- 目的：`{result.get('purpose')}`",
        f"- 综合分：**{result.get('composite_score')}**",
        f"- 等级：**{result.get('level')}**",
        f"- 一票封顶：{'是' if result.get('capped') else '否'}",
        "",
        "## 三维得分",
        "",
        "| 维度 | 得分 | 信号 | 证据 |",
        "|---|---|---|---|",
    ]
    for key in ("tech", "team", "biz"):
        dim = result.get("dimensions", {}).get(key, {})
        if dim:
            md.append(f"| {dim.get('name', key)} | {dim.get('score')} | {dim.get('signal')} | {dim.get('evidence')} |")

    unclosed = result.get("unclosed") or []
    if unclosed:
        md += ["", "## 未闭环项", ""]
        for item in unclosed:
            text = item.get("item", "") if isinstance(item, dict) else str(item)
            md.append(f"- {text}")

    md += ["", "## 处置建议", "", result.get("advice", "")]
    return "\n".join(md)
