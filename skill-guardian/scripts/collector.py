#!/usr/bin/env python3
"""
Skill Guardian 季度内容收集脚本
从外部来源收集新的规则和案例
"""
import argparse
import yaml
from pathlib import Path
from datetime import datetime

from websearch_agent import WebSearchAgent
from dedup import Deduplicator


def main():
    parser = argparse.ArgumentParser(description="收集季度安全情报")
    parser.add_argument("--quarter", required=True, help="季度，如 2025-Q2")
    parser.add_argument("--output", default="skill-guardian/candidates", help="输出目录")
    parser.add_argument("--skip-search", action="store_true", help="跳过 WebSearch")
    args = parser.parse_args()

    print(f"🔄 开始收集 {args.quarter} 安全情报...")

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 初始化去重工具
    dedup = Deduplicator(
        existing_rules="skill-guardian/data/rules",
        existing_cases="skill-guardian/data/cases/known_malicious.yaml"
    )

    # 1. Agent + WebSearch 动态搜索
    search_results = []
    if not args.skip_search:
        print("\n🔍 Agent + WebSearch 搜索中...")
        agent = WebSearchAgent()
        search_results = agent.search_all_categories()
        print(f"   找到 {len(search_results)} 条新线索")

        # 保存 Agent 发现
        agent.save_findings(search_results, str(output_dir / "agent_findings.yaml"))

    # 2. 生成报告
    report = generate_report(args.quarter, search_results)
    with open(output_dir / "report.md", "w", encoding="utf-8") as f:
        f.write(report)

    print(f"\n✅ 收集完成！")
    print(f"   Agent 发现: {len(search_results)} 条")
    print(f"   输出目录: {output_dir}/")
    print(f"\n⏭ 下一步:")
    print(f"   1. 编辑 {output_dir}/agent_findings.yaml 提取新规则/案例")
    print(f"   2. 创建 {output_dir}/rules_new.yaml 和 cases_new.yaml")
    print(f"   3. 运行 python skill-guardian/scripts/merger.py --quarter {args.quarter}")


def generate_report(quarter: str, findings: list) -> str:
    """生成收集报告"""
    return f"""# {quarter} 季度收集报告

生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M")}

## 概览

- Agent 发现线索: {len(findings)} 条

## 分类统计

| 分类 | 线索数 |
|------|--------|
{generate_category_stats(findings)}

## 需要人工审核

请检查以下文件：
- `candidates/agent_findings.yaml` - Agent 发现的原始数据

## 下一步

1. **审核 Agent 发现**：从 `agent_findings.yaml` 中提取有价值的内容
2. **创建候选文件**：
   - 将新规则添加到 `candidates/rules_new.yaml`
   - 将新案例添加到 `candidates/cases_new.yaml`
3. **运行合并脚本**：
   ```bash
   python skill-guardian/scripts/merger.py --quarter {quarter}
   ```

## 参考资源

- [OWASP AI Security](https://owasp.org/www-project-ai-security/)
- [ClawHub](https://clawhub.ai)
- [Agent Skills Market](https://agentskills.cc)
"""


def generate_category_stats(findings: list) -> str:
    """生成分类统计"""
    from collections import Counter

    categories = [f.get("category", "unknown") for f in findings]
    counter = Counter(categories)

    lines = []
    for cat, count in counter.most_common():
        lines.append(f"| {cat} | {count} |")

    return "\n".join(lines) if lines else "| (无) | 0 |"


if __name__ == "__main__":
    main()
