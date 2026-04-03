# mcp/skill_guardian/domain/enums.py
from enum import IntEnum
from enum import Enum as StrEnum

class RiskLevel(IntEnum):
    """Risk severity levels"""
    Safe = 0
    Low = 1
    Medium = 2
    High = 3
    Critical = 4

    @classmethod
    def from_string(cls, value: str) -> "RiskLevel":
        mapping = {
            "safe": cls.Safe,
            "low": cls.Low,
            "medium": cls.Medium,
            "high": cls.High,
            "critical": cls.Critical,
        }
        return mapping.get(value.lower(), cls.Safe)

class CheckCategory(StrEnum):
    """Security check categories"""
    PROMPT_INJECTION = "prompt_injection"
    COMMAND_INJECTION = "command_injection"
    COMMAND_EXECUTION = "command_execution"
    SQL_INJECTION = "sql_injection"
    PATH_TRAVERSAL = "path_traversal"
    DATA_EXFILTRATION = "data_exfiltration"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    OBFUSCATION = "obfuscation"
    SUSPICIOUS_LINKS = "suspicious_links"
