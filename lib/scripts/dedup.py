#!/usr/bin/env python3
"""
智能去重工具 - 避免重复规则和案例
"""
import re
from pathlib import Path
from typing import List, Dict, Any
import yaml


class Deduplicator:
    """去重工具类"""

    def __init__(self, existing_rules: str, existing_cases: str):
        """
        初始化去重工具

        Args:
            existing_rules: 现有规则目录路径
            existing_cases: 现有案例文件路径
        """
        self.rules_dir = Path(existing_rules)
        self.cases_file = Path(existing_cases)

        # 加载现有规则模式
        self.existing_patterns = self._load_existing_patterns()
        # 加载现有案例标题
        self.existing_case_titles = self._load_existing_case_titles()

    def _load_existing_patterns(self) -> set:
        """加载所有现有规则的模式"""
        patterns = set()
        for yaml_file in self.rules_dir.glob("*.yaml"):
            with open(yaml_file, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            for rule in data.get("rules", []):
                for pattern in rule.get("patterns", []):
                    # 标准化模式用于比较
                    normalized = re.sub(r'\s+', ' ', pattern.strip())
                    patterns.add(normalized)
        return patterns

    def _load_existing_case_titles(self) -> set:
        """加载现有案例标题"""
        titles = set()
        if self.cases_file.exists():
            with open(self.cases_file, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            for case in data.get("cases", []):
                titles.add(case.get("name", "").lower().strip())
        return titles

    def deduplicate_rules(self, new_rules: List[Dict]) -> List[Dict]:
        """
        去重规则列表

        Args:
            new_rules: 候选规则列表

        Returns:
            去重后的规则列表
        """
        unique_rules = []

        for rule in new_rules:
            # 检查模式是否已存在
            is_duplicate = False
            for pattern in rule.get("patterns", []):
                normalized = re.sub(r'\s+', ' ', pattern.strip())
                if normalized in self.existing_patterns:
                    is_duplicate = True
                    break

            if not is_duplicate:
                unique_rules.append(rule)

        return unique_rules

    def deduplicate_cases(self, new_cases: List[Dict]) -> List[Dict]:
        """
        去重案例列表

        Args:
            new_cases: 候选案例列表

        Returns:
            去重后的案例列表
        """
        unique_cases = []

        for case in new_cases:
            title = case.get("name", "").lower().strip()
            if title not in self.existing_case_titles:
                unique_cases.append(case)

        return unique_cases

    def deduplicate_findings(self, findings: List[Dict]) -> List[Dict]:
        """
        去重 Agent 发现的线索

        Args:
            findings: Agent 发现的线索列表

        Returns:
            去重后的线索列表
        """
        seen_urls = set()
        unique_findings = []

        for finding in findings:
            url = finding.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_findings.append(finding)

        return unique_findings


if __name__ == "__main__":
    # 测试运行
    dedup = Deduplicator("skill-guardian/data/rules", "skill-guardian/data/cases/known_malicious.yaml")
    print(f"已加载 {len(dedup.existing_patterns)} 个规则模式")
    print(f"已加载 {len(dedup.existing_case_titles)} 个案例标题")
