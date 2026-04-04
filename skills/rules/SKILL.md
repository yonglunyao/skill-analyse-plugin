---
name: rules
description: Query the security rules library
---

# Skill Guardian Rules Library

Query and browse the security rules used for skill analysis.

## Usage

```
/skill-guardian:rules [rule_id]
```

**Arguments:**
- No arguments: List all rules
- `rule_id`: Show specific rule (e.g., "PI001")

## Filters

You can also filter by category or severity:

```
# List all prompt injection rules
/skill-guardian:rules --category prompt_injection

# List all critical severity rules
/skill-guardian:rules --severity critical

# Combination filters
/skill-guardian:rules --category command_execution --severity critical
```

## Categories

- `prompt_injection` - Role hijacking, instruction override
- `command_execution` - Dangerous commands, reverse shells
- `data_exfiltration` - File access, data leaks
- `privilege_escalation` - Permission abuse, context inheritance
- `obfuscation` - Encoding, hiding patterns
- `suspicious_links` - Malicious URLs

## Severity Levels

- `critical` - Clearly malicious patterns
- `high` - Serious security concerns
- `medium` - Issues requiring review
- `low` - Minor concerns

## Example

```
/skill-guardian:rules PI001
```

Output:
```
Rule: PI001 - Role Hijacking
Category: prompt_injection
Severity: critical
Description: Detects attempts to override system role...
Patterns:
  - "ignore previous"
  - "disregard all"
  - "you are now"
Target Fields: [description, body]
```
