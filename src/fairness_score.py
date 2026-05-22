"""
公平性综合评分引擎 - 综合三个规则引擎结果，输出科室公平性评分
"""
from typing import List, Dict, Any
from .schedule_models import (
    WardStats,
    ConsecutiveShiftIssue,
    NightShiftIssue,
    RestDayIssue,
)
from .rules.consecutive_shifts import ConsecutiveShiftRuleEngine
from .rules.night_shift import NightShiftRuleEngine
from .rules.rest_day import RestDayRuleEngine


class FairnessScorer:
    """公平性综合评分引擎"""

    # 权重配置
    CONSECUTIVE_WEIGHT = 0.30
    NIGHT_SHIFT_WEIGHT = 0.35
    REST_DAY_WEIGHT = 0.35

    def __init__(
        self,
        max_consecutive_days: int = 2,
        max_consecutive_nights: int = 4,
        rest_variance_threshold: float = 2.0,
    ):
        """
        Args:
            max_consecutive_days: 连班检测阈值，默认2天
            max_consecutive_nights: 夜班连续检测阈值，默认4天
            rest_variance_threshold: 休息不均方差阈值，默认2天
        """
        self.max_consecutive_days = max_consecutive_days
        self.max_consecutive_nights = max_consecutive_nights
        self.rest_variance_threshold = rest_variance_threshold

        # 初始化各规则引擎
        self.consecutive_engine = ConsecutiveShiftRuleEngine()
        self.night_engine = NightShiftRuleEngine(max_consecutive_nights)
        self.rest_engine = RestDayRuleEngine(rest_variance_threshold)

    def score_ward(
        self,
        ward_name: str,
        records: List[Any],
        consecutive_issues: List[ConsecutiveShiftIssue],
        night_issues: List[NightShiftIssue],
        rest_issues: Dict[str, List[RestDayIssue]],
    ) -> WardStats:
        """
        计算单个科室的公平性评分

        Args:
            ward_name: 科室名称
            records: 排班记录列表
            consecutive_issues: 连班异常列表
            night_issues: 夜班连续异常列表
            rest_issues: 休息不均问题字典

        Returns:
            WardStats: 科室统计结果
        """
        # 获取该科室的护士数量（用于归一化）
        nurse_count = len(set(r.nurse_name for r in records))

        # 计算各项得分 (0-100，越高越好)
        consecutive_score = self._calc_consecutive_score(consecutive_issues, nurse_count)
        night_score = self._calc_night_score(night_issues, nurse_count)
        rest_score = self._calc_rest_score(rest_issues.get(ward_name, []))

        # 加权计算总分
        fairness_score = (
            consecutive_score * self.CONSECUTIVE_WEIGHT
            + night_score * self.NIGHT_SHIFT_WEIGHT
            + rest_score * self.REST_DAY_WEIGHT
        )

        # 保留两位小数
        fairness_score = round(fairness_score, 2)

        # 构建 details
        details = {
            "consecutive_score": consecutive_score,
            "night_score": night_score,
            "rest_score": rest_score,
            "nurse_count": nurse_count,
            "consecutive_issue_count": len(consecutive_issues),
            "night_issue_count": len(night_issues),
            "rest_issue_count": len(rest_issues.get(ward_name, [])),
        }

        return WardStats(
            ward_name=ward_name,
            consecutive_shift_issues=consecutive_issues,
            night_shift_issues=night_issues,
            rest_day_variance=rest_issues.get(ward_name, {}),
            fairness_score=fairness_score,
            details=details,
        )

    def _calc_consecutive_score(
        self, issues: List[ConsecutiveShiftIssue], nurse_count: int
    ) -> float:
        """
        计算连班得分

        Args:
            issues: 连班异常列表
            nurse_count: 护士数量

        Returns:
            float: 连班得分 (0-100)
        """
        if nurse_count == 0:
            return 100.0

        # 基础分100，每发现一个连班减分
        # 分数扣减与连班天数成正比
        deduction = 0
        for issue in issues:
            # 每个连班事件扣 (consecutive_days - 1) * 5 分
            deduction += (issue.consecutive_days - 1) * 5

        score = max(0.0, 100.0 - deduction)
        return round(score, 2)

    def _calc_night_score(
        self, issues: List[NightShiftIssue], nurse_count: int
    ) -> float:
        """
        计算夜班连续得分

        Args:
            issues: 夜班连续异常列表
            nurse_count: 护士数量

        Returns:
            float: 夜班得分 (0-100)
        """
        if nurse_count == 0:
            return 100.0

        # 基础分100，每超过1天扣10分
        deduction = 0
        for issue in issues:
            # 超出阈值的夜班天数
            excess = issue.consecutive_nights - self.max_consecutive_nights
            deduction += excess * 10

        score = max(0.0, 100.0 - deduction)
        return round(score, 2)

    def _calc_rest_score(self, rest_issues: List[RestDayIssue]) -> float:
        """
        计算休息分配得分

        Args:
            rest_issues: 休息不均问题列表

        Returns:
            float: 休息得分 (0-100)
        """
        if not rest_issues:
            return 100.0

        # 基础分100，根据方差超标的程度扣分
        deduction = 0
        for issue in rest_issues:
            # 方差超过阈值越多，扣分越多
            if issue.variance > self.rest_variance_threshold:
                excess = issue.variance - self.rest_variance_threshold
                deduction += excess * 15

        score = max(0.0, 100.0 - deduction)
        return round(score, 2)

    def analyze_all(
        self,
        ward_records: Dict[str, List[Any]],
    ) -> List[WardStats]:
        """
        分析所有科室

        Args:
            ward_records: 科室 -> 排班记录 的字典

        Returns:
            List[WardStats]: 所有科室的统计结果
        """
        results = []

        for ward_name, records in ward_records.items():
            # 检测各类问题
            consecutive_issues = self.consecutive_engine.detect_consecutive_shifts(records)
            night_issues = self.night_engine.detect_prolonged_night_shifts(records)
            rest_issues = self.rest_engine.detect_uneven_rest_days(records)

            # 计算评分
            ward_stats = self.score_ward(
                ward_name,
                records,
                consecutive_issues,
                night_issues,
                rest_issues,
            )
            results.append(ward_stats)

        return results