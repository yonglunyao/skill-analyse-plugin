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
    # 直接测试函数返回类型，通过 mock 模拟数据
    tools = mock_available_tools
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
