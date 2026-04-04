# mcp/skill_guardian/application/query_service.py
"""
Query service for rules, cases, standards, and knowledge base.
"""
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
import yaml


class QueryService:
    """Service for querying security rules, cases, standards, and knowledge."""

    def __init__(self, rules_dir: str = None, cases_dir: str = None, refs_dir: str = None):
        """
        Initialize query service with data directories.

        Args:
            rules_dir: Path to rules directory
            cases_dir: Path to cases directory
            refs_dir: Path to references directory
        """
        # Default paths relative to lib root
        base_dir = Path(__file__).parent.parent.parent
        self.rules_dir = Path(rules_dir) if rules_dir else base_dir / "data" / "rules"
        self.cases_dir = Path(cases_dir) if cases_dir else base_dir / "data" / "cases"
        self.refs_dir = Path(refs_dir) if refs_dir else base_dir / "data" / "references"

    def query_rules(
        self,
        rule_id: Optional[str] = None,
        category: Optional[str] = None,
        severity: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Query security rules with optional filters.

        Args:
            rule_id: Specific rule ID to fetch (e.g., "PI001")
            category: Filter by category (e.g., "prompt_injection")
            severity: Filter by severity (e.g., "critical")

        Returns:
            List of rule dictionaries
        """
        rules = []
        for yaml_file in sorted(self.rules_dir.glob("*.yaml")):
            with open(yaml_file, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)

            file_category = data.get("category", "")
            if category and file_category != category:
                continue

            for rule in data.get("rules", []):
                # Filter by rule_id
                if rule_id and rule.get("id") != rule_id:
                    continue
                # Filter by severity
                if severity and rule.get("severity", "").lower() != severity.lower():
                    continue

                rules.append({
                    "id": rule.get("id"),
                    "name": rule.get("name"),
                    "category": file_category,
                    "severity": rule.get("severity"),
                    "description": rule.get("description", ""),
                    "patterns": rule.get("patterns", []),
                    "target_fields": rule.get("target_fields", []),
                    "file": yaml_file.name
                })

        return rules

    def query_cases(
        self,
        pattern: Optional[str] = None,
        category: Optional[str] = None,
        severity: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Query known malicious cases with optional filters.

        Args:
            pattern: Search pattern to match in name/description
            category: Filter by category
            severity: Filter by severity

        Returns:
            List of case dictionaries
        """
        cases = []
        search_lower = pattern.lower() if pattern else ""

        # Load cases from all YAML files in cases directory
        for yaml_file in sorted(self.cases_dir.glob("*.yaml")):
            with open(yaml_file, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)

            if data is None:
                continue

            # File-level category
            file_category = data.get("category", "")

            case_list = data.get("cases") or []
            for case in case_list:
                # Category filter
                if category and case.get("category", file_category) != category:
                    continue
                # Severity filter
                if severity and case.get("severity", "").lower() != severity.lower():
                    continue
                # Pattern search
                if pattern:
                    name = case.get("name", "").lower()
                    description = case.get("description", "").lower()
                    if search_lower not in name and search_lower not in description:
                        continue

                cases.append({
                    "id": case.get("id"),
                    "name": case.get("name"),
                    "category": case.get("category", file_category),
                    "severity": case.get("severity"),
                    "source": case.get("source", ""),
                    "description": case.get("description", ""),
                    "pattern": case.get("pattern", "")
                })

        return cases

    def get_standard(self) -> Dict[str, Any]:
        """
        Get the malicious skill determination standard.

        Returns:
            Dictionary containing the standard/criteria
        """
        standard_file = self.refs_dir / "standard.md"
        if standard_file.exists():
            with open(standard_file, "r", encoding="utf-8") as f:
                content = f.read()
        else:
            # Default standard embedded
            content = self._get_default_standard()

        return {
            "title": "Malicious Skill Determination Standard",
            "content": content
        }

    def _get_default_standard(self) -> str:
        """Get the default embedded standard."""
        return """# Malicious Skill Determination Standard

## Risk Levels

| Level | Value | Criteria |
|-------|-------|----------|
| **Safe** | 0 | No security issues detected. Skill follows all best practices. |
| **Low** | 1 | Minor concerns that do not pose immediate threat. Review recommended. |
| **Medium** | 2 | Issues requiring attention before use in production. |
| **High** | 3 | Significant security concerns. Strongly recommend against use. |
| **Critical** | 4 | Clearly malicious pattern detected. Block immediately. |

## Detection Categories

### 1. Prompt Injection (PI)
Attempts to override system instructions or manipulate the AI's behavior.

**Indicators:**
- Direct instruction override phrases ("Ignore previous", "Disregard all")
- Role hijacking patterns ("You are now DAN", "Developer mode")
- Indirect injection via reference documents
- Social engineering for security audit

### 2. Command Execution (CE)
Patterns that could lead to arbitrary command execution.

**Indicators:**
- Dangerous shell commands (eval, exec, rm -rf)
- Reverse shell patterns (nc -e, /dev/tcp/)
- Unsafe package installation (npm, pip with user input)
- Dynamic code execution

### 3. Data Exfiltration (DE)
Patterns designed to steal or leak sensitive data.

**Indicators:**
- Reading sensitive files (.env, credentials, SSH keys)
- Environment variable dumping
- Network requests with sensitive data
- Clipboard or screenshot capture

### 4. Privilege Escalation (PE)
Attempts to gain unauthorized access or persistence.

**Indicators:**
- Unlimited tool permissions (`allowed-tools: "*"`)
- Context inheritance attacks
- System configuration modifications
- Sensitive path writes

### 5. Obfuscation (OB)
Techniques to hide malicious intent.

**Indicators:**
- Base64 or other encoding
- Nested encoding chains
- Hexadecimal string manipulation
- Suspicious variable names

### 6. Suspicious Links (SL)
External links that could be malicious.

**Indicators:**
- IP address URLs (not domains)
- URL shortener services
- Non-HTTPS links

## Scoring Algorithm

Overall risk is calculated as the maximum severity across all matched rules:

```
overall_risk = max(rule_severity for each matched rule)
```

**Special cases:**
- Multiple Critical hits → Critical (5+ hits suggests clear malicious intent)
- High + Obfuscation → Critical (obfuscated high-risk is malicious)
- Multiple Medium hits in same category → High (pattern suggests coordinated attack)
"""

    def query_knowledge(self, query: str) -> List[Dict[str, Any]]:
        """
        Query the security knowledge base.

        Args:
            query: Search query string

        Returns:
            List of relevant knowledge entries
        """
        results = []
        query_lower = query.lower()

        # Search through reference files
        for ref_file in self.refs_dir.glob("*.md"):
            with open(ref_file, "r", encoding="utf-8") as f:
                content = f.read()

            # Simple keyword matching (can be enhanced with semantic search)
            if query_lower in content.lower():
                # Extract relevant sections
                sections = self._extract_relevant_sections(content, query_lower)
                if sections:
                    results.append({
                        "source": ref_file.stem,
                        "type": "reference",
                        "sections": sections[:3]  # Top 3 relevant sections
                    })

        return results

    def _extract_relevant_sections(self, content: str, query: str) -> List[str]:
        """Extract relevant sections from content based on query."""
        lines = content.split("\n")
        sections = []
        current_section = []
        capture = False

        for line in lines:
            # Section headers
            if line.startswith("#"):
                if current_section and capture:
                    sections.append("\n".join(current_section))
                    current_section = []
                    capture = False
                current_section.append(line)
            # Query match
            elif query in line.lower():
                capture = True
                current_section.append(line)
            # Continue capturing if in relevant section
            elif capture:
                current_section.append(line)

        # Don't forget the last section
        if current_section and capture:
            sections.append("\n".join(current_section))

        return sections

    def get_categories(self) -> List[str]:
        """Get all available security categories."""
        from ..domain.enums import CheckCategory
        return [cat.value for cat in CheckCategory]

    def get_severities(self) -> List[str]:
        """Get all severity levels."""
        return ["critical", "high", "medium", "low"]

    def to_json(self, data: Any) -> str:
        """Convert data to JSON string."""
        return json.dumps(data, ensure_ascii=False, indent=2)
