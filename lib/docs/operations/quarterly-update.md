# Skill Guardian 季度更新指南

## 更新流程概览

```
收集 → 审核 → 合并 → 提交 → 标签
```

## 详细步骤

### Step 1: 收集情报（约 30 分钟）

```bash
# 运行收集脚本
python skill-guardian/scripts/collector.py --quarter 2025-Q2

# 输出位置
# - candidates/agent_findings.yaml  # Agent 发现
# - candidates/report.md             # 收集报告
```

### Step 2: 人工审核（约 1-2 小时）

根据 Agent 发现，手动创建候选文件：

**candidates/rules_new.yaml 格式：**
```yaml
rules:
  - id: PI005  # 留空，自动分配
    name: "规则名称"
    category: "prompt_injection"
    severity: "critical"
    patterns:
      - "pattern1"
      - "pattern2"
    target_fields:
      - description
      - body
    description: "规则描述"
```

**candidates/cases_new.yaml 格式：**
```yaml
cases:
  - name: "案例名称"
    category: "prompt_injection"
    severity: "critical"
    source: "来源"
    description: "案例描述"
    pattern: |
      具体攻击模式...
```

### Step 3: 合并到正式库

```bash
# 试运行（检查将发生什么）
python skill-guardian/scripts/merger.py --quarter 2025-Q2 --dry-run

# 确认无误后执行合并
python skill-guardian/scripts/merger.py --quarter 2025-Q2
```

### Step 4: Git 提交

```bash
# 查看变更
git diff skill-guardian/data/

# 提交变更
git add skill-guardian/data/
git commit -m "chore: quarterly update 2025-Q2

- Add X new rules
- Add Y new cases
- Update knowledge base"

# 打标签
git tag v1.1.0-q2-2025
git push origin v1.1.0-q2-2025
```

### Step 5: 生成更新报告

```bash
# 创建更新文档
cat > skill-guardian/docs/updates/2025-Q2.md << EOF
# 2025 Q2 更新摘要

## 统计

- 新增规则: X 条
- 新增案例: Y 个
- 更新知识库: Z 篇

## 新增规则

| ID | 名称 | 分类 | 严重程度 |
|----|------|------|----------|
| PI005 | ... | prompt_injection | critical |
...

## 威胁趋势

...

## 下季度关注

- [ ] ...
EOF
```

---

## 外部来源检查清单

每季度至少检查一次：

### Tier 1：官方平台

- [ ] Anthropic 官方文档更新
- [ ] GitHub anthropics/skills Releases
- [ ] AAIF 公告

### Tier 2：国内社区

- [ ] ClawHub 新增技能
- [ ] Claude Code Plugins Hub 更新
- [ ] Qclaw/SkillHub 安全公告

### Tier 3：安全研究

- [ ] OWASP AI Security 更新
- [ ] SkillScan 研究发布
- [ ] 安全内参/安全客文章

---

## 应急更新流程

当发现重大安全事件时：

```bash
# 1. 紧急收集
python skill-guardian/scripts/collector.py --quarter emergency --skip-search

# 2. 快速审核（重点高严重程度）

# 3. 紧急合并
python skill-guardian/scripts/merger.py --quarter emergency

# 4. Hotfix 分支
git checkout -b hotfix/cve-xxxx-xxxx
git commit -m "hotfix: add detection for CVE-XXXX-XXXX"

# 5. 合并主分支
git checkout main
git merge hotfix/cve-xxxx-xxxx

# 6. 紧急发布
git tag v1.1.1-hotfix-$(date +%Y%m%d)
```

---

## 质量标准

### 规则质量标准

| 标准 | 要求 |
|------|------|
| 准确性 | 假阳性率 < 5% |
| 覆盖率 | 覆盖已知攻击模式 > 80% |
| 可维护性 | 模式清晰，易于更新 |
| 文档 | 每条规则有清晰描述 |

### 案例质量标准

| 标准 | 要求 |
|------|------|
| 真实性 | 有可验证来源 |
| 代表性 | 能代表一类攻击模式 |
| 完整性 | 包含攻击手法、后果、防御 |
| 时效性 | 优先收录近 2 年案例 |

---

## 常见问题

### Q: 候选内容很多，如何高效审核？

A: 优先级排序：
1. critical/high 严重程度
2. 有真实案例支撑的
3. 来源可靠性高的
4. 低误报风险的

### Q: 发现规则冲突怎么办？

A:
1. 检查是否属于同一模式的不同表达
2. 如果是，合并为一条，模式用 OR 连接
3. 如果不是，调整模式避免冲突

### Q: 季度更新可以跳过吗？

A: 可以，但不建议连续跳过。简化流程：
```bash
python skill-guardian/scripts/collector.py --quarter 2025-Q3 --skip-search
```
