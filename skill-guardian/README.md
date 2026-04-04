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
├── agents/                    # Agent 实现
│   ├── collector_agent.py     # 情报收集 Agent
│   └── continuer_agent.py     # 内容合并 Agent
├── mcp/                       # MCP 工具选择器
│   ├── selector.py           # 工具选择逻辑
│   └── wrappers/             # MCP 工具包装器
├── data/                      # 主知识库
│   ├── rules.yaml            # 安全规则（已审核）
│   └── cases.yaml            # 威胁案例（已审核）
├── candidates/               # 待审核候选文件
│   ├── rules_new.yaml        # 新规则候选
│   ├── cases_new.yaml        # 新案例候选
│   └── .gitkeep              # 保留目录
├── scripts/                  # 辅助脚本
│   ├── validate.py           # YAML 验证
│   └── deduplicate.py        # 去重工具
├── tests/                    # 测试套件
│   ├── test_collector.py     # 收集器测试
│   └── test_continuer.py     # 合并器测试
└── docs/                     # 设计文档
    └── architecture.md       # 详细架构设计
```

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
3. 合并新内容到主知识库
4. 更新 `data/rules.yaml` 和 `data/cases.yaml`
5. 生成合并报告

**输出：**
- 更新后的主知识库文件
- 合并统计报告（新增、去重、跳过）

## 配置说明

### MCP 工具选择

系统自动选择最佳 MCP 工具：

| 场景 | 首选工具 | 备选工具 |
|------|----------|----------|
| 实时威胁搜索 | aisearch-mcp-server | WebSearch |
| 历史情报查询 | WebSearch | aisearch-mcp-server |
| 中文内容搜索 | bailian_web_search | WebSearch |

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
pytest tests/test_collector.py
pytest tests/test_continuer.py

# 查看测试覆盖率
pytest --cov=agents tests/
```

## 快速开始

### 首次使用

```bash
# 1. 安装依赖
pip install -r mcp/requirements.txt

# 2. 收集第一季度情报
/collect --quarter 2026-Q1

# 3. 审核候选文件
# 编辑 candidates/rules_new.yaml
# 编辑 candidates/cases_new.yaml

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
- [架构设计文档](docs/architecture.md)
- [MCP 工具选择策略](docs/mcp-selection.md)

## 相关技能

- `skill-guardian:analyse` - 分析单个 Skill 的安全风险
- `skill-guardian:collect` - 收集季度威胁情报
- `skill-guardian:continue` - 合并审核内容

## 许可证

MIT
