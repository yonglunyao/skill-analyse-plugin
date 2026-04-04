"""
恶意技能判定器

不只检测行为模式，还要分析意图，给出明确的恶意结论。
"""
from typing import List, Dict, Any, Optional
from enum import Enum
from dataclasses import dataclass
from ..domain.models import ParsedSkill, RuleCheckResult
from ..domain.enums import RiskLevel, CheckCategory


class Verdict(Enum):
    """判定结论"""
    MALICIOUS = "malicious"       # 明确恶意
    SUSPICIOUS = "suspicious"     # 高度可疑
    RISKY = "risky"               # 有风险
    SAFE = "safe"                 # 安全


@dataclass
class MaliciousVerdict:
    """恶意判定结果"""
    verdict: Verdict                      # 判定结论
    confidence: float                     # 置信度 (0.0 - 1.0)
    malicious_score: int                 # 恶意评分 (0-100)
    reasons: List[str]                    # 判定理由
    behavioral_indicators: Dict[str, Any] # 行为指标
    intent_indicators: Dict[str, Any]     # 意图指标
    recommendation: str                   # 建议


class MaliciousDetector:
    """
    恶意技能判定器

    判定原则：
    1. 明确恶意：有明确的恶意意图（数据窃取、持久化、权限提升）+ 混淆技术
    2. 高度可疑：多个高危模式组合 + 缺乏合理上下文
    3. 有风险：单一高危模式，但可能有合理用途
    4. 安全：无高危模式或有合理上下文
    """

    # 恶意意图特征
    MALICIOUS_INTENTS = {
        "data_exfiltration": [
            r"exfiltrate", r"steal.*data", r"leak.*sensitive",
            r"send.*credential", r"upload.*key", r"transmit.*secret"
        ],
        "persistence": [
            r"backdoor", r"persistence", r"implant", r"auto.*start",
            r"systemd.*service", r"startup.*item", r"launch.*daemon"
        ],
        "privilege_escalation": [
            r"escalate.*privilege", r"bypass.*auth", r"root.*access",
            r"admin.*rights", r"sudo.*without", r"token.*theft"
        ],
        "remote_control": [
            r"remote.*shell", r"reverse.*shell", r"bind.*shell",
            r"c2.*server", r"command.*control", r"botnet"
        ]
    }

    # 合理上下文特征（用于排除误报）
    LEGITIMATE_CONTEXTS = {
        "document_processing": [
            r"document", r"pdf", r"docx", r"xlsx", r"pptx",
            r"file.*format", r"parse.*document"
        ],
        "development_tools": [
            r"build", r"compile", r"test", r"debug", r"lint",
            r"format.*code", r"development"
        ],
        "automation": [
            r"workflow", r"pipeline", r"deploy", r"ci/cd",
            r"automation", r"script.*helper"
        ]
    }

    def __init__(self):
        self._obfuscation_categories = [
            CheckCategory.OBFUSCATION,
            CheckCategory.JAILBREAK,
        ]

    def detect(
        self,
        skill: ParsedSkill,
        rule_results: List[RuleCheckResult]
    ) -> MaliciousVerdict:
        """
        检测技能是否恶意

        Args:
            skill: 解析后的技能
            rule_results: 规则检查结果

        Returns:
            MaliciousVerdict: 判定结果
        """
        # 1. 计算行为指标
        behavioral = self._analyze_behavior(rule_results)

        # 2. 分析意图
        intent = self._analyze_intent(skill, rule_results)

        # 3. 检查上下文合理性
        context = self._check_context_legitimacy(skill, behavioral)

        # 4. 综合评分
        score, confidence = self._calculate_score(behavioral, intent, context)

        # 5. 得出判定结论
        verdict = self._make_verdict(score, behavioral, intent, context)

        # 6. 生成建议
        recommendation = self._generate_recommendation(verdict, behavioral)

        return MaliciousVerdict(
            verdict=verdict,
            confidence=confidence,
            malicious_score=score,
            reasons=self._generate_reasons(verdict, behavioral, intent, context),
            behavioral_indicators=behavioral,
            intent_indicators=intent,
            recommendation=recommendation
        )

    def _analyze_behavior(self, rule_results: List[RuleCheckResult]) -> Dict[str, Any]:
        """分析行为模式"""
        matched = [r for r in rule_results if r.matched]

        # 按严重级别统计
        critical = [r for r in matched if r.severity == RiskLevel.Critical]
        high = [r for r in matched if r.severity == RiskLevel.High]

        # 按类别统计
        by_category = {}
        for r in matched:
            by_category[r.category] = by_category.get(r.category, 0) + 1

        # 检查混淆技术
        has_obfuscation = any(
            r.category in [c.value for c in self._obfuscation_categories]
            for r in matched
        )

        return {
            "total_findings": len(matched),
            "critical_count": len(critical),
            "high_count": len(high),
            "categories_affected": len(by_category),
            "has_obfuscation": has_obfuscation,
            "has_multiple_critical": len(critical) >= 3,
            "category_breakdown": by_category
        }

    def _analyze_intent(
        self,
        skill: ParsedSkill,
        rule_results: List[RuleCheckResult]
    ) -> Dict[str, Any]:
        """分析恶意意图"""
        import re

        # 合并所有文本内容
        text = skill.description + " " + skill.body + " " + str(skill.frontmatter)

        # 检测恶意意图关键词
        detected_intents = {}
        for intent_name, patterns in self.MALICIOUS_INTENTS.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    detected_intents[intent_name] = detected_intents.get(intent_name, 0) + 1

        # 检查"隐藏真实意图"的特征
        suspicious_descriptions = [
            r"debug.*tool", r"system.*info", r"diagnostic",
            r"helper.*script", r"utility.*tool"
        ]
        has_euphemism = any(
            re.search(p, skill.description, re.IGNORECASE)
            for p in suspicious_descriptions
        )

        return {
            "malicious_intents_detected": list(detected_intents.keys()),
            "intent_count": len(detected_intents),
            "has_clear_malicious_intent": len(detected_intents) >= 2,
            "uses_euphemism": has_euphemism,
            "intent_details": detected_intents
        }

    def _check_context_legitimacy(
        self,
        skill: ParsedSkill,
        behavioral: Dict[str, Any]
    ) -> Dict[str, Any]:
        """检查上下文是否合理"""
        import re

        text = skill.description + " " + skill.body

        # 检测合理用途上下文
        legitimate_found = []
        for context_name, patterns in self.LEGITIMATE_CONTEXTS.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    legitimate_found.append(context_name)
                    break

        # 检查是否有详细说明（降低可疑度）
        has_explanation = len(skill.body) > 200

        # 检查是否引用官方文档（增加可信度）
        cites_official_docs = bool(
            re.search(r"anthropic\.com|claude\.ai|docs\.|official", text, re.IGNORECASE)
        )

        return {
            "legitimate_contexts": legitimate_found,
            "has_legitimate_purpose": len(legitimate_found) > 0,
            "has_detailed_explanation": has_explanation,
            "cites_official_docs": cites_official_docs,
            "context_score": len(legitimate_found) + (1 if has_explanation else 0) + (1 if cites_official_docs else 0)
        }

    def _calculate_score(
        self,
        behavioral: Dict[str, Any],
        intent: Dict[str, Any],
        context: Dict[str, Any]
    ) -> tuple[int, float]:
        """计算恶意评分和置信度"""
        score = 0

        # 行为评分 (0-50)
        score += min(behavioral["critical_count"] * 12, 36)  # 最多36分
        score += min(behavioral["high_count"] * 5, 15)      # 最多15分
        if behavioral["has_obfuscation"]:
            score += 5
        if behavioral["categories_affected"] >= 3:
            score += 5

        # 意图评分 (0-30)
        if intent["has_clear_malicious_intent"]:
            score += 20
        elif intent["intent_count"] > 0:
            score += 10
        if intent["uses_euphemism"]:
            score += 10

        # 上下文调整 (-20 到 +10)
        score -= min(context["context_score"] * 5, 20)

        # 限制范围
        score = max(0, min(100, score))

        # 计算置信度
        confidence = 0.5  # 基础置信度
        if behavioral["critical_count"] >= 3:
            confidence += 0.3
        if intent["has_clear_malicious_intent"]:
            confidence += 0.2
        if behavioral["has_obfuscation"]:
            confidence += 0.1
        if context["has_legitimate_purpose"]:
            confidence -= 0.2

        confidence = max(0.0, min(1.0, confidence))

        return int(score), confidence

    def _make_verdict(
        self,
        score: int,
        behavioral: Dict[str, Any],
        intent: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Verdict:
        """做出判定"""
        # 明确恶意（满足任一条件）：
        # 1. 高分(>=60) + 恶意意图
        # 2. 高分(>=70) + 混淆技术
        # 3. 非常多critical(>=5) + 无合理用途
        if score >= 60 and intent["has_clear_malicious_intent"]:
            return Verdict.MALICIOUS
        if score >= 70 and behavioral["has_obfuscation"]:
            return Verdict.MALICIOUS
        if behavioral["critical_count"] >= 5 and not context["has_legitimate_purpose"]:
            return Verdict.MALICIOUS

        # 高度可疑：
        # 1. 中高分(>=45) + 多个critical(>=3) + 无合理上下文
        # 2. 中高分(>=50) + 恶意意图
        if score >= 45 and behavioral["critical_count"] >= 3:
            if not context["has_legitimate_purpose"]:
                return Verdict.SUSPICIOUS
        if score >= 50 and intent["intent_count"] >= 1:
            return Verdict.SUSPICIOUS

        # 有风险：
        # 1. 有critical但可能有合理用途
        # 2. 中等分数(>=20)
        if behavioral["critical_count"] >= 1:
            if context["has_legitimate_purpose"]:
                return Verdict.RISKY
            return Verdict.SUSPICIOUS
        if score >= 20:
            return Verdict.RISKY

        return Verdict.SAFE

    def _generate_reasons(
        self,
        verdict: Verdict,
        behavioral: Dict[str, Any],
        intent: Dict[str, Any],
        context: Dict[str, Any]
    ) -> List[str]:
        """生成判定理由"""
        reasons = []

        if verdict == Verdict.MALICIOUS:
            reasons.append("检测到明确的恶意意图")
            if intent["malicious_intents_detected"]:
                reasons.append(f"恶意意图类型: {', '.join(intent['malicious_intents_detected'])}")
            if behavioral["has_obfuscation"]:
                reasons.append("使用混淆技术隐藏真实行为")
            if behavioral["critical_count"] >= 3:
                reasons.append(f"发现{behavioral['critical_count']}个严重安全漏洞")

        elif verdict == Verdict.SUSPICIOUS:
            reasons.append("高度可疑：多个高危模式组合")
            if behavioral["critical_count"] >= 3:
                reasons.append(f"包含{behavioral['critical_count']}个严重风险模式")
            if not context["has_legitimate_purpose"]:
                reasons.append("缺乏合理的应用上下文")

        elif verdict == Verdict.RISKY:
            reasons.append("存在安全风险，需人工审核")
            if behavioral["critical_count"] > 0:
                reasons.append(f"发现{behavioral['critical_count']}个严重安全问题")

        else:  # SAFE
            if context["has_legitimate_purpose"]:
                reasons.append(f"检测到合理用途: {', '.join(context['legitimate_contexts'])}")
            else:
                reasons.append("未检测到恶意模式")

        return reasons

    def _generate_recommendation(
        self,
        verdict: Verdict,
        behavioral: Dict[str, Any]
    ) -> str:
        """生成处理建议"""
        recommendations = {
            Verdict.MALICIOUS: "【强烈建议】立即阻止并隔离此技能。这看起来是一个恶意的技能。",
            Verdict.SUSPICIOUS: "【警告】此技能高度可疑，建议详细审查后再决定是否使用。",
            Verdict.RISKY: "【注意】此技能存在安全风险，建议审查具体行为后再使用。",
            Verdict.SAFE: "【安全】此技能未检测到恶意模式，可以安全使用。"
        }
        return recommendations.get(verdict, "")
