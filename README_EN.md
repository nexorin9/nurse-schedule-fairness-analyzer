# Nurse Schedule Fairness Analyzer

Automatically detects consecutive shifts, consecutive night shifts, and uneven rest days, outputting department fairness scores and adjustment suggestions for head nurses and nursing management.

## Features

- **Consecutive Shift Detection**: Automatically detects consecutive shifts (morning/afternoon/night) lasting more than 2 days
- **Consecutive Night Shift Detection**: Detects consecutive night shifts exceeding the threshold (default 4 days)
- **Uneven Rest Day Detection**: Calculates rest day variance to identify rest inequality issues
- **Comprehensive Scoring**: Weighted calculation of department fairness total score (0-100)
- **Multiple Output Formats**: Rich CLI colored report + HTML print version + JSON structured output

## Input Data Format

Supports CSV/Excel format HIS scheduling data with columns compatible with multiple naming conventions:

| Column (compatible) | Description |
|---------------------|-------------|
| nurse/护士姓名 | Nurse name |
| date/日期 | Schedule date |
| shift/班次 | Shift type: D=morning, A=afternoon, B=night |
| ward/科室 | Department name |

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv
```

### Output HTML Report

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv --output report.html
```

### Filter by Department

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv --ward 内科
```

### Custom Thresholds

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv --thresholds max_consecutive=3 max_night=5 rest_variance=3
```

### JSON Structured Output

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv --json-output result.json
```

### Show Configuration

```bash
python -m nurse_schedule_fairness_analyzer --input data/sample_schedule.csv --show-config
```

### Batch Analysis

```bash
python -m nurse_schedule_fairness_analyzer --batch ./schedules/
```

## Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| --input | Input CSV file path (required) | - |
| --output | Output HTML report path | - |
| --ward | Filter by department | All departments |
| --thresholds | Threshold configuration | Default values |
| --json-output | JSON output path | - |
| --config | Config file path | - |
| --verbose | Show detailed logs | False |
| --batch | Batch analysis directory | - |
| --multi-ward | Multi-department aggregation | - |
| --export-csv | Export issue list CSV | - |
| --markdown | Output Markdown report | - |

## Project Structure

```
nurse-schedule-fairness-analyzer/
├── README.md
├── README_EN.md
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

## Fairness Scoring Explanation

Score range 0-100, higher score indicates fairer scheduling:

| Score Range | Grade | Description |
|-------------|-------|-------------|
| 80-100 | Excellent | Fair scheduling, no obvious anomalies |
| 60-79 | Good | Minor issues, acceptable |
| 40-59 | Fair | Noticeable issues, adjustment recommended |
| 0-39 | Poor | Serious issues, immediate optimization needed |

## Adjustment Suggestions

The analyzer generates specific adjustment suggestions based on detected issues, for example:
- Suggest adjusting nurse Zhang's 2024-01-15 shift from night to morning
- Suggest swapping nurse Li's and Wang's shifts on 2024-01-20 and 2024-01-22

## Tech Stack

- Python 3.8+
- pandas >= 2.0 (data processing)
- rich >= 0.28 (CLI colored output)
- jinja2 >= 3.0 (HTML template rendering)
- pytest >= 7.0 (testing)

## License

MIT License