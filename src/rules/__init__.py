"""
规则引擎模块 - 排班公平性检测规则
"""
from .consecutive_shifts import ConsecutiveShiftRuleEngine

__all__ = [
    "ConsecutiveShiftRuleEngine",
]