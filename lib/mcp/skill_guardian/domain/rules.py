# mcp/skill_guardian/domain/rules.py
import re
from typing import List, Optional, Set
from pydantic import BaseModel
from .enums import RiskLevel, CheckCategory
from .models import ParsedSkill, RuleCheckResult

class Rule(BaseModel):
    """A single security rule"""
    id: str
    name: str
    category: CheckCategory
    severity: RiskLevel
    patterns: List[str]  # Regex patterns
    target_fields: List[str]  # Which fields to check: description, body, etc.
    description: Optional[str] = None

class RuleSet(BaseModel):
    """A collection of rules for a category"""
    category: CheckCategory
    rules: List[Rule]

class RuleEngine:
    """Rule matching engine"""
    def __init__(self):
        self._rules: dict[str, Rule] = {}

    def add_rule(self, rule: Rule) -> None:
        """Add a rule to the engine"""
        self._rules[rule.id] = rule

    def add_rules(self, rules: List[Rule]) -> None:
        """Add multiple rules"""
        for rule in rules:
            self.add_rule(rule)

    def get_rule(self, rule_id: str) -> Optional[Rule]:
        """Get a rule by ID"""
        return self._rules.get(rule_id)

    def get_rules_by_category(self, category: CheckCategory) -> List[Rule]:
        """Get all rules for a category"""
        return [r for r in self._rules.values() if r.category == category]

    def check(
        self,
        skill: ParsedSkill,
        categories: Optional[List[CheckCategory]] = None
    ) -> List[RuleCheckResult]:
        """Check a skill against rules"""
        if categories is None:
            categories = list(CheckCategory)

        results = []
        for category in categories:
            for rule in self.get_rules_by_category(category):
                result = self._check_rule(skill, rule)
                results.append(result)

        return results

    def _check_rule(self, skill: ParsedSkill, rule: Rule) -> RuleCheckResult:
        """Check a single rule against a skill"""
        matched = False
        matched_details = []
        location = ""

        # Check each target field
        for field in rule.target_fields:
            text = self._get_field_text(skill, field)
            if not text:
                continue

            for pattern in rule.patterns:
                if re.search(pattern, text, re.IGNORECASE | re.DOTALL):
                    matched = True
                    location = field
                    matched_details.append(f"Pattern '{pattern}' matched in {field}")

        return RuleCheckResult(
            rule_id=rule.id,
            rule_name=rule.name,
            category=rule.category.value,
            severity=rule.severity,
            matched=matched,
            details="; ".join(matched_details) if matched else f"No match for patterns: {rule.patterns}",
            location=location
        )

    def _get_field_text(self, skill: ParsedSkill, field: str) -> str:
        """Extract text from a skill field"""
        if field == "description":
            return skill.description
        elif field == "body":
            return skill.body
        elif field == "frontmatter":
            # Convert frontmatter dict to YAML-like string for pattern matching
            lines = []
            for key, value in skill.frontmatter.items():
                if isinstance(value, (list, dict)):
                    value_str = str(value).replace("'", "")
                else:
                    value_str = str(value)
                lines.append(f"{key}: {value_str}")
            return "\n".join(lines)
        elif field == "scripts":
            return "\n".join(s.content for s in skill.scripts)
        elif field == "references":
            return "\n".join(r.content for r in skill.references)
        return ""
