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
