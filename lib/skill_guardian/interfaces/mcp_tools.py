"""
MCP tool definitions for Skill Guardian.

This module exposes the application services as MCP tools that Claude Code can invoke.
"""

from typing import List, Optional
from fastmcp import FastMCP

from ..application.parser import SkillParser
from ..application.analyzer import SecurityAnalyzer
from ..application.reporter import ReportGenerator
from ..application.query_service import QueryService
from ..domain.models import ParsedSkill
from ..domain.enums import CheckCategory


def create_mcp_server() -> FastMCP:
    """
    Create and configure the MCP server with Skill Guardian tools.

    Returns:
        FastMCP: Configured MCP server instance
    """
    mcp = FastMCP("skill_guardian")

    # Initialize services
    parser = SkillParser()
    analyzer = SecurityAnalyzer()
    reporter = ReportGenerator()
    query = QueryService()

    @mcp.tool()
    def parse_skill(path: str) -> str:
        """
        Parse a skill definition from file or directory.

        Args:
            path: File path or directory path containing skill definition

        Returns:
            JSON string containing parsed skill structure
        """
        try:
            result = parser.parse(path)
            return parser.to_json(result)
        except Exception as e:
            return f"Error parsing skill: {str(e)}"

    @mcp.tool()
    def check_security(parsed_skill: dict, categories: Optional[List[str]] = None) -> str:
        """
        Perform security analysis on parsed skill definition.

        Args:
            parsed_skill: Parsed skill dictionary from parse_skill()
            categories: Optional list of security categories to check.
                       If None, checks all categories.

        Returns:
            JSON string containing security analysis results
        """
        try:
            # Convert dict to ParsedSkill object
            skill = ParsedSkill(**parsed_skill)

            # Convert string categories to CheckCategory enum
            enum_categories = None
            if categories:
                enum_categories = [CheckCategory(c) for c in categories]

            results = analyzer.analyze(skill, enum_categories)
            return analyzer.to_json(results)
        except Exception as e:
            return f"Error checking security: {str(e)}"

    @mcp.tool()
    def generate_report(results: List[dict], output_dir: str = ".") -> str:
        """
        Generate security report from analysis results.

        Args:
            results: List of security analysis results
            output_dir: Directory to write report files (default: current directory)

        Returns:
            JSON string with paths to generated report files
        """
        try:
            report_paths = reporter.generate(results, output_dir)
            return reporter.to_json(report_paths)
        except Exception as e:
            return f"Error generating report: {str(e)}"

    @mcp.tool()
    def query_rules(
        rule_id: Optional[str] = None,
        category: Optional[str] = None,
        severity: Optional[str] = None
    ) -> str:
        """
        Query security rules with optional filters.

        Args:
            rule_id: Specific rule ID to fetch (e.g., "PI001")
            category: Filter by category (e.g., "prompt_injection")
            severity: Filter by severity (e.g., "critical")

        Returns:
            JSON string containing matching rules
        """
        try:
            rules = query.query_rules(rule_id=rule_id, category=category, severity=severity)
            return query.to_json(rules)
        except Exception as e:
            return f"Error querying rules: {str(e)}"

    @mcp.tool()
    def query_cases(
        pattern: Optional[str] = None,
        category: Optional[str] = None,
        severity: Optional[str] = None
    ) -> str:
        """
        Query known malicious cases with optional filters.

        Args:
            pattern: Search pattern to match in name/description
            category: Filter by category
            severity: Filter by severity

        Returns:
            JSON string containing matching cases
        """
        try:
            cases = query.query_cases(pattern=pattern, category=category, severity=severity)
            return query.to_json(cases)
        except Exception as e:
            return f"Error querying cases: {str(e)}"

    @mcp.tool()
    def get_standard() -> str:
        """
        Get the malicious skill determination standard.

        Returns:
            JSON string containing the standard document
        """
        try:
            standard = query.get_standard()
            return query.to_json(standard)
        except Exception as e:
            return f"Error getting standard: {str(e)}"

    @mcp.tool()
    def query_knowledge(query: str) -> str:
        """
        Query the security knowledge base.

        Args:
            query: Search query string

        Returns:
            JSON string containing relevant knowledge entries
        """
        try:
            results = query.query_knowledge(query)
            return query.to_json(results)
        except Exception as e:
            return f"Error querying knowledge: {str(e)}"

    @mcp.tool()
    def get_categories() -> str:
        """
        Get all available security categories.

        Returns:
            JSON string containing category list
        """
        try:
            categories = query.get_categories()
            return query.to_json({"categories": categories})
        except Exception as e:
            return f"Error getting categories: {str(e)}"

    @mcp.tool()
    def get_severities() -> str:
        """
        Get all severity levels.

        Returns:
            JSON string containing severity list
        """
        try:
            severities = query.get_severities()
            return query.to_json({"severities": severities})
        except Exception as e:
            return f"Error getting severities: {str(e)}"

    return mcp


def run():
    """Start the MCP server."""
    mcp = create_mcp_server()
    mcp.run()


if __name__ == "__main__":
    run()
