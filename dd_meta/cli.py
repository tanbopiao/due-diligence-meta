"""命令行入口：读取尽调输入 JSON，输出评估结果或报告。

用法::

    python -m dd_meta.cli -i payload.json                 # 文本摘要
    python -m dd_meta.cli -i payload.json -f markdown -o report.md
    python -m dd_meta.cli -i payload.json -f json         # 结构化 JSON
"""
import argparse
import json
import sys
from typing import Any, Dict

from .assessor import assess
from .report import render_text, render_markdown


def _load_payload(path: str) -> Dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="尽调元法则命令行评估")
    ap.add_argument("-i", "--input", required=True, help="尽调输入 JSON 文件路径")
    ap.add_argument("-f", "--format", choices=["text", "markdown", "json"], default="text",
                    help="输出格式，默认 text")
    ap.add_argument("-o", "--output", help="输出文件路径，默认打印到标准输出")
    args = ap.parse_args(argv)

    try:
        payload = _load_payload(args.input)
    except FileNotFoundError:
        print(f"输入文件不存在：{args.input}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"输入 JSON 解析失败：{exc}", file=sys.stderr)
        return 2

    result = assess(payload)

    if args.format == "json":
        body = json.dumps(result, ensure_ascii=False, indent=2)
    elif args.format == "markdown":
        body = render_markdown(result)
    else:
        body = render_text(result)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(body + "\n")
    else:
        print(body)

    return 0 if result.get("ok", False) else 1


if __name__ == "__main__":
    raise SystemExit(main())
