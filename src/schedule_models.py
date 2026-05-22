"""
数据模型模块 - 定义排班分析核心数据结构
"""
from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Any


class NurseShift(Enum):
    """护士班次枚举"""
    D = "D"  # 中班/白班
    A = "A"  # 白班
    B = "B"  # 夜班


@dataclass
class ScheduleRecord:
    """单条排班记录"""
    nurse_name: str           # 护士姓名
    date: str                 # 日期 (YYYY-MM-DD)
    shift_type: NurseShift    # 班次类型
    ward_name: str            # 科室名称


@dataclass
class ConsecutiveShiftIssue:
    """连班异常问题"""
    nurse: str
    start_date: str
    end_date: str
    shift_type: NurseShift
    consecutive_days: int


@dataclass
class NightShiftIssue:
    """夜班连续异常问题"""
    nurse: str
    start_date: str
    end_date: str
    consecutive_nights: int


@dataclass
class RestDayIssue:
    """休息天数不均问题"""
    nurse: str
    rest_days: int
    variance: float


@dataclass
class WardStats:
    """科室统计结果"""
    ward_name: str
    consecutive_shift_issues: List[ConsecutiveShiftIssue]
    night_shift_issues: List[NightShiftIssue]
    rest_day_variance: Dict[str, RestDayIssue]
    fairness_score: float
    details: Dict[str, Any]