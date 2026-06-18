"""
Placeholder eval: Universality Score
Measures what fraction of features are 'universal' across two SAE checkpoints,
using cosine similarity thresholds.

Usage:
    python evals/run_universality_score.py --output /path/to/metrics.json

Expected output JSON format:
    {"universality_score": 0.61, "threshold_0.5": 0.38, "threshold_0.8": 0.19}
"""
import argparse
import json
import random

parser = argparse.ArgumentParser()
parser.add_argument('--output', required=True, help='Path to write metrics JSON')
args = parser.parse_args()

# --- Replace this block with real implementation ---
# from src.universality import compute_universality_score
# sae_a = load_sae('pythia-70m', layer=6)
# sae_b = load_sae('pythia-160m', layer=6)
# score = compute_universality_score(sae_a, sae_b, threshold=0.7)

# Placeholder: random result for scaffold
universality_score = round(random.uniform(0.55, 0.70), 4)

metrics = {
    "universality_score": universality_score,
    "threshold_0.5": round(universality_score + 0.10, 4),
    "threshold_0.8": round(universality_score - 0.15, 4),
}

with open(args.output, 'w') as f:
    json.dump(metrics, f)

print(f"Universality score: {universality_score}")
