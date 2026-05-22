"""
数据适配层 - 从 CSV/Excel 读取排班数据
"""
import csv
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

from .schedule_models import ScheduleRecord, NurseShift


class ScheduleDataAdapterError(Exception):
    """数据适配层异常"""
    pass


class ScheduleCSVAdapter:
    """排班数据适配器 - 从 CSV/Excel 读取排班数据"""

    # 支持的列名映射（兼容不同医院 HIS 导出格式）
    NURSE_NAME_COLUMNS = ['nurse_name', 'nurse', '护士姓名', '护士', '姓名', 'name']
    DATE_COLUMNS = ['date', '日期', 'day', 'schedule_date']
    SHIFT_TYPE_COLUMNS = ['shift_type', 'shift', '班次', 'shift_name', '班别']
    WARD_NAME_COLUMNS = ['ward_name', 'ward', '科室', 'department', 'dept', '科室名称']

    # 支持的班次值
    SHIFT_VALUES = {
        'D': NurseShift.D, '中': NurseShift.D, '中班': NurseShift.D, '白班': NurseShift.D,
        'A': NurseShift.A, '白': NurseShift.A, '白班': NurseShift.A,
        'B': NurseShift.B, '夜': NurseShift.B, '夜班': NurseShift.B,
    }

    def __init__(self, file_path: str):
        """
        初始化适配器

        Args:
            file_path: CSV/Excel 文件路径
        """
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            raise ScheduleDataAdapterError(f"文件不存在: {file_path}")

    def load(self) -> List[ScheduleRecord]:
        """
        加载排班数据

        Returns:
            List[ScheduleRecord]: 排班记录列表

        Raises:
            ScheduleDataAdapterError: 数据格式错误时
        """
        if self.file_path.suffix.lower() == '.csv':
            return self._load_csv()
        elif self.file_path.suffix.lower() in ['.xlsx', '.xls']:
            return self._load_excel()
        else:
            raise ScheduleDataAdapterError(f"不支持的文件格式: {self.file_path.suffix}")

    def _load_csv(self) -> List[ScheduleRecord]:
        """从 CSV 加载数据"""
        records = []
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                records = self._parse_records(reader)
        except UnicodeDecodeError:
            try:
                with open(self.file_path, 'r', encoding='gbk') as f:
                    reader = csv.DictReader(f)
                    records = self._parse_records(reader)
            except Exception as e:
                raise ScheduleDataAdapterError(f"文件编码错误，无法读取: {self.file_path}")
        except Exception as e:
            raise ScheduleDataAdapterError(f"读取 CSV 文件失败: {e}")

        return records

    def _load_excel(self) -> List[ScheduleRecord]:
        """从 Excel 加载数据"""
        try:
            import pandas as pd
        except ImportError:
            raise ScheduleDataAdapterError("读取 Excel 文件需要安装 pandas: pip install pandas")

        try:
            df = pd.read_excel(self.file_path)
            # 转换为字典列表
            records = self._parse_records(df.to_dict('records'))
            return records
        except Exception as e:
            raise ScheduleDataAdapterError(f"读取 Excel 文件失败: {e}")

    def _parse_records(self, rows) -> List[ScheduleRecord]:
        """解析记录"""
        if not rows:
            raise ScheduleDataAdapterError("文件中没有数据")

        # 获取第一行来确定列名映射
        first_row = next(iter(rows))
        if isinstance(first_row, dict):
            column_map = self._detect_columns(first_row.keys())
        else:
            raise ScheduleDataAdapterError("数据格式错误：无法解析列名")

        if column_map['nurse_name'] is None:
            raise ScheduleDataAdapterError("未找到护士姓名列")
        if column_map['date'] is None:
            raise ScheduleDataAdapterError("未找到日期列")
        if column_map['shift_type'] is None:
            raise ScheduleDataAdapterError("未找到班次列")
        if column_map['ward_name'] is None:
            raise ScheduleDataAdapterError("未找到科室列")

        records = []
        for row in rows:
            if isinstance(row, dict):
                try:
                    nurse_name = str(row.get(column_map['nurse_name'], '')).strip()
                    date_str = str(row.get(column_map['date'], '')).strip()
                    shift_str = str(row.get(column_map['shift_type'], '')).strip()
                    ward_name = str(row.get(column_map['ward_name'], '')).strip()

                    if not nurse_name:
                        continue  # 跳过空记录

                    # 解析日期
                    date = self._parse_date(date_str)

                    # 解析班次
                    shift_type = self._parse_shift(shift_str)

                    records.append(ScheduleRecord(
                        nurse_name=nurse_name,
                        date=date,
                        shift_type=shift_type,
                        ward_name=ward_name
                    ))
                except Exception as e:
                    # 记录解析错误但继续处理
                    continue
            else:
                continue

        if not records:
            raise ScheduleDataAdapterError("未能解析任何有效记录")

        return records

    def _detect_columns(self, columns) -> Dict[str, Optional[str]]:
        """
        自动检测列名映射

        Args:
            columns: 列名列表

        Returns:
            列名映射字典
        """
        col_map = {}
        available_cols = {str(col).strip().lower() for col in columns}

        # 检测护士姓名列
        col_map['nurse_name'] = self._find_matching_column(available_cols, self.NURSE_NAME_COLUMNS)

        # 检测日期列
        col_map['date'] = self._find_matching_column(available_cols, self.DATE_COLUMNS)

        # 检测班次列
        col_map['shift_type'] = self._find_matching_column(available_cols, self.SHIFT_TYPE_COLUMNS)

        # 检测科室列
        col_map['ward_name'] = self._find_matching_column(available_cols, self.WARD_NAME_COLUMNS)

        return col_map

    def _find_matching_column(self, available_cols: set, candidates: List[str]) -> Optional[str]:
        """从可用列中找到匹配的列名"""
        for candidate in candidates:
            if candidate.lower() in available_cols:
                # 找到第一个匹配，返回原始列名
                for col in available_cols:
                    if col == candidate.lower():
                        return col
        return None

    def _parse_date(self, date_str: str) -> str:
        """
        解析日期字符串为标准格式 YYYY-MM-DD

        Args:
            date_str: 日期字符串

        Returns:
            标准格式日期字符串

        Raises:
            ScheduleDataAdapterError: 日期格式无法解析
        """
        date_str = date_str.strip()

        # 尝试标准格式
        for fmt in ['%Y-%m-%d', '%Y/%m/%d', '%Y%m%d', '%Y.%m.%d']:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime('%Y-%m-%d')
            except ValueError:
                continue

        # 尝试中文格式
        try:
            # 如 "2026年4月1日"
            import re
            match = re.match(r'(\d+)年(\d+)月(\d+)日', date_str)
            if match:
                year, month, day = match.groups()
                return f"{int(year)}-{int(month):02d}-{int(day):02d}"
        except Exception:
            pass

        raise ScheduleDataAdapterError(f"无法解析日期格式: {date_str}")

    def _parse_shift(self, shift_str: str) -> NurseShift:
        """
        解析班次字符串

        Args:
            shift_str: 班次字符串

        Returns:
            NurseShift 枚举值

        Raises:
            ScheduleDataAdapterError: 班次类型无法识别
        """
        shift_str = shift_str.strip().upper()

        if shift_str in self.SHIFT_VALUES:
            return self.SHIFT_VALUES[shift_str]

        # 尝试模糊匹配
        shift_str_normalized = shift_str.lower()
        for key, value in self.SHIFT_VALUES.items():
            if key.lower() in shift_str_normalized or shift_str_normalized in key.lower():
                return value

        raise ScheduleDataAdapterError(f"无法识别的班次类型: {shift_str}")
