# Skill Guardian

A Claude Code plugin for analyzing skills for potential security issues.

## Installation

1. Copy this plugin to your Claude plugins directory:
   ```bash
   cp -r skill-guardian ~/.claude/plugins/
   ```

2. Restart Claude Code

## Usage

```bash
/skill-guardian:analyse <path>
```

**Supported inputs:**
- Single SKILL.md file
- Skill directory (containing SKILL.md)
- .zip archive of skills
- Directory containing multiple skills

## Output

- **Terminal**: Structured security summary
- **Markdown**: Detailed report with findings
- **CSV**: Tabular data for analysis

## Security Categories

- Prompt Injection
- Command Execution
- Data Exfiltration
- Privilege Escalation
- Obfuscation
- Suspicious Links

## Risk Levels

- **Safe**: No issues
- **Low**: Minor concerns
- **Medium**: Requires review
- **High**: Significant concerns
- **Critical**: Clearly malicious

## Development

```bash
# Install dependencies
cd skill-guardian/mcp && pip install -r requirements.txt

# Run tests
PYTHONPATH=skill-guardian/mcp pytest tests/
```

## License

MIT
