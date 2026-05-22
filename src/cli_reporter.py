"""
Rich CLI 彩色报告生成器 - 用 Rich 库输出彩色终端报告
"""
from typing import List, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.tree import Tree

from .schedule_models import (
    WardStats,
    ConsecutiveShiftIssue,
    NightShiftIssue,
    RestDayIssue,
    NurseShift,
)


class CLIReporter:
    """Rich CLI 彩色报告生成器"""

    # 评分颜色映射
    @staticmethod
    def _get_score_color(score: float) -> str:
        """根据评分返回对应颜色"""
        if score < 60:
            return "red"
        elif score < 80:
            return "yellow"
        else:
            return "green"

    # 班次中文映射
    SHIFT_NAME_MAP = {
        NurseShift.D: "中班",
        NurseShift.A: "白班",
        NurseShift.B: "夜班",
    }

    def __init__(self, ward_stats_list: List[WardStats], show_details: bool = True):
        """
        初始化 CLI 报告生成器

        Args:
            ward_stats_list: 科室统计结果列表
            show_details: 是否显示详细问题面板
        """
        self.ward_stats_list = ward_stats_list
        self.show_details = show_details
        self.console = Console()

    def print_report(self):
        """输出完整的 CLI 报告"""
        # 按公平性评分升序排列（问题最多的排在前面）
        sorted_stats = sorted(self.ward_stats_list, key=lambda x: x.fairness_score)

        # 输出标题
        self.console.print("\n[bold cyan]📊 护理排班公平性分析报告[/bold cyan]\n")

        # 显示摘要统计
        self._print_summary(sorted_stats)

        # 显示科室排名表
        self._print_ward_ranking_table(sorted_stats)

        # 显示详细问题（可选）
        if self.show_details:
            self._print_detailed_issues(sorted_stats)

    def _print_summary(self, sorted_stats: List[WardStats]):
        """输出摘要统计"""
        total_wards = len(sorted_stats)
        avg_score = sum(s.fairness_score for s in sorted_stats) / total_wards if sorted_stats else 0
        problem_wards = sum(1 for s in sorted_stats if s.fairness_score < 60)

        summary_text = Text()
        summary_text.append(f"总科室数: {total_wards}\n", style="white")
        summary_text.append(f"平均公平性评分: {avg_score:.1f}\n", style="cyan")
        summary_text.append(f"问题科室 (<60分): {problem_wards}", style="red" if problem_wards > 0 else "green")

        panel = Panel(
            summary_text,
            title="[bold]摘要统计[/bold]",
            border_style="cyan",
        )
        self.console.print(panel)

    def _print_ward_ranking_table(self, sorted_stats: List[WardStats]):
        """输出科室公平性排名表"""
        table = Table(
            title="[bold]科室公平性评分排名[/bold]",
            show_header=True,
            header_style="bold magenta",
            title_style="bold cyan",
        )

        # 添加列
        table.add_column("排名", justify="center", style="cyan", width=6)
        table.add_column("科室", style="white", width=12)
        table.add_column("公平性评分", justify="center", width=12)
        table.add_column("连班问题", justify="center", width=10)
        table.add_column("夜班连续问题", justify="center", width=12)
        table.add_column("休息不均问题", justify="center", width=12)

        # 添加数据行
        for rank, stats in enumerate(sorted_stats, 1):
            score_color = self._get_score_color(stats.fairness_score)
            score_str = f"[{score_color}]{stats.fairness_score:.1f}[/{score_color}]"

            # 计算各类问题数量
            consecutive_count = len(stats.consecutive_shift_issues)
            night_count = len(stats.night_shift_issues)
            rest_count = len(stats.rest_day_variance) if isinstance(stats.rest_day_variance, dict) else 0

            # 问题数量用颜色标注
            consecutive_str = f"[red]{consecutive_count}[/red]" if consecutive_count > 0 else "[green]0[/green]"
            night_str = f"[red]{night_count}[/red]" if night_count > 0 else "[green]0[/green]"
            rest_str = f"[red]{rest_count}[/red]" if rest_count > 0 else "[green]0[/green]"

            table.add_row(
                f"{rank}",
                stats.ward_name,
                score_str,
                consecutive_str,
                night_str,
                rest_str,
            )

        self.console.print("\n")
        self.console.print(table)

    def _print_detailed_issues(self, sorted_stats: List[WardStats]):
        """输出详细问题面板"""
        self.console.print("\n[bold yellow]📋 详细问题分析[/bold yellow]\n")

        for stats in sorted_stats:
            if stats.fairness_score >= 80:
                # 高分科室简化显示
                continue

            ward_tree = Tree(
                f"[bold]{stats.ward_name}[/bold] "
                f"(评分: [{self._get_score_color(stats.fairness_score)}]{stats.fairness_score:.1f}[/{self._get_score_color(stats.fairness_score)}])"
            )

            # 连班问题
            if stats.consecutive_shift_issues:
                consecutive_branch = Tree("[yellow]🔗 连班异常[/yellow]")
                for issue in stats.consecutive_shift_issues[:5]:  # 最多显示5条
                    shift_name = self.SHIFT_NAME_MAP.get(issue.shift_type, str(issue.shift_type))
                    consecutive_branch.add(
                        f"[red]{issue.nurse}[/red]: "
                        f"{issue.start_date} ~ {issue.end_date} "
                        f"({shift_name} × {issue.consecutive_days}天)"
                    )
                if len(stats.consecutive_shift_issues) > 5:
                    consecutive_branch.add(f"... 还有 {len(stats.consecutive_shift_issues) - 5} 条问题")
                ward_tree.add(consecutive_branch)

            # 夜班连续问题
            if stats.night_shift_issues:
                night_branch = Tree("[magenta]🌙 夜班连续异常[/magenta]")
                for issue in stats.night_shift_issues[:5]:
                    night_branch.add(
                        f"[red]{issue.nurse}[/red]: "
                        f"{issue.start_date} ~ {issue.end_date} "
                        f"(连续 {issue.consecutive_nights} 晚)"
                    )
                if len(stats.night_shift_issues) > 5:
                    night_branch.add(f"... 还有 {len(stats.night_shift_issues) - 5} 条问题")
                ward_tree.add(night_branch)

            # 休息不均问题
            rest_issues = stats.rest_day_variance
            if isinstance(rest_issues, dict) and rest_issues:
                rest_branch = Tree("[blue]😴 休息天数不均[/blue]")
                for nurse, issue in list(rest_issues.items())[:5]:
                    rest_branch.add(
                        f"[red]{nurse}[/red]: "
                        f"休息 {issue.rest_days} 天 (方差 {issue.variance:.2f})"
                    )
                if len(rest_issues) > 5:
                    rest_branch.add(f"... 还有 {len(rest_issues) - 5} 条问题")
                ward_tree.add(rest_branch)

            # 只为有问题的科室显示面板
            has_issues = (
                len(stats.consecutive_shift_issues) > 0
                or len(stats.night_shift_issues) > 0
                or (isinstance(rest_issues, dict) and len(rest_issues) > 0)
            )

            if has_issues:
                panel = Panel(
                    ward_tree,
                    title=f"[bold]{stats.ward_name} 问题详情[/bold]",
                    border_style=self._get_score_color(stats.fairness_score),
                )
                self.console.print(panel)

    def render_score_bar(self, score: float, width: int = 20) -> str:
        """
        生成 ASCII 评分进度条

        Args:
            score: 评分 (0-100)
            width: 进度条宽度

        Returns:
            str: ANSI 彩色进度条字符串
        """
        filled = int(score / 100 * width)
        empty = width - filled
        color = self._get_score_color(score)

        bar = f"[{color}]{'█' * filled}[/{color}]{'░' * empty}"
        return f"{bar} {score:.0f}"

    def print_score_bar(self, score: float, label: str = "", width: int = 20):
        """打印评分进度条"""
        bar = self.render_score_bar(score, width)
        if label:
            self.console.print(f"{label}: {bar}")
        else:
            self.console.print(bar)


def create_reporter(ward_stats_list: List[WardStats], show_details: bool = True) -> CLIReporter:
    """
    创建 CLI 报告生成器的工厂函数

    Args:
        ward_stats_list: 科室统计结果列表
        show_details: 是否显示详细问题面板

    Returns:
        CLIReporter 实例
    """
    return CLIReporter(ward_stats_list, show_details)