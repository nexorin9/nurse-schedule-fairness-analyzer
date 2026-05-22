"""
休息天数不均检测引擎 - 检测护士休息天数方差异常
"""
from typing import List, Dict
from collections import defaultdict
from datetime import datetime, timedelta
from ..schedule_models import ScheduleRecord, NurseShift, RestDayIssue


class RestDayRuleEngine:
    """休息天数不均检测引擎"""

    def __init__(self, variance_threshold: float = 2):
        """
        Args:
            variance_threshold: 休息天数方差阈值，默认2天
                               方差超过此值表示休息分配不均
        """
        self.variance_threshold = variance_threshold

    def detect_uneven_rest_days(self, records: List[ScheduleRecord]) -> Dict[str, List[RestDayIssue]]:
        """
        检测休息天数不均的科室

        Args:
            records: 排班记录列表

        Returns:
            Dict[ward_name, List[RestDayIssue]]: 每个科室的休息不均问题列表
        """
        # 按科室和月份分组
        ward_month_nurse_work_days: Dict[str, Dict[str, Dict[str, int]]] = defaultdict(
            lambda: defaultdict(lambda: defaultdict(int))
        )

        # 收集所有日期范围
        all_dates = set()
        for record in records:
            all_dates.add(record.date)

        if not all_dates:
            return {}

        # 确定月份范围
        sorted_dates = sorted(all_dates)
        start_date = datetime.strptime(sorted_dates[0], "%Y-%m-%d")
        end_date = datetime.strptime(sorted_dates[-1], "%Y-%m-%d")

        # 按护士记录工作天数
        for record in records:
            month_key = record.date[:7]  # YYYY-MM
            ward_month_nurse_work_days[record.ward_name][month_key][record.nurse_name] += 1

        issues_by_ward = {}

        for ward_name, month_data in ward_month_nurse_work_days.items():
            ward_issues = []

            for month_key, nurse_work_days in month_data.items():
                if len(nurse_work_days) < 2:
                    # 护士数少于2，无法计算方差
                    continue

                # 计算该月总天数
                year, month = month_key.split("-")
                if month == "02":
                    # 简化为按30天计算
                    days_in_month = 28 + (int(year) % 4 == 0)
                elif month in ["04", "06", "09", "11"]:
                    days_in_month = 30
                else:
                    days_in_month = 31

                # 计算每位护士的休息天数
                rest_days_list = []
                nurse_rest_data = []
                for nurse, work_days in nurse_work_days.items():
                    rest_days = days_in_month - work_days
                    rest_days_list.append(rest_days)
                    nurse_rest_data.append((nurse, rest_days))

                # 计算方差
                mean_rest = sum(rest_days_list) / len(rest_days_list)
                variance = sum((r - mean_rest) ** 2 for r in rest_days_list) / len(rest_days_list)

                # 检查是否超过阈值
                if variance > self.variance_threshold:
                    # 找出休息天数最多和最少的护士
                    nurse_rest_data.sort(key=lambda x: x[1])
                    min_nurse, min_rest = nurse_rest_data[0]
                    max_nurse, max_rest = nurse_rest_data[-1]

                    # 添加每个护士的问题记录
                    for nurse, rest_days in nurse_rest_data:
                        issue = RestDayIssue(
                            nurse=nurse,
                            rest_days=rest_days,
                            variance=variance
                        )
                        ward_issues.append(issue)

            if ward_issues:
                issues_by_ward[ward_name] = ward_issues

        return issues_by_ward