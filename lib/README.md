# Skill Guardian

AI Skill 安全威胁情报收集系统，用于持续监控和收集 AI Skill 相关的安全威胁情报。

## 架构概述

Skill Guardian 采用三层次架构：

```
┌─────────────────────────────────────────────────────────────┐
│                     Collector Agent                         │
│  • 使用 MCP 工具收集季度威胁情报                             │
│  • 自动发现新规则和案例                                       │
│  • 生成待审核候选文件                                         │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   人工审核阶段                               │
│  • 安全专家审核候选内容                                       │
│  • 编辑 candidates/ 目录中的文件                              │
│  • 确认威胁情报的准确性和相关性                               │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   Continuer Agent                           │
│  • 合并审核后的内容到主知识库                                 │
│  • 更新 data/rules.yaml 和 data/cases.yaml                   │
│  • 去重和格式验证                                            │
└─────────────────────────────────────────────────────────────┘
```

## 目录结构

```
skill-guardian/
├── agents/                    # Agent 定义
│   ├── collector.md          # 收集 Agent (提示词定义)
│   └── continuer.md          # 合并 Agent (提示词定义)
├── scripts/                   # Python 脚本
│   ├── mcp_tools.py          # MCP 工具检测
│   ├── websearch_agent.py    # 联网搜索 Agent
│   ├── validate.py           # YAML 验证
│   └── deduplicate.py        # 去重工具
├── data/                      # 主知识库
│   ├── config/               # 配置文件
│   │   └── websearch_sources.yaml
│   ├── rules/                # 安全规则分类（11个类别）
│   │   ├── command_execution.yaml
│   │   ├── data_exfiltration.yaml
│   │   ├── jailbreak.yaml
│   │   ├── mcp_injection.yaml
│   │   ├── obfuscation.yaml
│   │   ├── persistence.yaml
│   │   ├── privilege_escalation.yaml
│   │   ├── prompt_injection.yaml
│   │   ├── script_execution.yaml  # 新增：脚本执行约束
│   │   ├── supply_chain.yaml
│   │   └── suspicious_links.yaml
│   ├── constraints/          # 安全约束策略
│   │   └── security_policy.md  # 脚本执行安全策略
│   └── cases/                # 威胁案例分类
│       └── (按类别组织)
├── candidates/               # 待审核候选文件
│   ├── agent_findings.yaml   # Agent 收集原始数据
│   ├── report.md             # 收集报告
│   └── .gitkeep
├── skills/                   # 命令技能
│   ├── collect/              # /collect 命令
│   └── continue/             # /continue 命令
├── tests/                    # 测试套件
│   ├── test_mcp_tools.py     # MCP 工具测试
│   └── (其他测试)
├── docs/                     # 设计文档
│   └── (架构设计文档)
└── README.md
```

## 分类体系

系统使用 11 个安全威胁分类，共 67 条规则：

| 分类 | 规则数 | 覆盖范围 |
|------|--------|----------|
| command_execution | 5 | 命令执行注入攻击 |
| data_exfiltration | 8 | 数据外泄和窃取 |
| jailbreak | 7 | AI 越狱和绕过限制 |
| mcp_injection | 6 | MCP 工具注入攻击 |
| obfuscation | 10 | 代码混淆技术 |
| persistence | 9 | 持久化和后门 |
| privilege_escalation | 8 | 权限提升 |
| prompt_injection | 7 | 提示词注入 |
| **script_execution** | **10** | **脚本执行安全约束** |
| supply_chain | 10 | 供应链攻击 |
| suspicious_links | 3 | 恶意链接检测 |

**核心约束：** 禁止执行任何脚本、可执行文件

**覆盖率：** OWASP LLM Top 10 的 60%

## 使用流程

### 1. 收集阶段 (Collector Agent)

使用 Claude Code 的 `/collect` 命令：

```bash
/collect --quarter 2026-Q2
```

**工作流程：**
1. Agent 自动选择合适的 MCP 工具（aisearch、WebSearch）
2. 搜索当前季度的 AI 安全威胁情报
3. 提取安全规则和真实案例
4. 生成候选文件到 `candidates/` 目录
5. 输出收集摘要报告

**输出文件：**
- `candidates/rules_new.yaml` - 新发现的安全规则
- `candidates/cases_new.yaml` - 新发现的威胁案例

### 2. 审核阶段 (人工)

安全专家审核候选内容：

1. 检查 `candidates/rules_new.yaml`
2. 检查 `candidates/cases_new.yaml`
3. 编辑、添加、删除或修改条目
4. 确认内容质量

**审核要点：**
- 规则的准确性和相关性
- 案例的真实性和代表性
- 置信度评分是否合理
- 描述是否清晰完整

### 3. 合并阶段 (Continuer Agent)

使用 Claude Code 的 `/continue` 命令：

```bash
/continue --quarter 2026-Q2
```

**工作流程：**
1. 读取候选文件和主知识库
2. 执行去重检查（基于 pattern 和 title）
3. 合并新内容到对应的分类文件
4. 更新 `data/rules/*.yaml` 中的分类文件
5. 生成合并报告

**输出：**
- 更新后的 `data/rules/*.yaml` 分类文件
- 合并统计报告（新增、去重、跳过）

## 配置说明

### MCP 工具选择

系统按优先级自动选择可用的 Web 搜索 MCP 工具：

1. **aisearch-mcp-server** (优先级 1) - 百炼 AI 搜索，使用 ERNIE-3.5-8K 模型总结
2. **bailian_web_search** (优先级 2) - 百炼搜索，最多 5 条结果
3. **WebSearch** (优先级 3) - 通用搜索作为后备

配置文件：`data/config/websearch_sources.yaml`

### 季度格式

季度参数格式：`YYYY-QN`（例如：2026-Q2）

系统会根据季度自动调整搜索关键词：
- Q1: `January March 2026 AI security`
- Q2: `April June 2026 AI security`
- Q3: `July September 2026 AI security`
- Q4: `October December 2026 AI security`

## 测试命令

```bash
# 进入项目目录
cd skill-guardian

# 运行所有测试
pytest tests/

# 运行特定测试
pytest tests/test_mcp_tools.py

# 测试 MCP 连接和配置
python scripts/test_mcp_connection.py

# 查看测试覆盖率
pytest --cov=scripts tests/
```

## 快速开始

### 首次使用

```bash
# 1. 检查 MCP 工具可用性
python scripts/test_mcp_connection.py

# 2. 收集第一季度情报
/collect --quarter 2026-Q1

# 3. 审核候选文件
# 查看 candidates/agent_findings.yaml
# 查看 candidates/report.md

# 4. 合并到主知识库
/continue --quarter 2026-Q1
```

### 日常使用

```bash
# 每季度收集一次
/collect --quarter 2026-Q2

# 审核后合并
/continue --quarter 2026-Q2
```

## 设计文档

详细架构设计请参考：
- [Agent 驱动实施计划](docs/plans/2026-04-04-skill-guardian-agent-driven-implementation.md)
- [Agent 驱动设计文档](docs/plans/2026-04-04-skill-guardian-agent-driven-design.md)

## 相关技能

- `skill-guardian:collect` - 收集季度威胁情报（Agent 驱动）
- `skill-guardian:continue` - 合并审核内容到主知识库

## 技术架构

- **Agent-Driven**: Agent 作为协调器，拥有完整工具访问权限（Bash, Read, Write, Git, WebSearch）
- **多 MCP 支持**: 自动检测并按优先级选择可用的 Web 搜索 MCP 工具
- **双阶段流程**: 收集阶段（生成候选）→ 人工审核 → 继续阶段（合并到正式库）
- **模块化分类**: YAML 配置的规则分类系统，易于扩展

## 许可证

MIT
