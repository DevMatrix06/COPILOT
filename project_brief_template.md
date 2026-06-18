# Project Brief — SAE Feature Universality Across LLMs

> **This file is the single source of truth for the project.**
> It is read by every agent before acting. Edit only via PR, never directly.

---

## Project Overview

**Title:** Sparse Autoencoder Feature Universality Across Large Language Models

**Duration:** 2 years (June 2026 – June 2028)

**Institution:** [Your Institution]

**Researcher:** [Your Name]

**Supervisor:** [Supervisor Name]

---

## Research Question

Do sparse autoencoders (SAEs) trained on different LLMs learn the same underlying features, and if so, to what extent does universality depend on model architecture, scale, and SAE training hyperparameters?

---

## Claimed Contributions

### Contribution 1 — Optimal-Assignment Feature Matching vs Greedy Baseline
We propose using the Hungarian algorithm (optimal assignment) for cross-model SAE feature matching, and demonstrate it achieves higher matching accuracy than the standard greedy cosine-similarity baseline. We quantify the gap across multiple model pairs.

**Status:** [ ] Not started / [ ] In progress / [x] Complete

### Contribution 2 — Effect of SAE Training Hyperparameters on Measured Universality
We perform a systematic ablation of key SAE training hyperparameters (L1 penalty, dictionary size, training steps, learning rate) and measure how each affects the computed universality score between two fixed model checkpoints.

**Status:** [ ] Not started / [ ] In progress / [ ] Complete

### Contribution 3 — Universality vs Model Scale Using Pythia and Gemma Scope Pretrained SAEs
Using publicly available pretrained SAEs from Pythia (EleutherAI) and Gemma Scope (Google DeepMind), we measure how feature universality varies with model scale (number of parameters), controlling for SAE architecture.

**Status:** [ ] Not started / [ ] In progress / [ ] Complete

---

## Milestones

| # | Milestone | Target Date | Status |
|---|-----------|-------------|--------|
| 1 | Literature review & environment setup | 2026-07-15 | In Progress |
| 2 | Implement feature matching algorithms (greedy + optimal) | 2026-08-31 | Not Started |
| 3 | Initial experiments: Pythia SAE pairs | 2026-10-15 | Not Started |
| 4 | Hyperparameter ablation study | 2026-11-30 | Not Started |
| 5 | Gemma Scope scale experiments | 2027-01-15 | Not Started |
| 6 | Write-up, evaluation, and submission | 2027-02-28 | Not Started |

---

## Current Hypotheses

1. Optimal-assignment matching will show 5-15% higher matching accuracy than greedy on most model pairs.
2. Universality is robust to moderate changes in SAE dictionary size but sensitive to L1 penalty.
3. Universality increases monotonically with model scale within the same model family (Pythia).

---

## Open Questions

- How to define a principled universality metric that is invariant to SAE dictionary size?
- Do features that are universal across models correspond to known human-interpretable concepts?
- Is there a minimum model scale below which universality breaks down entirely?
- How to handle polysemantic features in the matching procedure?

---

## Known Risks

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| Pretrained SAEs for target models are unavailable | Low | Gemma Scope and Pythia SAEs are publicly released |
| GPU compute insufficient for large-scale experiments | Medium | Use Kaggle free GPU quota; prioritize smaller Pythia variants first |
| Universality scores are too low to support our claims | Medium | Define contribution around characterizing the null result |
| Hungarian algorithm too slow for large dictionaries | Low | Use approximate matching for dictionaries > 16k features |

---

## Key Papers

- [To be populated by the paper scout agent]

---

## Decisions Log

*Accepted suggestions are appended here automatically as PRs.*

<!-- DECISIONS_LOG_START -->
<!-- DECISIONS_LOG_END -->

---

## Eval Baselines

| Metric | Baseline (Greedy) | Our Method (Optimal) | Delta |
|--------|-------------------|----------------------|-------|
| matching_accuracy | TBD | TBD | TBD |
| universality_score | TBD | TBD | TBD |

---

*Last updated by:* [agent/human]
*Last updated at:* [timestamp]
