# Skill Analyse Plugin

AI Skill 安全分析插件，用于检测和评估 Claude Code Skills 的潜在安全风险。

## Skill Guardian

AI Skill 安全威胁情报收集系统。详见 [skill-guardian/README.md](skill-guardian/README.md)。

### 快速开始

```bash
# 收集季度情报
/collect --quarter 2026-Q2

# 合并审核内容
/continue --quarter 2026-Q2
```

### 功能特性

- **威胁情报收集**: 自动收集 AI 安全威胁情报
- **规则管理**: 维护安全规则库
- **案例库**: 真实攻击案例数据库
- **安全分析**: 分析 Skill 的安全风险

## 安装

1. 克隆此仓库到本地：
   ```bash
   git clone https://github.com/yourusername/skill-analyse-plugin.git
   cd skill-analyse-plugin
   ```

2. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

3. 配置 Claude Code 插件路径（如果需要）

## 使用方法

### 分析单个 Skill

```bash
/skill-guardian:analyse path/to/skill
```

**支持的输入:**
- 单个 SKILL.md 文件
- Skill 目录（包含 SKILL.md）
- Skills 的 .zip 压缩包
- 包含多个 skills 的目录

### 批量分析

```bash
/skill-guardian:analyse path/to/skills/directory
```

### 威胁情报收集

参见 [Skill Guardian 文档](skill-guardian/README.md)。

## 输出格式

- **终端输出**: 结构化安全摘要
- **Markdown**: 详细发现报告
- **CSV**: 表格数据分析

## 安全类别

- Prompt Injection（提示注入）
- Command Execution（命令执行）
- Data Exfiltration（数据泄露）
- Privilege Escalation（权限提升）
- Obfuscation（代码混淆）
- Suspicious Links（可疑链接）

## 风险等级

- **Safe**: 无问题
- **Low**: 轻微关注
- **Medium**: 需要审查
- **High**: 严重关注
- **Critical**: 明显恶意

## 开发

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_collector.py
pytest tests/test_continuer.py

# 查看覆盖率
pytest --cov=skill_guardian tests/
```

### 代码规范

本项目遵循华为 Java 编码规范（使用 `code-review-expert` 技能进行代码审查）。

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License
