"""
连班检测引擎 - 检测连续两天以上同班次
"""
from typing import List
from collections import defaultdict
from ..schedule_models import ScheduleRecord, NurseShift, ConsecutiveShiftIssue


class ConsecutiveShiftRuleEngine:
    """连班检测引擎"""

    def detect_consecutive_shifts(self, records: List[ScheduleRecord]) -> List[ConsecutiveShiftIssue]:
        """
        检测连续两天以上同班次

        Args:
            records: 排班记录列表

        Returns:
            List[ConsecutiveShiftIssue]: 连班异常列表
        """
        # 按护士分组
        nurse_records = defaultdict(list)
        for record in records:
            nurse_records[record.nurse_name].append(record)

        issues = []

        for nurse, nurse_recs in nurse_records.items():
            # 按日期排序
            sorted_recs = sorted(nurse_recs, key=lambda x: x.date)

            consecutive_days = 1
            current_shift = None
            start_date = None

            for i, record in enumerate(sorted_recs):
                if current_shift is None:
                    current_shift = record.shift_type
                    start_date = record.date
                    consecutive_days = 1
                elif record.shift_type == current_shift:
                    consecutive_days += 1
                else:
                    # 班次变化，检查是否有连班
                    if consecutive_days >= 2:
                        end_date = sorted_recs[i - 1].date
                        issues.append(ConsecutiveShiftIssue(
                            nurse=nurse,
                            start_date=start_date,
                            end_date=end_date,
                            shift_type=current_shift,
                            consecutive_days=consecutive_days
                        ))
                    # 重置计数
                    current_shift = record.shift_type
                    start_date = record.date
                    consecutive_days = 1

            # 检查最后一段是否有连班
            if consecutive_days >= 2:
                end_date = sorted_recs[-1].date
                issues.append(ConsecutiveShiftIssue(
                    nurse=nurse,
                    start_date=start_date,
                    end_date=end_date,
                    shift_type=current_shift,
                    consecutive_days=consecutive_days
                ))

        return issues