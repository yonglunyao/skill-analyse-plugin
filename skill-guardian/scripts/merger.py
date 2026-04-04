#!/usr/bin/env python3
"""
Skill Guardian - Merger Script
合并候选规则和测试用例到官方库
"""

import argparse
import json
import os
import shutil
from pathlib import Path
from datetime import datetime


def get_category_prefix(category: str) -> str:
    """获取类别前缀"""
    prefixes = {
        'security': 'SEC',
        'performance': 'PERF',
        'reliability': 'REL',
        'compatibility': 'COMP',
        'usability': 'USE',
        'code-style': 'STYLE',
        'best-practice': 'BP',
    }
    return prefixes.get(category.lower(), 'GEN')


def main():
    parser = argparse.ArgumentParser(
        description='合并候选规则和测试用例到官方库'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='模拟运行，不实际修改文件'
    )
    parser.add_argument(
        '--rule-dir',
        type=str,
        default='skill-guardian/candidates/rules',
        help='候选规则目录'
    )
    parser.add_argument(
        '--case-dir',
        type=str,
        default='skill-guardian/candidates/cases',
        help='候选测试用例目录'
    )
    parser.add_argument(
        '--official-rule-dir',
        type=str,
        default='skill-guardian/official/rules',
        help='官方规则目录'
    )
    parser.add_argument(
        '--official-case-dir',
        type=str,
        default='skill-guardian/official/cases',
        help='官方测试用例目录'
    )

    args = parser.parse_args()

    # 规则ID计数器
    RULE_ID_COUNTERS = {
        'SEC': 15,
        'PERF': 8,
        'REL': 12,
        'COMP': 5,
        'USE': 3,
        'STYLE': 10,
        'BP': 20,
    }

    # 确保目录存在
    Path(args.official_rule_dir).mkdir(parents=True, exist_ok=True)
    Path(args.official_case_dir).mkdir(parents=True, exist_ok=True)

    # 处理候选规则
    rule_candidates = list(Path(args.rule_dir).glob('**/*.json'))
    print(f'[INFO] Found {len(rule_candidates)} candidate rules')

    for rule_file in rule_candidates:
        try:
            with open(rule_file, 'r', encoding='utf-8') as f:
                rule_data = json.load(f)

            category = rule_data.get('category', 'best-practice')
            prefix = get_category_prefix(category)

            # 分配规则ID
            rule_id_counter = RULE_ID_COUNTERS.get(prefix, 0)
            rule_id_counter += 1
            RULE_ID_COUNTERS[prefix] = rule_id_counter

            rule_id = f'{prefix}-{rule_id_counter:03d}'
            rule_data['rule_id'] = rule_id

            # 生成目标文件名
            target_file = Path(args.official_rule_dir) / f'{rule_id}.json'

            print(f'  Merging rule: {rule_file.name} -> {target_file.name}')

            if not args.dry_run:
                with open(target_file, 'w', encoding='utf-8') as f:
                    json.dump(rule_data, f, ensure_ascii=False, indent=2)

        except Exception as e:
            print(f'  [ERROR] Failed to process rule {rule_file}: {e}')

    # 处理候选测试用例
    case_candidates = list(Path(args.case_dir).glob('**/*.json'))
    print(f'[INFO] Found {len(case_candidates)} candidate test cases')

    for case_file in case_candidates:
        try:
            with open(case_file, 'r', encoding='utf-8') as f:
                case_data = json.load(f)

            # 生成目标文件名
            target_file = Path(args.official_case_dir) / case_file.name

            print(f'  Merging test case: {case_file.name}')

            if not args.dry_run:
                shutil.copy2(case_file, target_file)

        except Exception as e:
            print(f'  [ERROR] Failed to process test case {case_file}: {e}')

    print(f'\n[SUCCESS] Merge completed')
    print(f'   Rules: {len(rule_candidates)}')
    print(f'   Test cases: {len(case_candidates)}')
    print(f'   Updated ID counters: {RULE_ID_COUNTERS}')


if __name__ == '__main__':
    main()
