# mcp/skill_guardian/application/analyzer.py
from typing import List, Optional
from datetime import datetime
from ..domain.models import ParsedSkill, RuleCheckResult, AnalysisResult
from ..domain.rules import RuleEngine
from ..domain.enums import RiskLevel, CheckCategory
from ..infrastructure.rule_loader import RuleLoader

class SecurityAnalyzer:
    """Security analysis orchestrator"""

    def __init__(self, rules_dir: str = "data/rules"):
        self.rules_dir = rules_dir
        self.engine = RuleEngine()
        self._load_rules()

    def _load_rules(self) -> None:
        """Load all security rules into the engine"""
        loader = RuleLoader(self.rules_dir)
        rules = loader.load_all()
        self.engine.add_rules(rules)

    def analyze(
        self,
        skill: ParsedSkill,
        categories: Optional[List[CheckCategory]] = None
    ) -> AnalysisResult:
        """Analyze a skill for security issues"""
        if categories is None:
            categories = [
                CheckCategory.PROMPT_INJECTION,
                CheckCategory.COMMAND_EXECUTION,
                CheckCategory.DATA_EXFILTRATION,
                CheckCategory.PRIVILEGE_ESCALATION,
                CheckCategory.OBFUSCATION,
                CheckCategory.SUSPICIOUS_LINKS,
                CheckCategory.SCRIPT_EXECUTION,
            ]

        # Run rule checks
        rule_results = self.engine.check(skill, categories)

        # Calculate overall risk
        overall_risk = self._calculate_overall_risk(rule_results)

        # Generate findings
        findings = self._generate_findings(rule_results)

        # Generate summary
        summary = self._generate_summary(rule_results, overall_risk)

        # Collect confirmations
        confirmations = self._collect_confirmations(rule_results)

        # Generate fix suggestions
        fix_suggestions = self._generate_fix_suggestions(rule_results)

        # Metadata
        metadata = self._extract_metadata(skill, rule_results)

        return AnalysisResult(
            skill_name=skill.name,
            source_path=skill.source_path,
            rule_results=rule_results,
            overall_risk=overall_risk,
            summary=summary,
            findings=findings,
            confirmations=confirmations,
            fix_suggestions=fix_suggestions,
            metadata=metadata
        )

    def _calculate_overall_risk(self, results: List[RuleCheckResult]) -> RiskLevel:
        """Calculate overall risk from rule results"""
        if not results:
            return RiskLevel.Safe

        # Return highest severity among matched rules
        matched = [r for r in results if r.matched]
        if not matched:
            return RiskLevel.Safe

        return max(r.severity for r in matched)

    def _generate_findings(self, results: List[RuleCheckResult]) -> List[str]:
        """Generate human-readable findings"""
        findings = []
        for result in results:
            if result.matched:
                level_name = result.severity.name.title()
                findings.append(f"{level_name}: {result.rule_name} - {result.details}")
        return findings

    def _generate_summary(self, results: List[RuleCheckResult], risk: RiskLevel) -> str:
        """Generate analysis summary"""
        matched_count = sum(1 for r in results if r.matched)
        total_count = len(results)

        if matched_count == 0:
            return "No security issues detected. This skill appears safe."

        risk_name = risk.name.title()
        return f"Found {matched_count} potential security issue(s) out of {total_count} checks. Overall risk: {risk_name}."

    def _collect_confirmations(self, results: List[RuleCheckResult]) -> List[str]:
        """Collect items requiring manual confirmation"""
        confirmations = []
        for result in results:
            if result.matched and result.severity >= RiskLevel.Medium:
                confirmations.append(f"Manual review needed: {result.rule_name}")
        return confirmations

    def _generate_fix_suggestions(self, results: List[RuleCheckResult]) -> List[str]:
        """Generate fix suggestions"""
        suggestions = []
        for result in results:
            if result.matched:
                suggestions.append(f"Address {result.rule_id}: {result.rule_name}")
        return suggestions

    def _extract_metadata(self, skill: ParsedSkill, results: List[RuleCheckResult]) -> dict:
        """Extract analysis metadata"""
        return {
            "has_scripts": len(skill.scripts) > 0,
            "has_external_links": self._has_external_links(skill),
            "context_mode": skill.frontmatter.get("context", "default"),
            "allowed_tools": skill.frontmatter.get("allowed-tools", ""),
            "scripts_count": len(skill.scripts),
            "references_count": len(skill.references),
            "analyzed_at": datetime.now().isoformat(),
            "category_hits": self._count_by_category(results),
        }

    def _has_external_links(self, skill: ParsedSkill) -> bool:
        """Check if skill contains external links"""
        import re
        text = skill.body + str(skill.frontmatter)
        return bool(re.search(r"https?://", text))

    def _count_by_category(self, results: List[RuleCheckResult]) -> dict:
        """Count hits by category"""
        counts = {}
        for result in results:
            if result.matched:
                counts[result.category] = counts.get(result.category, 0) + 1
        return counts
