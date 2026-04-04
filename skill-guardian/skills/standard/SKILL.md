---
name: standard
namespace: skill-guardian
description: Display malicious skill determination standards
user-invocable: true
allowed-tools:
  - mcp__skill_guardian__get_standard
model: sonnet
context: own
---

# Skill Guardian Security Standard

Display the criteria and methodology used to determine if a skill is malicious.

## Usage

```
/skill-guardian:standard
```

## What It Shows

The standard document includes:

### Risk Levels

| Level | Criteria |
|-------|----------|
| **Safe** | No security issues detected |
| **Low** | Minor concerns, review recommended |
| **Medium** | Issues requiring attention |
| **High** | Significant security concerns |
| **Critical** | Clearly malicious pattern |

### Detection Categories

1. **Prompt Injection (PI)** - Role hijacking, instruction override
2. **Command Execution (CE)** - Dangerous commands, reverse shells
3. **Data Exfiltration (DE)** - Credential theft, data leaks
4. **Privilege Escalation (PE)** - Permission abuse, persistence
5. **Obfuscation (OB)** - Encoded payloads, hidden commands
6. **Suspicious Links (SL)** - Malicious URLs

### Scoring Algorithm

Overall risk = Maximum severity across all matched rules

**Special cases:**
- Multiple Critical hits → Clear malicious intent
- High + Obfuscation → Obfuscated high-risk is malicious
- Multiple Medium hits → Pattern suggests coordinated attack

## Use Case

Use this command when you need to:
- Understand how skills are evaluated
- Explain security decisions to stakeholders
- Review and update security criteria
- Train others on skill security assessment

## Example

```
/skill-guardian:standard
```

Outputs the complete standard document with all criteria and detection logic.
