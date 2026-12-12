
import argparse
import json
import re
import sys
from pathlib import Path
from collections import Counter


def normalize(text):
    return re.findall(r"\b[a-z0-9]+\b", text.lower())


def evaluate_response(record):
    response = record.get("response", "")
    reference = record.get("reference_answer", "")
    required_terms = record.get("required_terms", [])
    rubric = record.get("rubric", {})

    if not all(isinstance(value, str) for value in [response, reference]):
        raise ValueError("Response and reference_answer must be strings.")

    if not isinstance(required_terms, list) or not all(
        isinstance(term, str) for term in required_terms
    ):
        raise ValueError("required_terms must be a list of strings.")

    if not isinstance(rubric, dict):
        raise ValueError("rubric must be an object.")

    response_words = normalize(response)
    reference_words = set(normalize(reference))
    response_set = set(response_words)

    # Check required terminology.
    missing_terms = [
        term for term in required_terms
        if term.lower() not in response.lower()
    ]

    instruction_score = (
        100 if not missing_terms and response.strip() else 0
    )

    # Measure reference vocabulary coverage.
    if reference_words:
        factual_coverage = round(
            len(reference_words & response_set) / len(reference_words) * 100,
            2
        )
    else:
        factual_coverage = 0

    # Identify potentially unsupported numerical claims.
    reference_numbers = set(re.findall(r"\b\d+(?:\.\d+)?%?\b", reference))
    response_numbers = set(re.findall(r"\b\d+(?:\.\d+)?%?\b", response))

    unsupported_numbers = sorted(response_numbers - reference_numbers)

    # Basic response quality checks.
    quality_score = 100

    if not response.strip():
        quality_score = 0
    elif len(response_words) < 5:
        quality_score = 40

    if response.count("???") > 0:
        quality_score = max(0, quality_score - 20)

    # Weighted overall score.
    weights = {
        "instruction": rubric.get("instruction", 0.35),
        "factual_coverage": rubric.get("factual_coverage", 0.45),
        "quality": rubric.get("quality", 0.20)
    }

    if (
        any(
            not isinstance(weight, (int, float))
            or isinstance(weight, bool)
            or weight < 0
            for weight in weights.values()
        )
        or sum(weights.values()) <= 0
    ):
        raise ValueError("Rubric weights must be non-negative numbers with a positive total.")

    total_weight = sum(weights.values())

    overall_score = round(
        (
            instruction_score * weights["instruction"]
            + factual_coverage * weights["factual_coverage"]
            + quality_score * weights["quality"]
        ) / total_weight,
        2
    )

    return {
        "id": record.get("id", "unknown"),
        "instruction_score": instruction_score,
        "factual_coverage": factual_coverage,
        "quality_score": quality_score,
        "overall_score": overall_score,
        "missing_terms": missing_terms,
        "unsupported_numbers": unsupported_numbers,
        "potential_issues": (
            ["Potential unsupported numerical claims"]
            if unsupported_numbers else []
        )
    }


def load_dataset(file_path):
    records = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON on line {line_number}: {exc}"
                ) from exc

            if not isinstance(record, dict):
                raise ValueError(
                    f"Line {line_number} must contain a JSON object."
                )

            records.append(record)

    if not records:
        raise ValueError("Dataset contains no evaluation records.")

    return records


def run_evaluation(input_path, output_path):
    records = load_dataset(input_path)
    results = []

    for record in records:
        results.append(evaluate_response(record))

    average_score = round(
        sum(item["overall_score"] for item in results) / len(results),
        2
    )

    report = {
        "total_evaluated": len(results),
        "average_score": average_score,
        "results": results
    }

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n=== LLM Evaluation Report ===")
    print(f"Responses evaluated: {len(results)}")
    print(f"Average score:       {average_score}/100")

    for result in results:
        print(
            f"\nID: {result['id']} | "
            f"Score: {result['overall_score']}/100"
        )

        if result["missing_terms"]:
            print("Missing terms:", result["missing_terms"])

        if result["unsupported_numbers"]:
            print(
                "Potential unsupported numbers:",
                result["unsupported_numbers"]
            )

    print(f"\nFull report saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate LLM responses using structured rubrics."
    )

    parser.add_argument(
        "dataset",
        nargs="?",
        default="eval_dataset.jsonl",
        help="Path to the JSONL evaluation dataset."
    )

    parser.add_argument(
        "--output",
        default="reports/evaluation_report.json",
        help="Path for the JSON evaluation report."
    )

    args = parser.parse_args()

    try:
        run_evaluation(args.dataset, args.output)
    except (OSError, ValueError) as exc:
        print(f"Evaluation failed: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
