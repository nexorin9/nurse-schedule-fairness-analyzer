"""
HTML 打印报告生成器
"""
from datetime import datetime
from pathlib import Path
from typing import List

from jinja2 import Environment, FileSystemLoader, TemplateNotFound

from .schedule_models import WardStats


class HTMLReporterError(Exception):
    """HTML报告生成器异常"""
    pass


class HTMLReporter:
    """HTML打印报告生成器"""

    def __init__(self, ward_stats: List[WardStats]):
        """
        初始化HTML报告生成器

        Args:
            ward_stats: 科室统计结果列表
        """
        self.ward_stats = ward_stats

    def render(self, output_path: str, template_path: str = None) -> None:
        """
        渲染HTML报告

        Args:
            output_path: 输出文件路径
            template_path: 模板文件路径（可选）

        Raises:
            HTMLReporterError: 渲染失败时
        """
        try:
            # 确定模板目录
            if template_path:
                template_dir = Path(template_path).parent
                template_name = Path(template_path).name
            else:
                # 默认从项目 templates 目录加载
                current_file = Path(__file__)
                project_root = current_file.parent.parent
                template_dir = project_root / 'templates'
                template_name = 'report.html.jinja2'

            # 创建 Jinja2 环境
            env = Environment(loader=FileSystemLoader(str(template_dir)))
            template = env.get_template(template_name)

            # 计算汇总数据
            total_wards = len(self.ward_stats)
            avg_score = 0.0
            if total_wards > 0:
                avg_score = sum(w.fairness_score for w in self.ward_stats) / total_wards
            problem_wards = sum(1 for w in self.ward_stats if w.fairness_score < 80)

            # 渲染模板
            html_content = template.render(
                ward_stats=self.ward_stats,
                total_wards=total_wards,
                avg_score=f"{avg_score:.1f}",
                problem_wards=problem_wards,
                generate_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            )

            # 写入文件
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_content)

        except TemplateNotFound:
            raise HTMLReporterError(f"找不到模板文件: {template_name}")
        except Exception as e:
            raise HTMLReporterError(f"渲染HTML报告失败: {e}")