#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""尽调元法则 MCP 服务端（stdio 传输，JSON-RPC 2.0）。

启动：
    python3 -m mcp_server.server
  或
    python3 mcp_server/server.py

工具：
    assess_due_diligence  按三维信号/证据/未闭环项做尽调评分分级
    get_rubric            返回评分口径、信号/证据/目的取值与等级定义
"""
import os
import sys

# 允许从仓库根导入 dd_meta
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.server.fastmcp import FastMCP

from dd_meta import assess, rubric

mcp = FastMCP("dd-meta")


@mcp.tool()
def assess_due_diligence(payload: dict) -> dict:
    """对目标企业做三维尽调评估。

    Args:
        payload: 尽调输入，结构::
            {
              "target": "目标名称",
              "purpose": "tech | business | investment",
              "dimensions": {
                "tech": {"signal": "strong|medium|weak|empty",
                         "evidence": "verified|claim|unverified", "notes": "..."},
                "team": {...},
                "biz": {...}
              },
              "unclosed": [{"item": "...", "blocker": "...", "material": "..."}]
            }

    Returns:
        三维得分、综合分、等级、一票降档标记、未闭环归集与建议。
    """
    try:
        return assess(payload)
    except Exception as exc:  # 兜底：异常结构化返回，不抛穿 stdio 通道
        return {"ok": False, "error": f"assess failed: {exc}"}


@mcp.tool()
def get_rubric() -> dict:
    """返回尽调评分口径：信号等级、证据等级、目的权重、一票降档关键词与等级定义。"""
    return rubric()


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
