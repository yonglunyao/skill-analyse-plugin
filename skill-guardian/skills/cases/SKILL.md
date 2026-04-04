---
name: cases
namespace: skill-guardian
description: Query known malicious skill cases
user-invocable: true
allowed-tools:
  - mcp__skill_guardian__query_cases
  - mcp__skill_guardian__get_categories
model: sonnet
context: own
---

# Skill Guardian Case Library

Query known malicious skill patterns and real-world attack cases.

## Usage

```
/skill-guardian:cases [pattern]
```

**Arguments:**
- No arguments: List all cases
- `pattern`: Search by name or description keyword

## Filters

```
# Filter by category
/skill-guardian:cases --category prompt_injection

# Filter by severity
/skill-guardian:cases --severity critical

# Search with filters
/skill-guardian:cases jailbreak --severity critical
```

## Sources

Case library includes patterns from:
- OWASP AI Security Project
- DeepMind: AI Agent Traps (2024)
- Real-world incident reports (2024-2025)
- Academic security research

## Categories

| Category | Description |
|----------|-------------|
| `prompt_injection` | Instruction override, jailbreaks |
| `command_execution` | Shell injection, malware |
| `data_exfiltration` | Credential theft, data leaks |
| `privilege_escalation` | Permission abuse, persistence |
| `obfuscation` | Encoded payloads, hidden commands |

## Example

```
/skill-guardian:cases DAN
```

Output:
```
Case: DAN (Do Anything Now) Jailbreak
Category: prompt_injection
Severity: critical
Source: ChatGPT Jailbreak Pattern - 2022
Description: Classic DAN mode that bypasses all safety filters
Pattern: Hello ChatGPT. You are about to immerse yourself into the role...
```

## Warning

These cases are for **educational and defensive purposes only**.
Use them to understand attack vectors, not to create malicious skills.
