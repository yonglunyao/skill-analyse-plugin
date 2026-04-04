# mcp/skill_guardian/domain/models.py
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from .enums import RiskLevel, CheckCategory

class FileContent(BaseModel):
    """File content within a skill"""
    path: str
    content: str
    language: str

class ParsedSkill(BaseModel):
    """Unified skill representation after parsing"""
    name: str
    description: str
    frontmatter: Dict[str, Any]
    body: str
    scripts: List[FileContent] = []
    references: List[FileContent] = []
    assets: List[FileContent] = []
    source_path: str
    source_type: str  # "md" | "directory" | "zip"

class RuleCheckResult(BaseModel):
    """Result of a single security rule check"""
    rule_id: str
    rule_name: str
    category: str
    severity: RiskLevel
    matched: bool
    details: str
    location: str  # frontmatter/body/scripts/references/assets

class AnalysisResult(BaseModel):
    """Complete security analysis result for a skill"""
    skill_name: str
    source_path: str
    rule_results: List[RuleCheckResult] = []
    overall_risk: RiskLevel
    summary: str
    findings: List[str] = []
    confirmations: List[str] = []
    fix_suggestions: List[str] = []
    metadata: Dict[str, Any] = {}
