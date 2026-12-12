
# LLM Rubric Evaluation Harness

A lightweight Python framework for evaluating Large Language Model (LLM) responses using structured evaluation rubrics, reference answers, instruction checks and automated quality reports.

## Features

- Instruction compliance checks.
- Required terminology validation.
- Reference-answer vocabulary coverage.
- Potential unsupported numerical claim detection.
- Weighted response scoring.
- JSON evaluation report generation.
- JSONL dataset support.
- No external dependencies.

## Technology

- Python 3.8+
- JSON
- JSONL
- Python standard library

## Repository Structure

```text
llm-rubric-eval-harness/
├── evaluate_responses.py
├── eval_dataset.jsonl
├── requirements.txt
├── README.md
├── .gitignore
└── reports/
    └── .gitkeep
```

## Getting Started

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/llm-rubric-eval-harness.git
```

Enter the project directory:

```bash
cd llm-rubric-eval-harness
```

Run the evaluator:

```bash
python evaluate_responses.py
```

Specify a custom dataset:

```bash
python evaluate_responses.py my_dataset.jsonl
```

Specify a custom report destination:

```bash
python evaluate_responses.py eval_dataset.jsonl --output reports/my_report.json
```

## Evaluation Methodology

The initial evaluator uses three weighted dimensions:

| Dimension | Default Weight |
|---|---:|
| Instruction compliance | 35% |
| Reference vocabulary coverage | 45% |
| Response quality | 20% |

The overall score is calculated using the configured weights.

## Important Limitations

This is a baseline evaluation harness, not a complete semantic evaluation or hallucination detection system.

- Vocabulary coverage does not establish factual correctness.
- Numerical differences are flagged as potential issues, not proven hallucinations.
- Required-term matching is case-insensitive substring matching.
- Response quality checks are heuristic.
- Scores should not be interpreted as definitive measures of model intelligence or alignment.

## Future Development

- Semantic similarity evaluation.
- Claim-level factual verification.
- Human evaluation workflows.
- CSV report export.
- Inter-model benchmarking.
- Reproducible evaluation experiments.

## License

MIT License
