"""
Placeholder eval: Feature Matching Accuracy
Compares optimal-assignment vs greedy matching accuracy on two SAE dictionaries.

Usage:
    python evals/run_feature_matching.py --output /path/to/metrics.json

Expected output JSON format:
    {"matching_accuracy": 0.62, "n_features_matched": 256}
"""
import argparse
import json
import random

parser = argparse.ArgumentParser()
parser.add_argument('--output', required=True, help='Path to write metrics JSON')
args = parser.parse_args()

# --- Replace this block with real implementation ---
# from src.matching import optimal_assignment_match, greedy_match
# sae_a = load_sae('pythia-70m', layer=6)
# sae_b = load_sae('pythia-160m', layer=6)
# accuracy = optimal_assignment_match(sae_a.W_dec, sae_b.W_dec)

# Placeholder: random result for scaffold
matching_accuracy = round(random.uniform(0.55, 0.70), 4)
n_features = 256

metrics = {
    "matching_accuracy": matching_accuracy,
    "n_features_matched": n_features,
}

with open(args.output, 'w') as f:
    json.dump(metrics, f)

print(f"Feature matching accuracy: {matching_accuracy}")
