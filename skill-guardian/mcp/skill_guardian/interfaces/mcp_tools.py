"""
MCP tool definitions for Skill Guardian.

This module exposes the application services as MCP tools that Claude Code can invoke.
"""

from typing import List, Optional
from mcp.server.fastmcp import FastMCP

from ..services.skill_parser import SkillParser
from ..services.security_analyzer import SecurityAnalyzer
from ..services.reporter import Reporter


def create_mcp_server() -> FastMCP:
    """
    Create and configure the MCP server with Skill Guardian tools.

    Returns:
        FastMCP: Configured MCP server instance
    """
    mcp = FastMCP("skill-guardian")

    # Initialize services
    parser = SkillParser()
    analyzer = SecurityAnalyzer()
    reporter = Reporter()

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
            results = analyzer.analyze(parsed_skill, categories)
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

    return mcp


def run():
    """Start the MCP server."""
    mcp = create_mcp_server()
    mcp.run()


if __name__ == "__main__":
    run()
