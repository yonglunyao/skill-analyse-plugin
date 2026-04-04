#!/usr/bin/env python3
"""
WebSearch Agent - 动态威胁情报搜索模块
负责执行各类安全关键词的搜索,发现潜在的安全威胁
"""

import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
import yaml


class WebSearchAgent:
    """WebSearch 搜索代理 - 负责网络威胁情报收集"""

    def __init__(self, keywords_file: str = None):
        """
        初始化 WebSearch Agent

        Args:
            keywords_file: 关键词配置文件路径
        """
        # 设置默认关键词文件路径
        if keywords_file is None:
            keywords_file = Path(__file__).parent.parent / "data" / "keywords" / "search_keywords.yaml"

        self.keywords_file = Path(keywords_file)
        self.keywords_data = None
        self.search_results = []

    def _load_keywords(self) -> Dict[str, Any]:
        """
        加载搜索关键词配置

        Returns:
            关键词配置字典
        """
        if not self.keywords_file.exists():
            raise FileNotFoundError(f"关键词文件不存在: {self.keywords_file}")

        with open(self.keywords_file, "r", encoding="utf-8") as f:
            self.keywords_data = yaml.safe_load(f)

        return self.keywords_data

    def search_all_categories(self) -> List[Dict[str, Any]]:
        """
        搜索所有分类的关键词

        Returns:
            所有搜索结果的列表
        """
        if self.keywords_data is None:
            self._load_keywords()

        all_results = []

        for category, keywords in self.keywords_data.get("categories", {}).items():
            print(f"正在搜索分类: {category}")
            category_results = self._search_category(category, keywords)
            all_results.extend(category_results)

        return all_results

    def _search_category(self, category: str, keywords: List[str]) -> List[Dict[str, Any]]:
        """
        搜索单个分类的关键词

        Args:
            category: 分类名称
            keywords: 关键词列表

        Returns:
            该分类的搜索结果列表
        """
        results = []

        # 注意: 实际搜索功能需要集成具体的搜索 API
        # 这里提供框架结构,实际使用时需要接入真实的搜索服务
        for keyword in keywords:
            # 模拟搜索结果结构
            result = {
                "category": category,
                "keyword": keyword,
                "timestamp": datetime.now().isoformat(),
                "status": "pending_search",  # 实际实现时改为 "completed"
                "results_count": 0,  # 实际搜索时填充
                "findings": []  # 实际搜索时填充具体发现
            }
            results.append(result)

        return results

    def save_findings(self, findings: List[Dict[str, Any]], output_file: str = None) -> None:
        """
        保存搜索发现到文件

        Args:
            findings: 要保存的发现列表
            output_file: 输出文件路径,默认为 findings_<timestamp>.json
        """
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = Path(__file__).parent.parent / "data" / "findings" / f"findings_{timestamp}.json"
        else:
            output_file = Path(output_file)

        # 确保输出目录存在
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # 准备保存数据
        save_data = {
            "metadata": {
                "search_time": datetime.now().isoformat(),
                "total_findings": len(findings),
                "categories_searched": list(set(f.get("category", "unknown") for f in findings))
            },
            "findings": findings
        }

        # 写入文件
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)

        print(f"[OK] Search findings saved to: {output_file}")


# 为了与 collector.py 中的导入兼容,添加 collect_skills 方法
def collect_skills(self) -> List[Dict[str, Any]]:
    """
    收集技能信息的主方法 (兼容 collector.py 接口)

    Returns:
        收集到的技能信息列表
    """
    findings = self.search_all_categories()
    self.save_findings(findings)
    return findings


# 将方法添加到类中
WebSearchAgent.collect_skills = collect_skills


if __name__ == "__main__":
    # 测试运行
    print("测试 WebSearch Agent")
    print("=" * 60)

    try:
        agent = WebSearchAgent()
        print("[OK] WebSearch Agent initialized")

        # 加载关键词
        keywords = agent._load_keywords()
        print(f"[OK] Keywords loaded: {len(keywords.get('categories', {}))} categories")

        # 搜索所有分类
        results = agent.search_all_categories()
        print(f"[OK] Search complete: {len(results)} results")

        # 保存结果
        agent.save_findings(results)
        print("[OK] Results saved")

    except Exception as e:
        print(f"✗ 测试失败: {e}", file=__import__('sys').stderr)
        import traceback
        traceback.print_exc()
