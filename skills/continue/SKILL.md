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
2. 人工审核 `skill-guardian/candidates/` 下的候选文件
3. 确认 `skill-guardian/candidates/rules/*.yaml` 和 `cases/*.yaml` 内容正确

## 工作流程

1. 读取候选文件（按分类）
2. 与现有规则库去重对比
3. 按分类合并无重复内容到正式库
4. Git commit 和 tag
5. 生成更新报告

## 去重规则

- 规则去重：pattern 相似度 > 90%
- 案例去重：title 或 source_url 相同

## 使用示例

```
/continue --quarter 2026-Q2
```

## 输出

- 更新的正式规则库
- Git commit 和 tag
- 更新报告 `docs/updates/{quarter}.md`
