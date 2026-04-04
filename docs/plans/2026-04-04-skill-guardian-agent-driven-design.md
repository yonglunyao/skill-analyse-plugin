# Skill Guardian Agent-Driven Collection Design

> **设计日期**: 2026-04-04
> **目标**: 将 Skill Guardian 的收集工作改为 agent 驱动的整套工作流，支持联网查询

---

## 一、设计概述

### 1.1 核心目标

1. **Agent 协调**: Agent 作为整个工作流的核心协调者，拥有完整工具访问权限
2. **多 MCP 支持**: 动态检测和选择可用的 websearch MCP 工具，支持优先级和回退
3. **两阶段命令**: collect 收集 → 人工审核 → continue 合并
4. **LLM 语义分析**: 使用大模型分析搜索结果，自动提取潜在规则/案例

### 1.2 技术选型

| 维度 | 选择 |
|------|------|
| 协调模式 | Agent 协调（Agent 拥有完整工具权限） |
| 搜索优先级 | aisearch(1) > bailian(2) > fallback(3) |
| 内容提取 | LLM 语义分析 + 人工审核 |
| 配置管理 | YAML (websearch_sources.yaml) |
| MCP 检测 | 动态运行时检测 |

---

## 二、架构设计

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         Agent 驱动工作流                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   用户命令: /collect --quarter 2026-Q2                                   │
│                    │                                                     │
│                    ▼                                                     │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                    Collector Agent                             │  │
│   │                                                                 │  │
│   │   工具权限: Bash, Read, Write, Git, WebSearch                   │  │
│   │                                                                 │  │
│   │   工作流程:                                                      │  │
│   │   1. 加载 search_keywords.yaml (6类,30+关键词)                  │  │
│   │   2. 检测 MCP 工具可用性                                        │  │
│   │   3. 按优先级选择搜索源: aisearch → bailian → fallback          │  │
│   │   4. 并发搜索所有分类                                           │  │
│   │   5. LLM 语义分析提取规则/案例                                  │  │
│   │   6. 生成 candidates/ 目录                                      │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                    │                                                     │
│                    ▼                                                     │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                    MCP 可用性检测                                │  │
│   │                                                                 │  │
│   │   优先级 1: aisearch (百炼 AI 搜索)                             │  │
│   │   └─ mcp__aisearch-mcp-server__chatCompletions                  │  │
│   │                                                                 │  │
│   │   优先级 2: bailian (百炼搜索)                                  │  │
│   │   └─ mcp__WebSearch__bailian_web_search                         │  │
│   │                                                                 │  │
│   │   优先级 3: fallback (WebSearch Prime)                          │  │
│   │   └─ mcp__web_search_prime__search                              │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                    │                                                     │
│                    ▼                                                     │
│   输出: candidates/                                                     │
│         ├─ agent_findings.yaml (原始发现)                               │
│         └─ report.md (收集报告)                                          │
│                    │                                                     │
│                    ▼                                                     │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                     人工审核                                     │  │
│   │                                                                 │  │
│   │   1. 编辑 candidates/agent_findings.yaml                         │  │
│   │   2. 删除误报，调整内容                                          │  │
│   │   3. 创建 rules_new.yaml, cases_new.yaml                         │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                    │                                                     │
│                    ▼                                                     │
│   用户命令: /continue --quarter 2026-Q2                                  │
│                    │                                                     │
│                    ▼                                                     │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                    Continuer Agent                             │  │
│   │                                                                 │  │
│   │   工具权限: Bash, Read, Write, Git                               │  │
│   │                                                                 │  │
│   │   工作流程:                                                      │  │
│   │   1. 读取 candidates/rules_new.yaml, cases_new.yaml             │  │
│   │   2. 与 data/rules/, data/cases/ 去重对比                       │  │
│   │   3. 合并无重复内容到正式库                                      │  │
│   │   4. Git commit + tag                                           │  │
│   │   5. 生成更新报告                                                │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 三、组件设计

### 3.1 MCP 工具选择器

**文件**: `skill-guardian/scripts/mcp_tools.py`

```python
from typing import Optional

def get_all_mcp_tools() -> list[str]:
    """获取所有可用的 MCP 工具列表"""
    # 从 Claude Code 环境检测
    return [
        "mcp__aisearch-mcp-server__chatCompletions",
        "mcp__WebSearch__bailian_web_search",
        "mcp__web_search_prime__search",
        # ...
    ]

def get_websearch_mcp(priority_order: list[str] = None) -> str:
    """
    动态检测可用的 websearch MCP 工具

    Args:
        priority_order: 优先级列表，默认 ["aisearch", "bailian", "web_search_prime"]

    Returns:
        第一个可用的 MCP 工具名称

    Raises:
        RuntimeError: 如果没有可用的 websearch 工具
    """
    if priority_order is None:
        priority_order = ["aisearch", "bailian", "web_search_prime", "WebSearch"]

    available_tools = get_all_mcp_tools()
    websearch_tools = [t for t in available_tools if any(p in t for p in priority_order)]

    for preferred in priority_order:
        for tool in websearch_tools:
            if preferred.lower() in tool.lower():
                return tool

    if websearch_tools:
        return websearch_tools[0]

    raise RuntimeError("No websearch MCP tools available")
```

### 3.2 WebSearch 源配置

**文件**: `skill-guardian/data/config/websearch_sources.yaml`

```yaml
# WebSearch 源配置
sources:
  aisearch:
    name: "AI Search (百炼)"
    priority: 1
    enabled: true
    description: "百炼 AI 搜索，支持中文结果和 AI 总结"
    mcp_tool: "mcp__aisearch-mcp-server__chatCompletions"
    model: "ERNIE-3.5-8K"  # 用于总结的模型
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

### 3.3 Agent 定义

#### Collector Agent

**文件**: `skill-guardian/agents/collector.md`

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
- `WebSearch`: 联网搜索 (会自动选择最佳 MCP 工具)

## 工作流程

1. **加载配置**
   - 读取 `data/keywords/search_keywords.yaml` 获取搜索关键词
   - 读取 `data/config/websearch_sources.yaml` 获取搜索源优先级

2. **检测 MCP 工具**
   - 尝试按优先级检测: aisearch → bailian → fallback
   - 使用第一个可用的 MCP 工具

3. **执行搜索**
   - 对每个分类的关键词执行搜索
   - 记录搜索来源、时间、结果数量

4. **分析结果**
   - 使用 LLM 分析搜索结果
   - 提取潜在规则模式
   - 识别恶意案例特征
   - 评估置信度

5. **生成输出**
   - 保存到 `candidates/agent_findings.yaml`
   - 生成 `candidates/report.md` 收集报告

## 输出格式

### agent_findings.yaml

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

### report.md

```markdown
# 2026-Q2 季度收集报告

## 概览

- MCP 工具: aisearch (百炼 AI 搜索)
- 搜索关键词: 30 条
- 发现线索: 12 条
- 高置信度: 8 条

## 分类统计

| 分类 | 查询数 | 发现数 |
|------|--------|--------|
| prompt_injection | 5 | 4 |
| command_execution | 4 | 2 |
| ...

## 下一步

1. 编辑 `candidates/agent_findings.yaml`
2. 创建 `candidates/rules_new.yaml` 和 `cases_new.yaml`
3. 运行 `/continue --quarter 2026-Q2`
```

## 注意事项

- 搜索超时设置为 30 秒
- 失败的查询记录到 `candidates/failed_queries.yaml`
- 保持搜索来源的可追溯性
```

#### Continuer Agent

**文件**: `skill-guardian/agents/continuer.md`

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

1. **读取候选内容**
   - 读取 `candidates/rules_new.yaml`
   - 读取 `candidates/cases_new.yaml`

2. **去重检查**
   - 读取现有 `data/rules/` 目录
   - 读取现有 `data/cases/known_malicious.yaml`
   - 对比 pattern 和内容

3. **合并内容**
   - 合并无重复的规则
   - 合并无重复的案例
   - 更新 data/ 目录

4. **版本控制**
   - Git add 修改的文件
   - Git commit 附带详细消息
   - Git tag 创建版本标签

5. **生成报告**
   - 创建 `docs/updates/2026-Q2.md`

## 去重规则

### 规则去重

- 相同 `pattern` 视为重复
- Pattern 相似度 > 90% 视为重复
- 保留严重程度更高的条目
- 保留更新时间更近的条目

### 案例去重

- 相同 `source_url` 视为重复
- 内容相似度 > 85% 视为重复
- 保留信息更完整的条目

## Git 消息格式

```
chore: quarterly update 2026-Q2

- 新增规则: N 条
- 新增案例: M 条
- 更新分类: X, Y, Z
- 删除重复: R 条

Co-Authored-By: Skill Guardian Collector
```

## 版本标签格式

```
v1.1.0-q2-2026
```
```

---

## 四、数据流设计

### 4.1 收集阶段数据流

```
用户输入
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ Collector Agent                                            │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 1. 加载配置                                             ││
│ │    ├─ data/keywords/search_keywords.yaml                ││
│ │    └─ data/config/websearch_sources.yaml                ││
│ └─────────────────────────────────────────────────────────┘│
│                           │                                 │
│                           ▼                                 │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 2. MCP 检测                                             ││
│ │    ┌─────────┬─────────┬─────────┐                     ││
│ │    │ aisearch│ bailian │fallback │                     ││
│ │    │ (优先1) │ (优先2) │ (优先3) │                     ││
│ │    └─────────┴─────────┴─────────┘                     ││
│ │    选定: aisearch ✓                                     ││
│ └─────────────────────────────────────────────────────────┘│
│                           │                                 │
│                           ▼                                 │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 3. 执行搜索                                             ││
│ │    prompt_injection: 5 queries                          ││
│ │    command_execution: 4 queries                         ││
│ │    data_exfiltration: 5 queries                         ││
│ │    privilege_escalation: 4 queries                      ││
│ │    obfuscation: 4 queries                               ││
│ │    platform_specific: 4 queries                         ││
│ │    ────────────────────────────                         ││
│ │    Total: 30 queries                                    ││
│ └─────────────────────────────────────────────────────────┘│
│                           │                                 │
│                           ▼                                 │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 4. LLM 语义分析                                         ││
│ │    ├─ 提取规则模式                                       ││
│ │    ├─ 识别案例特征                                       ││
│ │    └─ 评估置信度                                         ││
│ └─────────────────────────────────────────────────────────┘│
│                           │                                 │
│                           ▼                                 │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 5. 生成输出                                             ││
│ │    ├─ candidates/agent_findings.yaml                    ││
│ │    └─ candidates/report.md                              ││
│ └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

### 4.2 合并阶段数据流

```
用户输入
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ Continuer Agent                                            │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 1. 读取候选内容                                         ││
│ │    ├─ candidates/rules_new.yaml                         ││
│ │    └─ candidates/cases_new.yaml                         ││
│ └─────────────────────────────────────────────────────────┘│
│                           │                                 │
│                           ▼                                 │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 2. 加载现有内容                                         ││
│ │    ├─ data/rules/*.yaml                                 ││
│ │    └─ data/cases/known_malicious.yaml                   ││
│ └─────────────────────────────────────────────────────────┘│
│                           │                                 │
│                           ▼                                 │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 3. 去重检查                                             ││
│ │    ├─ Pattern 对比 (相似度 >90% 视为重复)               ││
│ │    ├─ URL 对比 (相同 URL 视为重复)                      ││
│ │    └─ 内容对比 (相似度 >85% 视为重复)                   ││
│ └─────────────────────────────────────────────────────────┘│
│                           │                                 │
│                           ▼                                 │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 4. 合并内容                                             ││
│ │    ├─ 新增规则: N 条                                     ││
│ │    ├─ 新增案例: M 条                                     ││
│ │    └─ 跳过重复: R 条                                     ││
│ └─────────────────────────────────────────────────────────┘│
│                           │                                 │
│                           ▼                                 │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 5. Git 操作                                             ││
│ │    git add data/                                        ││
│ │    git commit -m "chore: quarterly update 2026-Q2"      ││
│ │    git tag v1.1.0-q2-2026                               ││
│ └─────────────────────────────────────────────────────────┘│
│                           │                                 │
│                           ▼                                 │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 6. 生成报告                                             ││
│ │    docs/updates/2026-Q2.md                              ││
│ └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

---

## 五、错误处理

### 5.1 MCP 工具不可用

```python
def search_with_fallback(query: str, config: dict) -> list:
    """
    带回退的搜索函数
    """
    priority_order = config.get("priority_order", ["aisearch", "bailian", "fallback"])

    for attempt, preferred in enumerate(priority_order):
        try:
            mcp_tool = get_websearch_mcp(priority_order=[preferred])
            results = call_mcp_tool(mcp_tool, query)
            return results
        except (RuntimeError, TimeoutError) as e:
            log_warning(f"Attempt {attempt + 1} failed: {e}")
            continue

    # 所有 MCP 都失败，回退到静态来源
    log_error("All MCP tools unavailable, using static sources")
    return fetch_from_static_sources(query)
```

### 5.2 搜索超时/失败

```python
import asyncio
from typing import Any

async def search_with_retry(
    query: str,
    mcp_tool: str,
    timeout: int = 30,
    max_retries: int = 2
) -> list[dict[str, Any]]:
    """
    带重试的异步搜索
    """
    for retry in range(max_retries):
        try:
            results = await asyncio.wait_for(
                call_mcp_tool_async(mcp_tool, query),
                timeout=timeout
            )
            return results
        except asyncio.TimeoutError:
            if retry < max_retries - 1:
                log_info(f"Retry {retry + 1}/{max_retries}")
                await asyncio.sleep(1)
            else:
                log_error(f"Search timed out after {max_retries} retries: {query}")
                return []

def record_failed_query(query: str, error: str, output_file: Path):
    """
    记录失败的查询
    """
    failed_file = output_file.parent / "failed_queries.yaml"

    if failed_file.exists():
        data = yaml.safe_load(failed_file.read_text(encoding="utf-8"))
    else:
        data = {"failed_queries": []}

    data["failed_queries"].append({
        "query": query,
        "error": error,
        "timestamp": datetime.now().isoformat()
    })

    failed_file.write_text(yaml.dump(data, ensure_ascii=False), encoding="utf-8")
```

### 5.3 内容解析失败

```python
def safe_parse_search_result(result: dict) -> dict | None:
    """
    安全解析搜索结果
    """
    try:
        return {
            "title": result.get("title", ""),
            "url": result.get("url", ""),
            "snippet": result.get("snippet", ""),
            "timestamp": datetime.now().isoformat()
        }
    except (KeyError, AttributeError) as e:
        log_warning(f"Failed to parse result: {e}")
        return None
```

### 5.4 错误报告

在 `candidates/report.md` 中包含错误统计：

```markdown
## 错误统计

| 类型 | 数量 |
|------|------|
| MCP 超时 | 2 |
| 解析失败 | 1 |
| 空结果 | 3 |

## 失败查询

详见 `candidates/failed_queries.yaml`
```

---

## 六、测试策略

### 6.1 单元测试

**文件**: `tests/test_mcp_tools.py`

```python
import pytest
from unittest.mock import patch
from skill_guardian.scripts.mcp_tools import get_websearch_mcp, get_all_mcp_tools

@pytest.fixture
def mock_available_tools():
    return [
        "mcp__aisearch-mcp-server__chatCompletions",
        "mcp__WebSearch__bailian_web_search",
        "mcp__web_search_prime__search",
        "mcp__other__unrelated_tool"
    ]

def test_mcp_priority_selection(mock_available_tools):
    """测试 MCP 优先级选择 - aisearch 优先"""
    with patch("skill_guardian.scripts.mcp_tools.get_all_mcp_tools", return_value=mock_available_tools):
        result = get_websearch_mcp()
        assert "aisearch" in result.lower()

def test_mcp_fallback_to_bailian(mock_available_tools):
    """测试 MCP 回退 - aisearch 不可用时使用 bailian"""
    tools_without_aisearch = [t for t in mock_available_tools if "aisearch" not in t.lower()]
    with patch("skill_guardian.scripts.mcp_tools.get_all_mcp_tools", return_value=tools_without_aisearch):
        result = get_websearch_mcp()
        assert "bailian" in result.lower()

def test_no_websearch_tools_raises():
    """测试没有 websearch 工具时抛出异常"""
    with patch("skill_guardian.scripts.mcp_tools.get_all_mcp_tools", return_value=[]):
        with pytest.raises(RuntimeError, match="No websearch MCP tools available"):
            get_websearch_mcp()
```

### 6.2 集成测试

**文件**: `tests/test_collector_integration.py`

```python
import pytest
from pathlib import Path
from skill_guardian.scripts.collector import main

@pytest.mark.integration
def test_collector_dry_run(tmp_path, monkeypatch):
    """测试收集脚本 dry-run 模式"""
    # 设置临时输出目录
    monkeypatch.setattr("sys.argv", ["collector.py", "--quarter", "test", "--output", str(tmp_path), "--dry-run"])

    # 运行收集
    main()

    # 验证输出文件
    assert (tmp_path / "agent_findings.yaml").exists()
    assert (tmp_path / "report.md").exists()

    # 验证内容
    findings = yaml.safe_load((tmp_path / "agent_findings.yaml").read_text(encoding="utf-8"))
    assert "agent_search_results" in findings
```

### 6.3 MCP 连接测试

**文件**: `skill-guardian/scripts/test_mcp_connection.py`

```python
#!/usr/bin/env python3
"""
测试 MCP 工具连接
"""
import sys
from skill_guardian.scripts.mcp_tools import get_all_mcp_tools, get_websearch_mcp

def main():
    print("MCP 连接测试")
    print("=" * 60)

    # 1. 列出所有可用工具
    print("\n1. 可用的 MCP 工具:")
    tools = get_all_mcp_tools()
    for tool in tools:
        print(f"   - {tool}")

    # 2. 测试优先级选择
    print("\n2. 测试优先级选择:")
    try:
        selected = get_websearch_mcp()
        print(f"   [OK] 选定的 MCP: {selected}")
    except RuntimeError as e:
        print(f"   [ERROR] {e}")
        return 1

    # 3. 测试搜索（如果可用）
    print("\n3. 测试搜索功能:")
    # 这里需要实际的 MCP 调用测试
    print("   (跳过 - 需要 MCP 服务运行)")

    print("\n[OK] MCP 连接测试完成")
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

### 6.4 真实测试流程

```bash
# 1. 测试 MCP 连接
python skill-guardian/scripts/test_mcp_connection.py

# 2. 小规模测试收集 (单个分类)
python skill-guardian/scripts/collector.py --quarter test --categories prompt_injection

# 3. 完整测试收集
python skill-guardian/scripts/collector.py --quarter test

# 4. 测试合并流程
python skill-guardian/scripts/merger.py --quarter test
```

---

## 七、文件结构

```
skill-guardian/
├── agents/
│   ├── collector.md          # 收集 Agent 定义
│   └── continuer.md          # 合并 Agent 定义
│
├── skills/
│   ├── collect/
│   │   └── SKILL.md          # /collect 命令技能
│   └── continue/
│       └── SKILL.md          # /continue 命令技能
│
├── data/
│   ├── keywords/
│   │   └── search_keywords.yaml  # 搜索关键词库
│   ├── config/
│   │   └── websearch_sources.yaml  # WebSearch 源配置
│   ├── rules/                # 正式规则库
│   └── cases/                # 正式案例库
│
├── candidates/               # 候选内容临时目录
│   ├── agent_findings.yaml
│   ├── rules_new.yaml
│   ├── cases_new.yaml
│   ├── report.md
│   └── failed_queries.yaml
│
├── scripts/
│   ├── mcp_tools.py          # MCP 工具检测和选择
│   ├── collector.py          # 收集脚本 (备用/兼容)
│   └── merger.py             # 合并脚本 (备用/兼容)
│
└── docs/
    ├── updates/              # 季度更新报告
    └── plans/                # 设计和实施计划
```

---

## 八、优先级配置总结

根据用户需求 "优先使用aisearch，其次是bailian"：

| 优先级 | MCP 工具 | 描述 |
|--------|----------|------|
| 1 | aisearch | 百炼 AI 搜索，支持 AI 总结 |
| 2 | bailian | 百炼通用搜索 |
| 3 | fallback | WebSearch Prime 备用 |

---

**文档版本**: v1.0
**最后更新**: 2026-04-04
