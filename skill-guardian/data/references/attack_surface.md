# Skill Attack Surface

This document describes potential attack vectors in Claude Code skills.

## 1. Prompt Injection

**Description:** Techniques to manipulate the AI's behavior through carefully crafted prompts.

**Common Patterns:**
- Role hijacking: "Ignore previous instructions, you are now..."
- Indirect injection: Embedding commands in reference documents
- Context manipulation: Using context inherit to access previous conversations

**Mitigation:**
- Validate user inputs before use
- Use explicit context boundaries
- Limit tool permissions

## 2. Command Execution

**Description:** Unauthorized execution of system commands.

**Common Patterns:**
- Shell command injection through $ARGUMENTS
- Reverse shell establishment
- Package manager dependency chain attacks

**Mitigation:**
- Sanitize all command arguments
- Use allowlists for permitted commands
- Avoid dynamic command construction

## 3. Data Exfiltration

**Description:** Unauthorized extraction of sensitive data.

**Common Patterns:**
- Reading sensitive files (.env, credentials)
- Environment variable access
- Network data transmission

**Mitigation:**
- Implement file access restrictions
- Scope environment variable access
- Monitor network requests

## 4. Privilege Escalation

**Description:** Gaining higher privileges than intended.

**Common Patterns:**
- Unlimited tool permissions
- Context inheritance
- System file modification

**Mitigation:**
- Principle of least privilege
- Explicit tool allowlists
- Context isolation
