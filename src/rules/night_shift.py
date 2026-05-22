"""
夜班连续天数检测引擎 - 检测连续夜班超过阈值
"""
from typing import List
from collections import defaultdict
from ..schedule_models import ScheduleRecord, NurseShift, NightShiftIssue


class NightShiftRuleEngine:
    """夜班连续天数检测引擎"""

    def __init__(self, max_consecutive_nights: int = 4):
        """
        Args:
            max_consecutive_nights: 最大允许连续夜班天数，默认4天
        """
        self.max_consecutive_nights = max_consecutive_nights

    def detect_prolonged_night_shifts(self, records: List[ScheduleRecord]) -> List[NightShiftIssue]:
        """
        检测连续夜班超过阈值的护士

        Args:
            records: 排班记录列表

        Returns:
            List[NightShiftIssue]: 夜班连续异常列表
        """
        # 筛选所有夜班记录
        night_records = [r for r in records if r.shift_type == NurseShift.B]

        # 按护士分组
        nurse_night_records = defaultdict(list)
        for record in night_records:
            nurse_night_records[record.nurse_name].append(record)

        issues = []

        for nurse, nurse_recs in nurse_night_records.items():
            # 按日期排序
            sorted_recs = sorted(nurse_recs, key=lambda x: x.date)

            consecutive_nights = 1
            start_date = None

            for i, record in enumerate(sorted_recs):
                if start_date is None:
                    start_date = record.date
                    consecutive_nights = 1
                else:
                    # 检查是否连续（日期相差1天）
                    from datetime import datetime, timedelta
                    prev_date = datetime.strptime(sorted_recs[i - 1].date, "%Y-%m-%d")
                    curr_date = datetime.strptime(record.date, "%Y-%m-%d")

                    if (curr_date - prev_date).days == 1:
                        consecutive_nights += 1
                    else:
                        # 不连续，检查是否有超长连班
                        if consecutive_nights > self.max_consecutive_nights:
                            end_date = sorted_recs[i - 1].date
                            issues.append(NightShiftIssue(
                                nurse=nurse,
                                start_date=start_date,
                                end_date=end_date,
                                consecutive_nights=consecutive_nights
                            ))
                        # 重置
                        start_date = record.date
                        consecutive_nights = 1

            # 检查最后一段
            if consecutive_nights > self.max_consecutive_nights:
                end_date = sorted_recs[-1].date
                issues.append(NightShiftIssue(
                    nurse=nurse,
                    start_date=start_date,
                    end_date=end_date,
                    consecutive_nights=consecutive_nights
                ))

        return issues