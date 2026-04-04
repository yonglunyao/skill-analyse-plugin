---
name: knowledge
namespace: skill-guardian
description: Query security knowledge base
user-invocable: true
allowed-tools:
  - mcp__skill_guardian__query_knowledge
model: sonnet
context: own
---

# Skill Guardian Knowledge Base

Query security references, attack patterns, and best practices.

## Usage

```
/skill-guardian:knowledge <query>
```

**Arguments:**
- `query`: Search query (keywords or topic)

## Topics Covered

### Attack Patterns
- Prompt injection techniques
- Command execution vectors
- Data exfiltration methods
- Privilege escalation paths
- Obfuscation techniques

### Best Practices
- Safe skill design patterns
- Input validation approaches
- Permission management
- Context isolation strategies

### References
- OWASP AI Security Guidelines
- AI safety research papers
- Real-world incident analyses

## Example

```
/skill-guardian:knowledge prompt injection
```

Returns relevant sections from:
- attack_surface.md (common attack patterns)
- safe_patterns.md (prevention strategies)
- Other reference documents

## Use Cases

```
# Learn about specific attack types
/skill-guardian:knowledge reverse shell

# Find prevention strategies
/skill-guardian:knowledge input validation

# Understand context security
/skill-guardian:knowledge context inheritance
```

## Contributing

The knowledge base is stored in `data/references/`. Add new references as markdown files to expand the knowledge base.
