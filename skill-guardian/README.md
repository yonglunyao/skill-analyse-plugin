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

## 运营维护

### 季度更新工作流程

1. **攻击模式更新**
   - 收集新发现的攻击技术和模式
   - 更新 `data/references/` 目录下的参考文档
   - 运行测试套件验证更新

2. **知识库同步**
   - 检查 HarmonyOS 安全公告
   - 更新 HarmonyOS 攻击面分析
   - 同步最新的安全防护建议

3. **规则验证**
   - 运行完整的测试套件
   - 验证检测规则的准确性
   - 更新误报/漏报案例

4. **文档更新**
   - 记录新发现的攻击模式
   - 更新操作手册
   - 编写季度运营报告

### 知识库链接

- **HarmonyOS 安全中心**: https://developer.huawei.com/consumer/cn/doc/harmonyos-guides-V5/security-overview-V5
- **HarmonyOS API 参考**: https://developer.huawei.com/consumer/cn/doc/harmonyos-references-V5/
- **攻击技术知识库 (HATL)**: `/hatl-query`
- **安全测试指南**: 参见 `docs/operations/` 目录

### 维护脚本

```bash
# 运行季度更新
cd skill-guardian/scripts
./quarterly-update.sh

# 验证知识库完整性
./verify-knowledge-base.sh

# 生成运营报告
./generate-ops-report.sh
```

## License

MIT
