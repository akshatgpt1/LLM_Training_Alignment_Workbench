# Project 1 — Implementation plan

## Milestone 1: Working data workbench (included)
- Dataset builder
- Rubric-based response annotation
- Pairwise preference ranking
- SQLite persistence
- Basic quality screening
- SFT and DPO-style exports

## Milestone 2: Annotation reliability
- Add annotator identities and blind response ordering
- Add second-review workflow
- Calculate Cohen's kappa for categorical labels / weighted agreement for ordinal scores
- Track rubric versions and adjudication outcomes

## Milestone 3: Model-assisted data generation
- Add optional local Ollama integration
- Generate multiple candidates for an instruction
- Keep generated content clearly marked as synthetic
- Require human review before training export

## Milestone 4: Training experiment
- Create train/validation/test split before training
- Fine-tune a small instruction model using LoRA/QLoRA if compute permits
- Evaluate on the same held-out prompts before and after fine-tuning
- Report exact model, dataset size, hyperparameters, metrics and limitations
