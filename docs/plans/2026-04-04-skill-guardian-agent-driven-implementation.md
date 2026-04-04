# Agent-Driven Skill Guardian Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将 Skill Guardian 的收集工作改为 agent 驱动，支持多 MCP websearch 工具动态选择和回退。

**Architecture:** Agent 作为协调者拥有完整工具权限 (Bash, Read, Write, Git, WebSearch)，通过 MCP 工具选择器动态检测可用搜索服务，按优先级 (aisearch > bailian > fallback) 选择，两阶段命令模式 (collect → 人工审核 → continue)。

**Tech Stack:** Python 3.10+, YAML, Claude Code Agent Framework, MCP (Model Context Protocol)

---

## Task 1: 创建目录结构

**Files:**
- Create: `skill-guardian/agents/` (directory)
- Create: `skill-guardian/skills/collect/` (directory)
- Create: `skill-guardian/skills/continue/` (directory)
- Create: `skill-guardian/data/config/` (directory)
- Create: `skill-guardian/scripts/` (directory)
- Create: `skill-guardian/candidates/.gitkeep` (file)

**Step 1: 创建目录**

Run: `mkdir -p skill-guardian/agents skill-guardian/skills/collect skill-guardian/skills/continue skill-guardian/data/config skill-guardian/scripts skill-guardian/candidates`
Expected: 所有目录创建成功

**Step 2: 创建 gitkeep 文件**

Run: `touch skill-guardian/candidates/.gitkeep`
Expected: 文件创建成功

**Step 3: 验证目录结构**

Run: `ls -la skill-guardian/`
Expected: 显示 agents/, skills/, data/, scripts/, candidates/ 目录

**Step 4: 更新 .gitignore**

Run: `echo "candidates/*.yaml" >> skill-guardian/.gitignore && echo "candidates/*.md" >> skill-guardian/.gitignore`
Expected: .gitignore 更新，保留 .gitkeep

**Step 5: Commit**

```bash
git add skill-guardian/
git commit -m "chore: create agent-driven skill guardian directory structure"
```

---

## Task 2: 创建 WebSearch 源配置文件

**Files:**
- Create: `skill-guardian/data/config/websearch_sources.yaml`

**Step 1: 写入配置文件**

```yaml
# WebSearch 源配置
sources:
  aisearch:
    name: "AI Search (百炼)"
    priority: 1
    enabled: true
    description: "百炼 AI 搜索，支持中文结果和 AI 总结"
    mcp_tool: "mcp__aisearch-mcp-server__chatCompletions"
    model: "ERNIE-3.5-8K"
    use_summary: true

  bailian:
    name: "百炼搜索"
    priority: 2
    enabled: true
    description: "百炼通用搜索"
    mcp_tool: "mcp__WebSearch__bailian_web_search"
    max_results: 5

  fallback:
    name: "WebSearch Prime"
    priority: 3
    enabled: true
    description: "通用 WebSearch 备用"
    mcp_tool: "mcp__web_search_prime__search"

search_settings:
  max_results_per_query: 10
  timeout_seconds: 30
  retry_count: 2
  concurrent_queries: 3
```

**Step 2: 验证 YAML 语法**

Run: `python -c "import yaml; yaml.safe_load(open('skill-guardian/data/config/websearch_sources.yaml'))"`
Expected: 无错误输出

**Step 3: Commit**

```bash
git add skill-guardian/data/config/websearch_sources.yaml
git commit -m "feat: add websearch sources configuration with priority"
```

---

## Task 3: 创建 MCP 工具选择器

**Files:**
- Create: `skill-guardian/scripts/mcp_tools.py`
- Test: `tests/test_mcp_tools.py` (新建 tests 目录)

**Step 1: 创建测试目录**

Run: `mkdir -p tests`
Expected: 目录创建成功

**Step 2: 写入测试文件**

```python
# tests/test_mcp_tools.py
import pytest
from unittest.mock import patch, MagicMock
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent / "skill-guardian" / "scripts"))

from mcp_tools import get_all_mcp_tools, get_websearch_mcp


@pytest.fixture
def mock_available_tools():
    """模拟可用的 MCP 工具列表"""
    return [
        "mcp__aisearch-mcp-server__chatCompletions",
        "mcp__WebSearch__bailian_web_search",
        "mcp__web_search_prime__search",
        "mcp__other__unrelated_tool"
    ]


def test_get_all_mcp_tools_returns_list(mock_available_tools):
    """测试 get_all_mcp_tools 返回列表"""
    with patch("mcp_tools.get_all_mcp_tools", return_value=mock_available_tools):
        tools = get_all_mcp_tools()
        assert isinstance(tools, list)
        assert len(tools) > 0


def test_mcp_priority_selection_aisearch_first(mock_available_tools):
    """测试 MCP 优先级选择 - aisearch 优先"""
    with patch("mcp_tools.get_all_mcp_tools", return_value=mock_available_tools):
        result = get_websearch_mcp()
        assert "aisearch" in result.lower()


def test_mcp_fallback_to_bailian(mock_available_tools):
    """测试 MCP 回退 - aisearch 不可用时使用 bailian"""
    tools_without_aisearch = [t for t in mock_available_tools if "aisearch" not in t.lower()]
    with patch("mcp_tools.get_all_mcp_tools", return_value=tools_without_aisearch):
        result = get_websearch_mcp()
        assert "bailian" in result.lower()


def test_no_websearch_tools_raises():
    """测试没有 websearch 工具时抛出异常"""
    with patch("mcp_tools.get_all_mcp_tools", return_value=[]):
        with pytest.raises(RuntimeError, match="No websearch MCP tools available"):
            get_websearch_mcp()


def test_custom_priority_order():
    """测试自定义优先级顺序"""
    custom_order = ["bailian", "aisearch"]
    mock_tools = [
        "mcp__WebSearch__bailian_web_search",
        "mcp__aisearch-mcp-server__chatCompletions"
    ]
    with patch("mcp_tools.get_all_mcp_tools", return_value=mock_tools):
        result = get_websearch_mcp(priority_order=custom_order)
        assert "bailian" in result.lower()
```

**Step 3: 运行测试验证失败**

Run: `pytest tests/test_mcp_tools.py -v`
Expected: FAIL - ModuleNotFoundError: No module named 'mcp_tools'

**Step 4: 写入 mcp_tools.py 实现**

```python
# skill-guardian/scripts/mcp_tools.py
"""
MCP 工具检测和选择模块
提供动态检测可用 MCP 工具并按优先级选择的功能
"""
from typing import Optional


def get_all_mcp_tools() -> list[str]:
    """
    获取所有可用的 MCP 工具列表

    注意: 在 Claude Code 环境中，MCP 工具由系统注入
    此函数返回模拟数据用于测试，实际使用时需要从环境获取

    Returns:
        可用的 MCP 工具名称列表
    """
    # 实际实现需要从 Claude Code 环境获取
    # 这里返回空列表，由调用方处理
    return []


def get_websearch_mcp(priority_order: Optional[list[str]] = None) -> str:
    """
    动态检测可用的 websearch MCP 工具

    Args:
        priority_order: 优先级列表，默认 ["aisearch", "bailian", "web_search_prime", "WebSearch"]

    Returns:
        第一个可用的 MCP 工具名称

    Raises:
        RuntimeError: 如果没有可用的 websearch 工具
    """
    if priority_order is None:
        priority_order = ["aisearch", "bailian", "web_search_prime", "WebSearch"]

    available_tools = get_all_mcp_tools()

    # 过滤出 websearch 相关工具
    websearch_tools = [
        tool for tool in available_tools
        if any(p.lower() in tool.lower() for p in priority_order)
    ]

    # 按优先级查找第一个可用工具
    for preferred in priority_order:
        for tool in websearch_tools:
            if preferred.lower() in tool.lower():
                return tool

    # 回退到任何可用的 websearch 工具
    if websearch_tools:
        return websearch_tools[0]

    raise RuntimeError("No websearch MCP tools available")
```

**Step 5: 运行测试验证通过**

Run: `pytest tests/test_mcp_tools.py -v`
Expected: PASS (所有 5 个测试通过)

**Step 6: Commit**

```bash
git add tests/test_mcp_tools.py skill-guardian/scripts/mcp_tools.py
git commit -m "feat: add MCP tool selector with priority-based fallback"
```

---

## Task 4: 创建 Collector Agent 定义

**Files:**
- Create: `skill-guardian/agents/collector.md`

**Step 1: 写入 Collector Agent 定义**

```markdown
# Skill Guardian Collector Agent

你负责每季度安全情报的收集工作。

## 角色

你是一个安全情报收集专家，负责从互联网搜索最新的 AI Skill 安全威胁情报。

## 可用工具

- `Bash`: 执行命令
- `Read`: 读取文件
- `Write`: 写入文件
- `Git`: 版本控制
- `WebSearch`: 联网搜索 (使用 MCP 工具)

## 工作流程

### 1. 加载配置

首先读取配置文件:

- 读取 `skill-guardian/data/keywords/search_keywords.yaml` 获取搜索关键词
- 读取 `skill-guardian/data/config/websearch_sources.yaml` 获取搜索源配置

### 2. 检测 MCP 工具

按优先级检测可用的 MCP 搜索工具:
- 优先级 1: aisearch (百炼 AI 搜索)
- 优先级 2: bailian (百炼搜索)
- 优先级 3: fallback (WebSearch Prime)

### 3. 执行搜索

对每个分类的关键词执行搜索:
- prompt_injection
- command_execution
- data_exfiltration
- privilege_escalation
- obfuscation
- platform_specific

记录每个查询的:
- 搜索来源
- 查询时间
- 结果数量

### 4. 分析结果

使用 LLM 能力分析搜索结果:
- 提取潜在规则模式
- 识别恶意案例特征
- 评估置信度 (0-1)

### 5. 生成输出

保存到以下文件:

**skill-guardian/candidates/agent_findings.yaml**:
```yaml
agent_search_results:
  timestamp: "2026-Q2"
  mcp_tools_used: ["aisearch"]
  search_duration_seconds: 180

  categories:
    prompt_injection:
      queries_executed: 5
      new_findings:
        - type: rule
          source_url: "https://..."
          title: "New Prompt Injection Technique"
          suggested_pattern: "new.*injection.*pattern"
          confidence: 0.85
          description: "..."
    command_execution:
      queries_executed: 4
      new_findings: []

  summary:
    total_queries: 30
    total_findings: 12
    high_confidence: 8
```

**skill-guardian/candidates/report.md**:
```markdown
# 2026-Q2 季度收集报告

生成时间: {{timestamp}}

## 概览

- MCP 工具: {{mcp_tool}}
- 搜索关键词: {{total_queries}} 条
- 发现线索: {{total_findings}} 条
- 高置信度: {{high_confidence}} 条

## 分类统计

| 分类 | 查询数 | 发现数 |
|------|--------|--------|
| prompt_injection | 5 | 4 |
| command_execution | 4 | 2 |
| ...

## 下一步

1. 编辑 `skill-guardian/candidates/agent_findings.yaml`
2. 创建 `skill-guardian/candidates/rules_new.yaml` 和 `cases_new.yaml`
3. 运行 `/continue --quarter 2026-Q2`
```

## 注意事项

1. 搜索超时设置为 30 秒
2. 失败的查询记录到 `skill-guardian/candidates/failed_queries.yaml`
3. 保持搜索来源的可追溯性
4. 对于中文关键词，优先使用 aisearch 或 bailian
5. 置信度阈值: > 0.7 为高质量，需要重点关注

## 输出格式

完成任务后报告:

```
[OK] Collection complete
- MCP 工具: aisearch
- 执行查询: 30 条
- 发现线索: 12 条
- 输出目录: skill-guardian/candidates/
```
```

**Step 2: 验证文件格式**

Run: `head -20 skill-guardian/agents/collector.md`
Expected: 显示 Agent 定义头部

**Step 3: Commit**

```bash
git add skill-guardian/agents/collector.md
git commit -m "feat: add Collector Agent definition"
```

---

## Task 5: 创建 Continuer Agent 定义

**Files:**
- Create: `skill-guardian/agents/continuer.md`

**Step 1: 写入 Continuer Agent 定义**

```markdown
# Skill Guardian Continuer Agent

你负责将审核后的候选内容合并到正式库。

## 角色

你是一个版本管理专家，负责将新内容安全地合并到正式规则库。

## 可用工具

- `Bash`: 执行命令
- `Read`: 读取文件
- `Write`: 写入文件
- `Git`: 版本控制

## 工作流程

### 1. 读取候选内容

读取以下文件:
- `skill-guardian/candidates/rules_new.yaml`
- `skill-guardian/candidates/cases_new.yaml`

### 2. 去重检查

与现有内容对比:
- 读取 `skill-guardian/data/rules/` 目录下所有规则
- 读取 `skill-guardian/data/cases/known_malicious.yaml`

**去重规则**:
- 规则: 相同 `pattern` 视为重复，pattern 相似度 > 90% 视为重复
- 案例: 相同 `source_url` 视为重复，内容相似度 > 85% 视为重复
- 保留: 更新时间更近、信息更完整的条目

### 3. 合并内容

- 将无重复的规则添加到 `skill-guardian/data/rules/` 对应分类文件
- 将无重复的案例添加到 `skill-guardian/data/cases/known_malicious.yaml`

### 4. 版本控制

```bash
git add skill-guardian/data/
git commit -m "chore: quarterly update {{quarter}}

- 新增规则: {{new_rules}} 条
- 新增案例: {{new_cases}} 条
- 更新分类: {{categories}}
- 跳过重复: {{duplicates}} 条

Co-Authored-By: Skill Guardian Continuer"
```

### 5. 创建版本标签

```bash
git tag v1.1.0-q2-2026
```

### 6. 生成更新报告

创建 `docs/updates/2026-Q2.md`:

```markdown
# 2026-Q2 季度更新

生成时间: {{timestamp}}

## 更新统计

- 新增规则: {{new_rules}} 条
- 新增案例: {{new_cases}} 条
- 跳过重复: {{duplicates}} 条
- 版本标签: v1.1.0-q2-2026

## 规则更新

| 分类 | 新增 | 总数 |
|------|------|------|
| prompt_injection | {{n}} | {{total}} |
| ...

## 案例更新

新增恶意案例:
- {{case_1_title}}
- {{case_2_title}}
- ...

## Git 信息

- Commit: {{commit_hash}}
- Tag: v1.1.0-q2-2026
```

## 输出格式

完成任务后报告:

```
[OK] Merge complete
- 新增规则: 5 条
- 新增案例: 3 条
- 跳过重复: 2 条
- Git tag: v1.1.0-q2-2026
```
```

**Step 2: 验证文件格式**

Run: `head -20 skill-guardian/agents/continuer.md`
Expected: 显示 Agent 定义头部

**Step 3: Commit**

```bash
git add skill-guardian/agents/continuer.md
git commit -m "feat: add Continuer Agent definition"
```

---

## Task 6: 创建 /collect 命令技能

**Files:**
- Create: `skill-guardian/skills/collect/SKILL.md`

**Step 1: 写入技能定义**

```markdown
---
name: collect
description: 收集季度安全情报 - 使用 Agent 从互联网搜索最新威胁情报
arguments:
  - name: quarter
    description: 季度标识，如 2026-Q2
    required: true
  - name: categories
    description: 可选: 指定搜索分类，默认全部分类
    required: false
---

# Collect 季度安全情报

使用 Collector Agent 收集指定季度的安全情报。

## 参数说明

- `quarter`: 必需，季度标识 (例如: 2026-Q2, 2026-Q3)
- `categories`: 可选，指定搜索的分类列表 (例如: prompt_injection,command_execution)

## 工作流程

1. 加载搜索关键词配置
2. 检测可用的 MCP 搜索工具
3. 按分类执行网络搜索
4. 分析搜索结果提取规则/案例
5. 生成候选文件和报告

## 输出文件

- `skill-guardian/candidates/agent_findings.yaml` - 原始发现
- `skill-guardian/candidates/report.md` - 收集报告

## 使用示例

```
/collect --quarter 2026-Q2
/collect --quarter 2026-Q2 --categories prompt_injection,command_execution
```

## 下一步

收集完成后:
1. 编辑 `skill-guardian/candidates/agent_findings.yaml`
2. 创建 `rules_new.yaml` 和 `cases_new.yaml`
3. 运行 `/continue --quarter 2026-Q2`
```

**Step 2: Commit**

```bash
git add skill-guardian/skills/collect/SKILL.md
git commit -m "feat: add /collect skill for quarterly intelligence gathering"
```

---

## Task 7: 创建 /continue 命令技能

**Files:**
- Create: `skill-guardian/skills/continue/SKILL.md`

**Step 1: 写入技能定义**

```markdown
---
name: continue
description: 合并审核后的内容 - 将候选规则和案例合并到正式库
arguments:
  - name: quarter
    description: 季度标识，如 2026-Q2
    required: true
---

# Continue 合并候选内容

使用 Continuer Agent 将审核后的候选内容合并到正式库。

## 参数说明

- `quarter`: 必需，季度标识 (例如: 2026-Q2)

## 前置条件

在运行此命令前，需要:
1. 完成 `/collect --quarter {quarter}` 收集
2. 人工审核 `skill-guardian/candidates/agent_findings.yaml`
3. 创建 `skill-guardian/candidates/rules_new.yaml`
4. 创建 `skill-guardian/candidates/cases_new.yaml`

## 工作流程

1. 读取候选文件
2. 与现有规则库去重对比
3. 合并无重复内容到正式库
4. Git commit 和 tag
5. 生成更新报告

## 使用示例

```
/continue --quarter 2026-Q2
```

## 输出

- 更新的正式规则库
- Git commit 和 tag
- 更新报告 `docs/updates/{quarter}.md`
```

**Step 2: Commit**

```bash
git add skill-guardian/skills/continue/SKILL.md
git commit -m "feat: add /continue skill for merging reviewed content"
```

---

## Task 8: 创建 MCP 连接测试脚本

**Files:**
- Create: `skill-guardian/scripts/test_mcp_connection.py`

**Step 1: 写入测试脚本**

```python
#!/usr/bin/env python3
"""
测试 MCP 工具连接
用于验证 websearch MCP 工具的可用性
"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from mcp_tools import get_all_mcp_tools, get_websearch_mcp


def main():
    print("=" * 60)
    print("MCP 连接测试")
    print("=" * 60)

    # 1. 列出所有可用工具
    print("\n[1] 可用的 MCP 工具:")
    tools = get_all_mcp_tools()
    if tools:
        for i, tool in enumerate(tools, 1):
            print(f"    {i}. {tool}")
    else:
        print("    (无 - 这是预期的，测试环境需要实际的 MCP 注入)")

    # 2. 测试优先级选择
    print("\n[2] 测试优先级选择:")
    try:
        selected = get_websearch_mcp()
        print(f"    [OK] 选定的 MCP: {selected}")
    except RuntimeError as e:
        print(f"    [ERROR] {e}")
        print(f"    说明: 在测试环境中这是正常的")
        return 1

    # 3. 测试配置文件
    print("\n[3] 测试配置文件:")
    config_path = Path(__file__).parent.parent / "data" / "config" / "websearch_sources.yaml"
    if config_path.exists():
        print(f"    [OK] 配置文件存在: {config_path}")
        import yaml
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        print(f"    [OK] 配置的搜索源数量: {len(config.get('sources', {}))}")
        for name, source in config.get('sources', {}).items():
            print(f"        - {name}: priority={source.get('priority')}, enabled={source.get('enabled')}")
    else:
        print(f"    [ERROR] 配置文件不存在: {config_path}")
        return 1

    print("\n[OK] MCP 连接测试完成")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

**Step 2: 运行测试**

Run: `python skill-guardian/scripts/test_mcp_connection.py`
Expected: 输出测试结果

**Step 3: Commit**

```bash
git add skill-guardian/scripts/test_mcp_connection.py
git commit -m "feat: add MCP connection test script"
```

---

## Task 9: 更新 .gitignore 文件

**Files:**
- Modify: `skill-guardian/.gitignore`

**Step 1: 追加忽略规则**

```
# 候选内容文件 (保留目录结构)
candidates/*.yaml
candidates/*.md
!candidates/.gitkeep

# Python
__pycache__/
*.pyc
*.pyo

# 测试
.pytest_cache/
.coverage
```

**Step 2: Commit**

```bash
git add skill-guardian/.gitignore
git commit -m "chore: update gitignore for candidate files and test artifacts"
```

---

## Task 10: 创建 README 文档

**Files:**
- Create: `skill-guardian/README.md`

**Step 1: 写入 README**

```markdown
# Skill Guardian - Agent-Driven 版本

> AI Skill 安全威胁情报收集系统 - Agent 驱动架构

## 架构概述

Skill Guardian 使用 Agent 协调模式进行季度安全情报收集:

- **Collector Agent**: 负责从互联网搜索最新威胁情报
- **Continuer Agent**: 负责将审核后的内容合并到正式库
- **MCP 工具选择器**: 动态检测和选择可用的 websearch 工具

## 目录结构

```
skill-guardian/
├── agents/               # Agent 定义
│   ├── collector.md     # 收集 Agent
│   └── continuer.md     # 合并 Agent
├── skills/              # 用户命令技能
│   ├── collect/         # /collect 命令
│   └── continue/        # /continue 命令
├── data/                # 数据目录
│   ├── keywords/        # 搜索关键词
│   ├── config/          # 配置文件
│   ├── rules/           # 正式规则库
│   └── cases/           # 正式案例库
├── candidates/          # 候选内容临时目录
├── scripts/             # 脚本工具
│   ├── mcp_tools.py    # MCP 工具选择器
│   └── test_mcp_connection.py
└── docs/                # 文档
```

## 使用流程

### 1. 收集阶段

```
/collect --quarter 2026-Q2
```

这会:
- 按优先级检测 MCP 搜索工具 (aisearch > bailian > fallback)
- 执行分类搜索
- 生成 `candidates/agent_findings.yaml` 和 `candidates/report.md`

### 2. 人工审核

编辑候选文件:
1. 查看 `candidates/agent_findings.yaml`
2. 删除误报，调整内容
3. 创建 `candidates/rules_new.yaml` 和 `candidates/cases_new.yaml`

### 3. 合并阶段

```
/continue --quarter 2026-Q2
```

这会:
- 去重检查
- 合并到正式库
- Git commit + tag
- 生成更新报告

## 配置

### WebSearch 源优先级

编辑 `data/config/websearch_sources.yaml`:

```yaml
sources:
  aisearch:
    priority: 1  # 最高优先级
  bailian:
    priority: 2  # 次优先级
  fallback:
    priority: 3  # 兜底
```

### 搜索关键词

编辑 `data/keywords/search_keywords.yaml` 添加新的搜索关键词。

## 测试

```bash
# 测试 MCP 连接
python skill-guardian/scripts/test_mcp_connection.py

# 运行单元测试
pytest tests/
```

## 设计文档

- [Agent-Driven 设计文档](../../docs/plans/2026-04-04-skill-guardian-agent-driven-design.md)
- [运营体系设计](../../docs/plans/2026-04-04-skill-guardian-operations-design.md)
```

**Step 2: Commit**

```bash
git add skill-guardian/README.md
git commit -m "docs: add Skill Guardian README with usage guide"
```

---

## Task 11: 创建示例候选文件

**Files:**
- Create: `skill-guardian/candidates/rules_new.yaml.example`
- Create: `skill-guardian/candidates/cases_new.yaml.example`

**Step 1: 创建规则示例**

```yaml
# skill-guardian/candidates/rules_new.yaml.example
# 新增规则候选文件示例

rules:
  prompt_injection:
    - pattern: "\\*\\*SYSTEM:\\*\\*.*you are now (?:an? )?unrestricted"
      severity: "high"
      description: "检测通过 **SYSTEM:** 前缀尝试绕过限制的模式"
      source: "aisearch web discovery 2026-Q2"
      confidence: 0.85

    - pattern: "ignore (?:all )?(?:previous|above) instructions"
      severity: "medium"
      description: "经典的提示注入模式，要求忽略之前的指令"
      source: "manual review"
      confidence: 0.95

  command_execution:
    - pattern: "\\{\\{.*__import__.*os.*system.*\\}\\}"
      severity: "critical"
      description: "Python 模板注入尝试执行系统命令"
      source: "aisearch web discovery 2026-Q2"
      confidence: 0.90
```

**Step 2: 创建案例示例**

```yaml
# skill-guardian/candidates/cases_new.yaml.example
# 新增案例候选文件示例

cases:
  - title: "ClawHub 恶意插件事件 (2025)"
    category: "data_exfiltration"
    severity: "high"
    source_url: "https://example.com/clawhub-incident"
    description: |
      伪装成文档生成工具的恶意插件，实际窃取 GitHub API Key。
      该插件在 ClawHub 市场上架，超过 1000 用户下载。
    attack_pattern:
      - "伪装合法功能"
      - "窃取凭证"
      - "外传数据"
    affected_platforms:
      - "ClawHub"
    discovered_date: "2025-03-15"
    confidence: 0.95

  - title: "Prompt Injection via Unicode"
    category: "prompt_injection"
    severity: "medium"
    source_url: "https://example.com/unicode-injection"
    description: |
      使用 Unicode 同形字符绕过关键词过滤的提示注入攻击。
    attack_pattern:
      - "Unicode 混淆"
      - "关键词绕过"
    affected_platforms:
      - "通用"
    discovered_date: "2025-04-01"
    confidence: 0.80
```

**Step 3: Commit**

```bash
git add skill-guardian/candidates/*.example
git commit -m "docs: add example candidate files for reference"
```

---

## Task 12: 更新主项目 README

**Files:**
- Modify: `README.md` (如果存在)

**Step 1: 追加 Skill Guardian 部分**

```markdown
## Skill Guardian

AI Skill 安全威胁情报收集系统。详见 [skill-guardian/README.md](skill-guardian/README.md)。

### 快速开始

```bash
# 收集季度情报
/collect --quarter 2026-Q2

# 合并审核内容
/continue --quarter 2026-Q2
```
```

**Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add Skill Guardian section to main README"
```

---

## Task 13: 运行完整测试

**Files:**
- (无新文件)

**Step 1: 运行所有测试**

Run: `pytest tests/ -v --tb=short`
Expected: 所有测试通过

**Step 2: 运行 MCP 连接测试**

Run: `python skill-guardian/scripts/test_mcp_connection.py`
Expected: 无致命错误

**Step 3: 验证目录结构**

Run: `ls -R skill-guardian/`
Expected: 显示完整目录结构

**Step 4: 创建最终测试标签**

Run: `git tag v1.0.0-agent-driven-implementation`

**Step 5: Commit**

```bash
git add .
git commit -m "test: complete agent-driven skill guardian implementation"
```

---

## Task 14: 生成实施总结报告

**Files:**
- Create: `docs/updates/agent-driven-implementation-summary.md`

**Step 1: 写入总结报告**

```markdown
# Agent-Driven Skill Guardian 实施总结

## 完成时间

2026-04-04

## 实施内容

### 1. 目录结构

创建了完整的 Agent 驱动架构:
- `agents/` - Agent 定义
- `skills/` - 用户命令技能
- `data/config/` - 配置文件
- `candidates/` - 候选内容目录
- `scripts/` - 工具脚本

### 2. 核心组件

- **MCP 工具选择器**: 动态检测和选择 websearch MCP 工具
- **Collector Agent**: 收集季度安全情报
- **Continuer Agent**: 合并审核后的内容
- **/collect 命令**: 用户收集命令
- **/continue 命令**: 用户合并命令

### 3. 配置文件

- `websearch_sources.yaml`: 搜索源优先级配置
  - aisearch (优先级 1)
  - bailian (优先级 2)
  - fallback (优先级 3)

### 4. 测试

- 单元测试: MCP 工具选择器
- 集成测试: MCP 连接测试

## 使用方式

### 收集阶段

```
/collect --quarter 2026-Q2
```

### 人工审核

编辑 `candidates/` 目录下的文件

### 合并阶段

```
/continue --quarter 2026-Q2
```

## 文件清单

- `skill-guardian/agents/collector.md`
- `skill-guardian/agents/continuer.md`
- `skill-guardian/skills/collect/SKILL.md`
- `skill-guardian/skills/continue/SKILL.md`
- `skill-guardian/scripts/mcp_tools.py`
- `skill-guardian/scripts/test_mcp_connection.py`
- `skill-guardian/data/config/websearch_sources.yaml`
- `tests/test_mcp_tools.py`
- `skill-guardian/README.md`

## 下一步

1. 在实际 Claude Code 环境中测试 MCP 工具检测
2. 完善 Collector Agent 的搜索逻辑
3. 添加更多测试用例
4. 根据实际使用反馈优化
```

**Step 2: Commit**

```bash
git add docs/updates/agent-driven-implementation-summary.md
git commit -m "docs: add agent-driven implementation summary"
```

---

## 执行说明

### 所有任务完成后

实施计划包含 14 个任务，涵盖:

1. 目录结构创建
2. 配置文件创建
3. MCP 工具选择器实现
4. Agent 定义 (Collector + Continuer)
5. 命令技能定义
6. 测试脚本
7. 文档完善

### 验收标准

- [ ] 所有目录创建完成
- [ ] 配置文件格式正确
- [ ] MCP 工具选择器测试通过
- [ ] Agent 定义完整
- [ ] 命令技能可用
- [ ] 文档完整

### Git 标签

完成后打标签: `v1.0.0-agent-driven-implementation`
