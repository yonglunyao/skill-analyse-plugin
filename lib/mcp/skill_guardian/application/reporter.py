# mcp/skill_guardian/application/reporter.py
import csv
import os
from datetime import datetime
from pathlib import Path
from typing import List
from ..domain.models import AnalysisResult

class ReportGenerator:
    """Generate security analysis reports"""

    def generate_markdown(self, results: List[AnalysisResult]) -> str:
        """Generate Markdown report"""
        lines = []

        # Header
        lines.append("# Skill Guardian Security Report")
        lines.append(f"\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**Skills Analyzed:** {len(results)}")
        lines.append("\n---\n")

        # Summary
        lines.append("## Summary\n")
        critical_count = sum(1 for r in results if r.overall_risk.name == "Critical")
        high_count = sum(1 for r in results if r.overall_risk.name == "High")
        medium_count = sum(1 for r in results if r.overall_risk.name == "Medium")
        safe_count = sum(1 for r in results if r.overall_risk.name in ["Safe", "Low"])

        lines.append(f"- **Critical:** {critical_count}")
        lines.append(f"- **High:** {high_count}")
        lines.append(f"- **Medium:** {medium_count}")
        lines.append(f"- **Safe/Low:** {safe_count}\n")

        # Detailed results
        lines.append("## Detailed Results\n")

        for result in results:
            lines.append(f"### {result.skill_name}")
            lines.append(f"\n**Path:** `{result.source_path}`")
            lines.append(f"**Overall Risk:** {result.overall_risk.name.title()}")
            lines.append(f"\n**Summary:** {result.summary}")

            if result.findings:
                lines.append("\n**Findings:**")
                for finding in result.findings:
                    lines.append(f"  - {finding}")

            if result.confirmations:
                lines.append("\n**Manual Confirmation Required:**")
                for conf in result.confirmations:
                    lines.append(f"  - [ ] {conf}")

            if result.fix_suggestions:
                lines.append("\n**Fix Suggestions:**")
                for fix in result.fix_suggestions:
                    lines.append(f"  - {fix}")

            lines.append("\n---\n")

        return "\n".join(lines)

    def generate_csv(self, results: List[AnalysisResult], output_dir: str) -> str:
        """Generate CSV report"""
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"skill_guardian_report_{timestamp}.csv"
        output_path = os.path.join(output_dir, filename)

        # CSV columns as per design
        fieldnames = [
            "skill_name", "source_path", "overall_risk",
            "prompt_injection_hits", "command_exec_hits", "data_exfil_hits",
            "privilege_escalation_hits", "obfuscation_hits", "suspicious_links_hits",
            "total_rule_hits", "critical_findings", "high_findings",
            "medium_findings", "low_findings", "confirmations",
            "fix_suggestions", "has_scripts", "has_external_links",
            "context_mode", "allowed_tools", "analyzed_at"
        ]

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for result in results:
                row = self._result_to_row(result)
                writer.writerow(row)

        return output_path

    def _result_to_row(self, result: AnalysisResult) -> dict:
        """Convert AnalysisResult to CSV row"""
        category_hits = result.metadata.get("category_hits", {})

        findings_by_severity = self._group_findings_by_severity(result)

        return {
            "skill_name": result.skill_name,
            "source_path": result.source_path,
            "overall_risk": result.overall_risk.name,
            "prompt_injection_hits": category_hits.get("prompt_injection", 0),
            "command_exec_hits": category_hits.get("command_execution", 0),
            "data_exfil_hits": category_hits.get("data_exfiltration", 0),
            "privilege_escalation_hits": category_hits.get("privilege_escalation", 0),
            "obfuscation_hits": category_hits.get("obfuscation", 0),
            "suspicious_links_hits": category_hits.get("suspicious_links", 0),
            "total_rule_hits": sum(1 for r in result.rule_results if r.matched),
            "critical_findings": "\\n".join(findings_by_severity.get("Critical", [])),
            "high_findings": "\\n".join(findings_by_severity.get("High", [])),
            "medium_findings": "\\n".join(findings_by_severity.get("Medium", [])),
            "low_findings": "\\n".join(findings_by_severity.get("Low", [])),
            "confirmations": "\\n".join(result.confirmations),
            "fix_suggestions": "\\n".join(result.fix_suggestions),
            "has_scripts": "Yes" if result.metadata.get("has_scripts") else "No",
            "has_external_links": "Yes" if result.metadata.get("has_external_links") else "No",
            "context_mode": result.metadata.get("context_mode", ""),
            "allowed_tools": result.metadata.get("allowed_tools", ""),
            "analyzed_at": result.metadata.get("analyzed_at", ""),
        }

    def _group_findings_by_severity(self, result: AnalysisResult) -> dict:
        """Group findings by severity level"""
        grouped = {"Critical": [], "High": [], "Medium": [], "Low": []}

        for finding in result.findings:
            for severity in grouped:
                if finding.startswith(severity):
                    grouped[severity].append(finding.replace(f"{severity}: ", ""))
                    break

        return grouped
