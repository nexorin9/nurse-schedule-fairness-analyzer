# 护理排班公平性量化分析器

自动检测连班数、夜班连续天数、休息天数不均等，输出科室排班公平性评分和调整建议，供护士长和护理部使用。

## 功能特性

- **连班检测**：自动检测连续两天以上同班次（早班/中班/夜班）
- **夜班连续检测**：检测连续夜班超过阈值（默认4天）的情况
- **休息天数不均检测**：计算休息天数方差，识别休息不均等问题
- **综合评分**：加权计算科室公平性总分（0-100分）
- **多格式输出**：Rich CLI 彩色报告 + HTML 打印版 + JSON 结构化输出

## 输入数据格式

支持 CSV/Excel 格式的 HIS 排班数据，列名兼容多种格式：

| 列名（兼容） | 说明 |
|-------------|------|
| nurse/护士姓名 | 护士姓名 |
| date/日期 | 排班日期 |
| shift/班次 | 班次类型：D=早班，A=中班，B=夜班 |
| ward/科室 | 科室名称 |

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv
```

### 输出 HTML 报告

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv --output report.html
```

### 按科室过滤

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv --ward 内科
```

### 自定义阈值

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv --thresholds max_consecutive=3 max_night=5 rest_variance=3
```

### JSON 结构化输出

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv --json-output result.json
```

### 显示配置

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv --show-config
```

### 批量分析

```bash
python -m nurse_schedule_fairness_analyzer --batch ./schedules/
```

## 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| --input | 输入 CSV 文件路径（必选） | - |
| --output | 输出 HTML 报告路径 | - |
| --ward | 指定科室过滤 | 全部科室 |
| --thresholds | 阈值配置 | 默认值 |
| --json-output | JSON 输出路径 | - |
| --config | 配置文件路径 | - |
| --verbose | 显示详细日志 | False |
| --batch | 批量分析目录 | - |
| --multi-ward | 多科室聚合 | - |
| --export-csv | 导出问题清单 CSV | - |
| --markdown | 输出 Markdown 报告 | - |

## 项目结构

```
nurse-schedule-fairness-analyzer/
├── README.md
├── requirements.txt
├── .gitignore
├── buymeacoffee.png
├── src/
│   ├── __init__.py
│   ├── __main__.py
│   ├── main.py
│   ├── schedule_models.py
│   ├── data_adapter.py
│   ├── fairness_score.py
│   ├── cli_reporter.py
│   ├── html_reporter.py
│   ├── json_reporter.py
│   ├── markdown_reporter.py
│   ├── adjustment_suggester.py
│   ├── validators.py
│   ├── exporters.py
│   ├── logger.py
│   └── rules/
│       ├── __init__.py
│       ├── consecutive_shifts.py
│       ├── night_shift.py
│       └── rest_day.py
├── templates/
│   └── report.html.jinja2
├── data/
│   └── sample_schedule.csv
├── config/
│   └── default_thresholds.json
├── tests/
│   ├── test_data_adapter.py
│   ├── test_consecutive_shifts.py
│   ├── test_night_shift.py
│   ├── test_rest_day.py
│   ├── test_fairness_score.py
│   └── test_integration.py
├── benchmarks/
│   └── benchmark.py
└── bin/
    └── nurse-fairness.py
```

## 公平性评分说明

评分范围 0-100 分，分数越高表示排班越公平：

| 分数段 | 等级 | 说明 |
|--------|------|------|
| 80-100 | 优 | 排班公平，无明显异常 |
| 60-79 | 良 | 有轻微问题，可接受 |
| 40-59 | 中 | 存在较明显问题，建议调整 |
| 0-39 | 差 | 问题严重，需要立即优化 |

## 调整建议

分析器会根据检测到的问题生成具体调整建议，例如：
- 建议将护士张某的 2024-01-15 班次从夜班调整为早班
- 建议护士李某与王某对调 2024-01-20 和 2024-01-22 的班次

## 技术栈

- Python 3.8+
- pandas >= 2.0（数据处理）
- rich >= 0.28（CLI 彩色输出）
- jinja2 >= 3.0（HTML 模板渲染）
- pytest >= 7.0（测试）

## 许可证

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |