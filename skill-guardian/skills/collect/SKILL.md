---
name: collect
description: 收集季度安全情报 - 使用 Agent 从互联网搜索最新威胁情报
arguments:
  - name: quarter
    description: 季度标识,如 2026-Q2
    required: true
  - name: categories
    description: 可选: 指定搜索分类,默认全部分类
    required: false
---

# Collect 季度安全情报

使用 Collector Agent 收集指定季度的安全情报。

## 参数说明

- `quarter`: 必需,季度标识 (例如: 2026-Q2, 2026-Q3)
- `categories`: 可选,指定搜索的分类列表 (例如: prompt_injection,command_execution)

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
1. 审核 `skill-guardian/candidates/` 下的候选文件
2. 确认 `candidates/rules/*.yaml` 和 `candidates/cases/*.yaml` 内容
3. 运行 `/continue --quarter 2026-Q2` 执行合并
