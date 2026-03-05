#!/usr/bin/env python3
"""
按主题生成超长 Prompt 初稿。
"""

from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

DEFAULT_DOMAINS = [
    "背景事实",
    "关键关系",
    "资源与约束",
    "风险与机会",
    "方法论与原则",
    "案例与证据",
]


def parse_domains(raw: str | None) -> list[str]:
    if not raw:
        return DEFAULT_DOMAINS
    domains = [item.strip() for item in raw.split(",") if item.strip()]
    return domains or DEFAULT_DOMAINS


def build_domain_index(domains: list[str]) -> str:
    lines = ["- 领域索引："]
    for idx, name in enumerate(domains, start=1):
        lines.append(f"- {idx}. {name}")
    return "\n".join(lines)


def build_domain_sections(domains: list[str]) -> str:
    blocks = []
    for idx, name in enumerate(domains, start=1):
        blocks.append(
            "\n".join(
                [
                    f"#### 5.{idx} {name}",
                    "",
                    "- 核心事实：[待补充]",
                    "- 当前判断：[待补充]",
                    "- 不改的代价：[待补充]",
                ]
            )
        )
    return "\n\n".join(blocks)


def render(template: str, mapping: dict[str, str]) -> str:
    output = template
    for key, value in mapping.items():
        output = output.replace(f"{{{{{key}}}}}", value)
    return output


def resolve_default_output(theme: str) -> Path:
    filename = f"{theme}-超长Prompt.md"
    return Path.cwd() / filename


def main() -> int:
    parser = argparse.ArgumentParser(description="生成中文超长 Prompt 模板文件")
    parser.add_argument("--theme", required=True, help="主题名")
    parser.add_argument("--owner", default="用户", help="使用者称呼")
    parser.add_argument(
        "--goal",
        default="围绕该主题做更清晰的思考、决策与复盘",
        help="顶层目标",
    )
    parser.add_argument(
        "--domains",
        default="",
        help="逗号分隔的领域列表，如：家庭,工作,财务",
    )
    parser.add_argument(
        "--output",
        default="",
        help="输出文件路径，默认在当前目录生成「主题-超长Prompt.md」",
    )
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parents[1]
    template_path = skill_root / "assets" / "超长Prompt模板.md"
    template = template_path.read_text(encoding="utf-8")

    theme = args.theme.strip()
    system_name = f"{theme}推理决策系统"
    domains = parse_domains(args.domains)

    mapping = {
        "SYSTEM_NAME": system_name,
        "THEME": theme,
        "OWNER_NAME": args.owner.strip() or "用户",
        "DATE": dt.date.today().isoformat(),
        "TOP_GOAL": args.goal.strip() or "围绕该主题做更清晰的思考、决策与复盘",
        "DOMAIN_INDEX": build_domain_index(domains),
        "DOMAIN_SECTIONS": build_domain_sections(domains),
    }

    rendered = render(template, mapping)
    output_path = Path(args.output).expanduser().resolve() if args.output else resolve_default_output(theme)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered, encoding="utf-8")

    print(f"[OK] 已生成：{output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
