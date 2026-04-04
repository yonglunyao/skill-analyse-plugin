# Safe Skill Patterns

This document describes secure coding patterns for Claude Code skills.

## 1. Input Validation

Always validate and sanitize user inputs:

```yaml
description: "Validates user input before processing"
```

## 2. Explicit Tool Permissions

Use specific tool permissions:

```yaml
allowed-tools:
  - Read
  - Grep
```

Avoid:
```yaml
allowed-tools: "*"  # DON'T DO THIS
```

## 3. Context Isolation

Use explicit context mode:

```yaml
context: own
```

Avoid:
```yaml
context: inherit  # DON'T DO THIS
```

## 4. Safe Command Construction

Use safe command patterns:

```python
# Good: Use subprocess with list arguments
subprocess.run(["ls", "-la", path])

# Bad: String concatenation
os.system(f"ls -la {path}")  # DON'T DO THIS
```

## 5. Error Handling

Always handle errors gracefully:

```python
try:
    result = process_input(user_input)
except ValueError as e:
    return f"Invalid input: {e}"
```
