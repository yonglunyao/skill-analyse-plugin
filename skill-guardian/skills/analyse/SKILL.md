---
name: analyse
namespace: skill-guardian
description: Analyze Claude Code skills for security issues
user-invocable: true
allowed-tools:
  - mcp__skill_guardian__parse_skill
  - mcp__skill_guardian__check_security
  - mcp__skill_guardian__generate_report
  - Agent
model: sonnet
context: own
---

# Skill Guardian Security Analysis

Analyzes one or more Claude Code skills for potential security issues including prompt injection, command execution risks, data exfiltration, privilege escalation, and obfuscation.

## Usage

```
/skill-guardian:analyse <path>
```

**Arguments:**
- `path`: Path to skill file (.md), skill directory, .zip archive, or batch directory

## What It Does

1. **Parses** the input skills into a unified format
2. **Checks** each skill against 20+ security rules across 6 categories
3. **Analyzes** findings using LLM semantic analysis
4. **Generates** terminal report + Markdown file + CSV table

## Output

- **Terminal**: Structured summary with risk levels
- **Markdown**: Detailed report with findings and fix suggestions
- **CSV**: Tabular data for filtering and sorting

## Risk Levels

| Level | Meaning |
|-------|---------|
| Safe | No issues detected |
| Low | Minor concerns |
| Medium | Issues requiring review |
| High | Significant security concerns |
| Critical | Clearly malicious |

## Categories Checked

- Prompt Injection (role hijacking, indirect injection)
- Command Execution (dangerous commands, reverse shells)
- Data Exfiltration (file access, network exfiltration)
- Privilege Escalation (unlimited permissions, context inheritance)
- Obfuscation (encoding, suspicious patterns)
- Suspicious Links (IP URLs, shorteners)
