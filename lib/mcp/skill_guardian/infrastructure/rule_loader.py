# mcp/skill_guardian/infrastructure/rule_loader.py
import os
import yaml
from pathlib import Path
from typing import List, Dict, Any
from ..domain.rules import Rule
from ..domain.enums import CheckCategory, RiskLevel

class RuleLoader:
    """Load security rules from YAML files"""

    def __init__(self, rules_dir: str):
        self.rules_dir = Path(rules_dir)

    def load_from_file(self, filename: str) -> List[Rule]:
        """Load rules from a single YAML file"""
        file_path = self.rules_dir / filename

        if not file_path.exists():
            raise FileNotFoundError(f"Rule file not found: {file_path}")

        with open(file_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        return self._parse_rule_file(data)

    def load_all(self) -> List[Rule]:
        """Load all rules from the rules directory"""
        all_rules = []

        for yaml_file in self.rules_dir.glob("*.yaml"):
            rules = self.load_from_file(yaml_file.name)
            all_rules.extend(rules)

        return all_rules

    def _parse_rule_file(self, data: Dict[str, Any]) -> List[Rule]:
        """Parse rule data from YAML"""
        category_str = data.get("category", "")
        category = CheckCategory(category_str)

        rules_data = data.get("rules", [])
        rules = []

        for rule_data in rules_data:
            rule = Rule(
                id=rule_data["id"],
                name=rule_data["name"],
                category=category,
                severity=RiskLevel[rule_data["severity"].capitalize()],
                patterns=rule_data["patterns"],
                target_fields=rule_data["target_fields"],
                description=rule_data.get("description", ""),
            )
            rules.append(rule)

        return rules
