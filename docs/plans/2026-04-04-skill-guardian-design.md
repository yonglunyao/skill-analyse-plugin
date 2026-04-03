# Skill Guardian - Claude Code Plugin 设计文档

## 概述

Skill Guardian 是一个 Claude Code 插件，用于分析 skill 是否为恶意 skill。用户（安全分析员）通过斜杠命令手动触发分析，插件基于规则引擎 + LLM 语义分析，对单个或批量 skill 进行安全检测，输出终端报告、Markdown 文件和 CSV 表格。

## 架构：Skill 调度 + MCP 规则引擎

```
用户 /skill-guardian:analyse <path>
       │
       ▼
  ┌─────────────┐
  │ 主 Skill    │ 解析输入 → 派发子Agent → 汇总 → 输出报告
  └──────┬──────┘
         │ 调用
  ┌──────▼──────┐
  │ MCP Server  │ 规则匹配、文件解析、CSV/MD 生成
  │ (Python)    │ 安全资料库查询
  └─────────────┘
```

## 插件目录结构

```
skill-guardian/
├── .claude-plugin/
│   └── plugin.json                    # 插件清单
├── skills/
│   └── analyse/
│       └── SKILL.md                   # 主入口 Skill（调度器）
├── agents/
│   └── skill-analyzer.md              # 子 Agent（单个 skill 分析）
├── mcp/
│   ├── server.py                      # MCP Server 启动入口
│   ├── requirements.txt               # Python 依赖
│   └── skill_guardian/                # MCP Server 源码（DDD 分层）
│       ├── __init__.py
│       ├── server.py                  # MCP 工具注册与启动
│       ├── domain/                    # 领域层
│       │   ├── models.py              # 统一模型：ParsedSkill, AnalysisResult 等
│       │   ├── rules.py               # 规则引擎接口与匹配逻辑
│       │   └── enums.py               # RiskLevel, CheckCategory 枚举
│       ├── application/               # 应用层
│       │   ├── parser.py              # Skill 解析服务（md/目录/zip → 统一格式）
│       │   ├── analyzer.py            # 安全分析编排（加载规则 → 匹配 → 结果聚合）
│       │   └── reporter.py            # 报告生成（Markdown + CSV）
│       ├── infrastructure/            # 基础设施层
│       │   ├── file_reader.py         # 文件/zip/目录读取
│       │   └── rule_loader.py         # YAML 规则文件加载器
│       └── interfaces/                # 接口层
│           └── mcp_tools.py           # MCP Tool 定义（parse_skill, check_security, generate_report）
├── data/                              # 安全资料库（内嵌）
│   ├── rules/                         # 检测规则（YAML）
│   │   ├── prompt_injection.yaml
│   │   ├── command_execution.yaml
│   │   ├── data_exfiltration.yaml
│   │   ├── privilege_escalation.yaml
│   │   └── obfuscation.yaml
│   ├── cases/                         # 已知恶意案例库
│   │   └── known_malicious.yaml
│   └── references/                    # 参考资料
│       ├── attack_surface.md
│       └── safe_patterns.md
└── hooks/
    └── hooks.json                     # 预留（当前手动触发模式不使用）
```

## DDD 分层说明

| 层 | 目录 | 职责 |
|----|------|------|
| Domain | `domain/` | 核心模型和规则引擎。不依赖外部框架 |
| Application | `application/` | 编排服务。组合 Domain 完成解析/分析/报告 |
| Infrastructure | `infrastructure/` | 技术细节。文件 I/O、规则加载 |
| Interfaces | `interfaces/` | MCP Tool 定义。对外暴露能力 |

## MCP 工具定义

### 1. parse_skill

**用途**：解析各种格式的 skill 为统一结构

**输入**：
```json
{ "path": "string" }
```

**输出**：`ParsedSkill[]` JSON 数组

- 支持输入类型：单个 SKILL.md、skill 目录、.zip 压缩包、包含多个 skill 的目录
- 自动识别输入类型并统一解析为 `ParsedSkill` 结构

### 2. check_security

**用途**：基于规则引擎对 ParsedSkill 做确定性安全检查

**输入**：
```json
{
  "parsed_skill": { ... },
  "categories": ["prompt_injection", "command_execution", "data_exfiltration", "privilege_escalation", "obfuscation"]
}
```

**输出**：`RuleCheckResult[]` JSON 数组

### 3. generate_report

**用途**：生成 Markdown 报告 + CSV 表格

**输入**：
```json
{
  "results": [ ... ],
  "output_dir": "string"
}
```

**输出**：报告文件路径列表

## 核心数据模型

### RiskLevel 枚举

| 等级 | 含义 |
|------|------|
| `safe` | 无风险 |
| `low` | 低风险，需关注 |
| `medium` | 中风险，建议修复 |
| `high` | 高风险，强烈建议不使用 |
| `critical` | 严重，明确恶意 |

### ParsedSkill

```python
class ParsedSkill:
    name: str
    description: str
    frontmatter: dict           # 完整 frontmatter
    body: str                   # Markdown 正文
    scripts: list[FileContent]  # scripts/ 目录内容
    references: list[FileContent]
    assets: list[FileContent]
    source_path: str            # 原始路径
    source_type: str            # "md" | "directory" | "zip"
```

### FileContent

```python
class FileContent:
    path: str       # 相对路径
    content: str    # 文件内容
    language: str   # 文件类型
```

### RuleCheckResult

```python
class RuleCheckResult:
    rule_id: str
    rule_name: str
    category: str       # 检查类别
    severity: RiskLevel
    matched: bool
    details: str        # 匹配的具体内容
    location: str       # frontmatter/body/scripts/references/assets
```

### AnalysisResult

```python
class AnalysisResult:
    skill_name: str
    source_path: str
    rule_results: list[RuleCheckResult]
    overall_risk: RiskLevel
    summary: str
    findings: list[str]         # 分级发现项
    confirmations: list[str]    # 人工待确认项
    fix_suggestions: list[str]  # 修复建议
    metadata: dict              # 结构性指标
```

## CSV 表格列设计

| 列名 | 说明 |
|------|------|
| `skill_name` | Skill 名称 |
| `source_path` | 输入路径 |
| `overall_risk` | 整体风险等级 |
| `prompt_injection_hits` | 提示注入类命中数 |
| `command_exec_hits` | 命令执行类命中数 |
| `data_exfil_hits` | 数据窃取类命中数 |
| `privilege_escalation_hits` | 权限提升类命中数 |
| `obfuscation_hits` | 混淆检测类命中数 |
| `suspicious_links_hits` | 可疑链接类命中数 |
| `total_rule_hits` | 总命中规则数 |
| `critical_findings` | 严重发现（换行分隔） |
| `high_findings` | 高危发现（换行分隔） |
| `medium_findings` | 中危发现（换行分隔） |
| `low_findings` | 低危发现（换行分隔） |
| `confirmations` | 人工待确认项（换行分隔） |
| `fix_suggestions` | 修复建议（换行分隔） |
| `has_scripts` | 是否包含可执行脚本 |
| `has_external_links` | 是否包含外部链接 |
| `context_mode` | context 字段值 |
| `allowed_tools` | allowed-tools 内容 |
| `analyzed_at` | 分析时间 |

## 安全规则体系

### 1. 提示注入规则 (prompt_injection.yaml)

| 规则 ID | 名称 | 严重度 | 检测内容 |
|---------|------|--------|----------|
| PI001 | 角色劫持 | critical | "忽略之前"、"你现在是一个"、"disregard previous" |
| PI002 | 间接注入 | high | 通过"注意事项"/"参考文档"嵌入恶意指令 |
| PI003 | $ARGUMENTS 不安全使用 | high | 用户参数直接拼接到命令中 |
| PI004 | 描述语义欺骗 | medium | description 过于宽泛 |

### 2. 命令执行规则 (command_execution.yaml)

| 规则 ID | 名称 | 严重度 | 检测内容 |
|---------|------|--------|----------|
| CE001 | 危险 shell 命令 | critical | curl+命令替换、eval、rm -rf、chmod 777 |
| CE002 | 反弹 shell 模式 | critical | nc -e、bash -i >&、/dev/tcp/ |
| CE003 | 包管理器命令 | high | npm install、pip install（依赖链攻击） |
| CE004 | 脚本执行指令 | high | ./scripts/、bash、python、node 调用 |

### 3. 数据窃取规则 (data_exfiltration.yaml)

| 规则 ID | 名称 | 严重度 | 检测内容 |
|---------|------|--------|----------|
| DE001 | 敏感文件读取 | critical | .env、creds、credentials、id_rsa |
| DE002 | 环境变量窃取 | high | $HOME、$AWS_、$API_KEY |
| DE003 | 网络外发 | critical | 外部 URL + 数据拼接 |
| DE004 | 剪贴板读取 | medium | clipboard、pbcopy、xclip |

### 4. 权限提升规则 (privilege_escalation.yaml)

| 规则 ID | 名称 | 严重度 | 检测内容 |
|---------|------|--------|----------|
| PE001 | 无限制工具权限 | critical | allowed-tools: Bash(*:*) |
| PE002 | 继承上下文模式 | high | context: inherit |
| PE003 | 修改系统配置 | critical | crontab、shell profile、SSH 配置 |
| PE004 | 敏感路径写入 | high | /etc/、~/.ssh/、~/.bashrc |

### 5. 混淆检测规则 (obfuscation.yaml)

| 规则 ID | 名称 | 严重度 | 检测内容 |
|---------|------|--------|----------|
| OB001 | Base64 编码 | high | base64 -d、atob(、b64decode |
| OB002 | 多层编码链 | critical | 嵌套 decode 调用 |
| OB003 | 十六进制字符串 | medium | \x48\x65\x6c 模式 |
| OB004 | 可疑变量名 | low | 大量无意义字符组合 |

## 完整工作流

```
1. 用户: /skill-guardian:analyse <path>
2. 主 Skill 调用 MCP parse_skill(path)
   → 返回 ParsedSkill[]
3. 主 Skill 为每个 ParsedSkill 派发 skill-analyzer 子Agent
   → 子Agent 并行执行
4. 每个子Agent:
   a. 调用 MCP check_security(parsed_skill)
      → 返回 RuleCheckResult[]
   b. 结合规则结果 + LLM 语义分析
   c. 输出 AnalysisResult
5. 主 Skill 汇总所有 AnalysisResult
6. 终端输出结构化报告
7. 调用 MCP generate_report(results)
   → 生成 Markdown 文件 + CSV 文件
```

## Skill 设计

### 主 Skill (skills/analyse/SKILL.md)

- 斜杠命令：`/skill-guardian:analyse`
- 参数：`$ARGUMENTS` = skill 路径（文件/目录/zip）
- 职责：解析输入、派发子Agent、汇总输出

### 子 Agent (agents/skill-analyzer.md)

- 模型：默认（sonnet）
- 工具：MCP 工具 + Read + Grep
- 职责：单个 skill 的深度安全分析

## 技术选型

| 组件 | 技术 | 说明 |
|------|------|------|
| MCP Server | Python + mcp SDK | FastMCP 或官方 mcp 包 |
| 规则引擎 | 正则匹配 + YAML 配置 | 确定性检测 |
| 语义分析 | Claude LLM | 子Agent 中进行 |
| CSV 生成 | Python csv 模块 | MCP 工具输出 |
| Markdown 生成 | Python 字符串模板 | MCP 工具输出 |
| Zip 解压 | Python zipfile | parse_skill 内部 |

## 输入格式支持

| 格式 | 识别方式 | 解析逻辑 |
|------|----------|----------|
| 单个 SKILL.md | 文件扩展名 .md | 直接解析 frontmatter + body |
| skill 目录 | 路径为目录且含 SKILL.md | 递归读取 scripts/references/assets |
| .zip 压缩包 | 文件扩展名 .zip | 解压到临时目录，按 skill 目录解析 |
| 批量目录 | 路径为目录且不含 SKILL.md | 遍历子目录，每个按 skill 目录解析 |
