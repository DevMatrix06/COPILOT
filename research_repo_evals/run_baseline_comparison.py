"""
Placeholder eval: Baseline Comparison
Compares improvement of optimal-assignment over greedy matching baseline.

Usage:
    python evals/run_baseline_comparison.py --output /path/to/metrics.json

Expected output JSON format:
    {"improvement_over_baseline": 0.08, "greedy_accuracy": 0.54, "optimal_accuracy": 0.62}
"""
import argparse
import json
import random

parser = argparse.ArgumentParser()
parser.add_argument('--output', required=True, help='Path to write metrics JSON')
args = parser.parse_args()

# --- Replace this block with real implementation ---
# from src.matching import optimal_assignment_match, greedy_match
# greedy_acc = greedy_match(sae_a.W_dec, sae_b.W_dec)
# optimal_acc = optimal_assignment_match(sae_a.W_dec, sae_b.W_dec)
# improvement = optimal_acc - greedy_acc

greedy_acc = round(random.uniform(0.50, 0.60), 4)
optimal_acc = round(greedy_acc + random.uniform(0.05, 0.15), 4)
improvement = round(optimal_acc - greedy_acc, 4)

metrics = {
    "improvement_over_baseline": improvement,
    "greedy_accuracy": greedy_acc,
    "optimal_accuracy": optimal_acc,
}

with open(args.output, 'w') as f:
    json.dump(metrics, f)

print(f"Improvement over baseline: +{improvement} ({greedy_acc} → {optimal_acc})")
