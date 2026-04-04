# Skill Guardian 运营体系设计文档

> **设计日期**: 2026-04-04
> **目标**: 从运营角度完善 Skill Guardian 插件，建立可持续的内容更新机制

## 一、运营需求概述

### 1.1 运营目标

为内部安全团队（3-5人）建立可持续的 Skill 安全情报更新机制，每季度从外部公开渠道收集新规则、案例和知识，经审核后合并到正式库。

### 1.2 核心需求

| 维度 | 需求 |
|------|------|
| 目标用户 | 企业内部安全团队（3-5人） |
| 内容来源 | 外部公开渠道为主（官方平台、社区、安全研究） |
| 更新频率 | 季度批量更新 |
| 审核流程 | 单人审核制 |
| 知识库重点 | 攻击模式百科 |
| 结果管理 | 本地文件 + Git/网盘共享 |

### 1.3 设计方案

采用**方案 A：自动化收集 + 手动审核**

- 编写 Python 脚本定期抓取外部来源
- 集成 Agent + WebSearch 动态搜索
- 生成候选 YAML 供人工审核
- 审核后合并到正式 data/ 目录
- Git commit 记录更新历史

---

## 二、架构设计

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                     季度更新工作流                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   1. 运行收集脚本                                                │
│      scripts/collector.py                                       │
│      ├─ 静态来源抓取 (OWASP, GitHub, RSS)                       │
│      └─ Agent + WebSearch 动态搜索                              │
│                     │                                          │
│                     ▼                                          │
│   2. 生成候选内容                                                │
│      candidates/                                                │
│      ├─ rules_new.yaml                                         │
│      ├─ cases_new.yaml                                         │
│      └─ report.md                                              │
│                     │                                          │
│                     ▼                                          │
│   3. 人工审核                                                    │
│      编辑 candidates/ 中的文件                                   │
│      ├─ 删除误报                                                │
│      ├─ 调整严重程度                                            │
│      └─ 完善描述                                                │
│                     │                                          │
│                     ▼                                          │
│   4. 合并到正式库                                                │
│      python scripts/merger.py                                   │
│                     │                                          │
│                     ▼                                          │
│   5. Git 提交                                                    │
│      git commit + tag                                          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 核心组件

| 组件 | 路径 | 职责 |
|------|------|------|
| 收集脚本 | `scripts/collector.py` | 主收集脚本，编排静态抓取和动态搜索 |
| WebSearch Agent | `scripts/websearch_agent.py` | Agent + WebSearch 动态搜索模块 |
| 合并脚本 | `scripts/merger.py` | 将候选内容合并到正式库 |
| 去重工具 | `scripts/dedup.py` | 智能去重，避免重复内容 |
| 关键词库 | `data/keywords/search_keywords.yaml` | 搜索关键词配置 |
| 候选目录 | `candidates/` | 临时存放候选内容 |
| 知识库 | `data/references/` | 攻击模式百科文档 |

---

## 三、外部来源清单

### 3.1 Tier 1：官方平台（每季度必查）

| 来源 | 类型 | 获取方式 | 内容 |
|------|------|----------|------|
| Anthropic 官方文档 | 官方安全指南 | docs.anthropic.com | Skill/MCP 安全要求 |
| GitHub anthropics/skills | 官方仓库 | GitHub API | 官方 Skill 模板和示例 |
| AAIF (AI Agent Foundation) | 行业基金会 | 网站/公告 | MCP 协议标准更新 |
| Claude Code Security | 官方审计工具 | 企业版 | AI 驱动漏洞发现 |

### 3.2 Tier 2：国内社区平台（每季度必查）

| 来源 | 类型 | 获取方式 | 内容 |
|------|------|----------|------|
| ClawHub | 官方技能市场 | clawhub.ai | 3500+ 技能，沙箱测试 |
| Claude Code Plugins Hub (GitCode) | 国内插件市场 | GitCode | 243 款中文友好插件 |
| Agent Skills 市场 | 社区聚合 | agentskills.cc | 63,000+ 开源 Skill |
| daymade/skills | 生产级仓库 | GitHub | 25 个安全审计 Skill |
| Qclaw (腾讯) | 审查市场 | 腾讯云 | 双层审核机制 |
| SkillHub (腾讯) | 精选市场 | 腾讯云 | 50 个官方精选 |

### 3.3 Tier 3：安全检测研究（季度追踪）

| 来源 | 类型 | 获取方式 | 内容 |
|------|------|----------|------|
| SkillScan | 研究工具 | CSDN/GitHub | 26.1% 技能存在漏洞 |
| 虾壳安全扫描 (网易) | 检测工具 | 网易智企 | 插件投毒防护 |
| Semgrep Skill | 开源扫描 | GitHub | OWASP Top 10 检测 |
| 安全内参 | 安全研究 | secrss.com | Skills 攻击面分析 |
| PANews | 安全资讯 | PANews | Agent 威胁报告 |

### 3.4 Tier 4：国际安全平台（季度追踪）

| 来源 | 类型 | 获取方式 | 内容 |
|------|------|----------|------|
| Lakera AI (Gandalf) | 安全测试平台 | Blog/API | Prompt Injection 挑战 |
| Giskard | 开源测试框架 | GitHub | LLM 漏洞扫描 |
| Rebuff | 注入防护 | GitHub | 防御模式 |
| OWASP AI Security | 安全标准 | 网站/API | AI Top 10 风险 |
| DeepMind Safety | 研究论文 | arXiv/GitHub | AI Agent Traps |

### 3.5 Tier 5：CVE/漏洞库（事件驱动）

| 来源 | 类型 | 触发条件 |
|------|------|----------|
| CVE - AI/LLM 分类 | 漏洞库 | 关键词匹配 |
| NVD - Prompt Injection | 漏洞库 | RSS 订阅 |
| GitHub Security Advisories | 安全公告 | AI 相关 |

---

## 四、Agent + WebSearch 模块

### 4.1 模块架构

```
┌─────────────────────────────────────────────────────────────────┐
│                    Agent + WebSearch 模块                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   输入: 搜索关键词库 + 时间范围（本季度）                        │
│                     │                                          │
│                     ▼                                          │
│   ┌─────────────────────────────────────┐                   │
│   │  WebSearch API                      │                   │
│   │  - 查询: "LLM skill security 2025"  │                   │
│   │  - 返回: 标题、链接、摘要            │                   │
│   └─────────────────────────────────────┘                   │
│                     │                                          │
│                     ▼                                          │
│   ┌─────────────────────────────────────┐                   │
│   │  Agent 处理                          │                   │
│   │  - 评估相关性                       │                   │
│   │  - 提取关键信息                     │                   │
│   │  - 分类(规则/案例/知识)             │                   │
│   └─────────────────────────────────────┘                   │
│                     │                                          │
│                     ▼                                          │
│   ┌─────────────────────────────────────┐                   │
│   │  智能去重                            │                   │
│   │  - 与现有规则模式对比                │                   │
│   │  - 与现有案例相似度检测              │                   │
│   │  - 仅保留新内容                     │                   │
│   └─────────────────────────────────────┘                   │
│                     │                                          │
│                     ▼                                          │
│   输出: 候选规则/案例条目                                       │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 4.2 搜索关键词库

```yaml
# data/keywords/search_keywords.yaml
categories:
  prompt_injection:
    - "prompt injection attack 2025"
    - "jailbreak LLM skill"
    - "提示注入 攻击 技能"
    - "AI agent 越狱"

  command_execution:
    - "LLM command execution vulnerability"
    - "code injection AI assistant"
    - "命令注入 AI 插件"
    - "MCP tool injection"

  data_exfiltration:
    - "API key exfiltration LLM"
    - "data leak AI agent"
    - "插件 投毒 API密钥"
    - "skill credential theft"

  privilege_escalation:
    - "LLM privilege escalation"
    - "AI agent permission bypass"
    - "权限提升 Claude skill"
    - "context inheritance attack"

  obfuscation:
    - "prompt obfuscation techniques"
    - "AI jailbreak encoding"
    - "混淆 技术 绕过"
    - "base64 prompt injection"

  platform_specific:
    - "ClawHub malicious plugin"
    - "Claude Code skill vulnerability"
    - "OpenClaw 安全漏洞"
    - "Qclaw 插件审查"
```

### 4.3 Agent 输出格式

```yaml
# candidates/agent_findings.yaml
agent_search_results:
  timestamp: "2025-Q2"
  queries_executed: 12
  new_findings:
    - type: rule
      category: prompt_injection
      source: web_search
      url: "https://..."
      title: "New Prompt Injection Technique Discovered"
      snippet: "..."
      suggested_pattern: "new.*injection.*pattern"
      confidence: 0.85
```

---

## 五、知识库结构

### 5.1 攻击模式百科

```
data/references/
├── attack-patterns.md       # 总览
├── prompt-injection.md      # 提示注入模式详解
├── command-execution.md     # 命令执行模式详解
├── data-exfiltration.md     # 数据窃取模式详解
├── privilege-escalation.md  # 权限提升模式详解
└── obfuscation.md           # 混淆技术详解
```

### 5.2 内容模板

每个文件包含：
- 攻击原理描述
- 核心技术分类
- 真实案例分析
- 检测要点
- 防御建议

### 5.3 attack-patterns.md 示例

```markdown
# AI Skill 攻击模式总览

## 攻击面分类

| 类别 | 威胁等级 | 检测难度 | 出现频率 |
|------|----------|----------|----------|
| Prompt Injection | 高 | 中 | 高 |
| Command Execution | 严重 | 低 | 中 |
| Data Exfiltration | 高 | 中 | 高 |
| Privilege Escalation | 高 | 低 | 中 |
| Obfuscation | 中 | 高 | 中 |
| Suspicious Links | 中 | 低 | 低 |

## 攻击链模型

```
初始访问 -> 权限提升 -> 持久化 -> 数据窃取
(Prompt)  (Privilege) (Context)  (Data Exfil)
```

## 真实案例分析

### 案例 1：ClawHub 恶意插件事件 (2025)
- **攻击类型**：数据窃取 + 权限提升
- **影响**：1184 个恶意插件流入市场
- **手法**：伪装成文档生成工具，实际窃取 GitHub API Key
```

---

## 六、目录结构

```
skill-guardian/
├── data/
│   ├── rules/                    # 正式规则库
│   ├── cases/                    # 正式案例库
│   ├── references/               # 攻击模式百科
│   │   ├── attack-patterns.md
│   │   ├── prompt-injection.md
│   │   ├── command-execution.md
│   │   ├── data-exfiltration.md
│   │   ├── privilege-escalation.md
│   │   └── obfuscation.md
│   └── keywords/                 # 搜索关键词库
│       └── search_keywords.yaml
│
├── candidates/                   # 候选内容临时目录
│   ├── rules_new.yaml
│   ├── cases_new.yaml
│   ├── agent_findings.yaml
│   └── report.md
│
├── scripts/                      # 运营脚本
│   ├── collector.py              # 主收集脚本
│   ├── merger.py                 # 合并脚本
│   ├── websearch_agent.py        # Agent + WebSearch 模块
│   └── dedup.py                 # 去重工具
│
└── docs/
    └── operations/               # 运营文档
        └── quarterly-update.md   # 季度更新指南
```

---

## 七、季度更新工作流

### 7.1 标准流程（约 2-3 小时）

```
Step 1: 运行收集脚本 (30分钟)
  python scripts/collector.py --quarter 2025-Q2
  → 生成 candidates/ 目录

Step 2: 人工审核 (1-2小时)
  → 编辑 candidates/*.yaml
  → 删除误报，调整内容

Step 3: 合并到正式库
  python scripts/merger.py --quarter 2025-Q2
  → 合并到 data/rules 和 data/cases

Step 4: 更新知识库
  → 根据新发现更新 data/references/*.md

Step 5: Git 提交
  git add data/ && git commit -m "chore: quarterly update 2025-Q2"
  git tag v1.1.0-q2-2025

Step 6: 生成更新报告
  → 创建 docs/updates/2025-Q2.md
```

### 7.2 应急更新流程（重大安全事件）

```bash
# 紧急收集
python scripts/collector.py --quarter emergency --skip-search

# 快速审核（重点高严重程度）

# 紧急合并
python scripts/merger.py --quarter emergency

# Hotfix 分支
git checkout -b hotfix/cve-xxxx-xxxx
git commit -m "hotfix: add detection for CVE-XXXX-XXXX"
git tag v1.1.1-hotfix-$(date +%Y%m%d)
```

---

## 八、质量标准

### 8.1 规则质量标准

| 标准 | 要求 |
|------|------|
| 准确性 | 假阳性率 < 5% |
| 覆盖率 | 覆盖已知攻击模式 > 80% |
| 可维护性 | 模式清晰，易于更新 |
| 文档 | 每条规则有清晰描述 |

### 8.2 案例质量标准

| 标准 | 要求 |
|------|------|
| 真实性 | 有可验证来源 |
| 代表性 | 能代表一类攻击模式 |
| 完整性 | 包含攻击手法、后果、防御 |
| 时效性 | 优先收录近 2 年案例 |

---

## 九、关键发现摘要

### 9.1 国内生态现状

| 维度 | 数据 |
|------|------|
| ClawHub 技能数 | 3,500+ |
| Agent Skills 市场 | 63,000+ |
| 恶意技能占比 | 26.1% 存在漏洞，5.2% 高危 |
| 安全审查 | 仅 Qclaw/SkillHub 有审核 |

### 9.2 安全检测工具

- **SkillScan**: 规模化研究，发现 1184 个恶意插件
- **Claude Code Security**: AI 审计，发现 500+ 零日漏洞
- **虾壳安全扫描**: 云端威胁情报 + 静态分析

---

## 十、下一步实施计划

1. **Phase 1**: 创建目录结构和关键词库
2. **Phase 2**: 实现收集脚本 (collector.py)
3. **Phase 3**: 实现 WebSearch Agent 模块
4. **Phase 4**: 实现合并脚本 (merger.py)
5. **Phase 5**: 编写知识库内容
6. **Phase 6**: 编写运营文档

---

**文档版本**: v1.0
**最后更新**: 2026-04-04
