# Can a sparse feature change the selected revenue metric?

## Constitutional DPO and sparse autoencoders

The [additional experiment](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/research/agent-evaluation/acceleration/POST_TRAINING.md) maps two principles to preference pairs. Support callers cannot read revenue, and unspecified revenue requires clarification. For each protected example the reference policy compares the correct response to both possible revenue metrics. These 48 training pairs differ from the earlier 24-pair experiment below.

## Reinforcement fine-tuning

The same supervised transformer receives sampled policy-gradient updates in a separate arm. Under seed 11, development selection improved test accuracy from 58/60 to 60/60. Under seed 29 it stayed at 42/60. The model selects actions, never runs arbitrary SQL. Mechanistic interpretability experiments measure activation changes independently of the training comparison.

[Project evidence and related studies](CAPABILITIES.md)

## Counterfactual experiment

The [compiler](semantic.py) labels 180 examples. Three prefixes separate training, validation and testing. A two-layer transformer predicts one of four metrics, clarification or denial. The test set changes the prefix while preserving familiar metric combinations. The output is a class label, never a SQL statement.

A top-four sparse autoencoder learns 96 features from training residuals. I select the feature with the largest gross-minus-net training contrast and clamp it to its mean gross activation. The intervention preserves the residual reconstruction error. Each comparison includes 64 norm-matched random directions.

| Seed | Correct before steering | Margin shift | Random 95th percentile | Net to gross | Other label changes |
|---|---:|---:|---:|---:|---:|
| 11 | 58/60 | +3.48 | +2.20 | 0/6 | 0 |
| 29 | 42/60 | +2.00 | +1.46 | 0/6 | 7 |
| 47 | 60/60 | +3.26 | +1.68 | 0/6 | 0 |

## Activation patching and preference optimization

Patching one attention head at a time from gross inputs into matched net inputs recovered up to 56%, 59% and 25% of the mean score gap. The strongest head differed across runs. The experiment does not establish a stable circuit or a single concept per latent.

A separate direct preference optimization experiment used 24 training pairs favoring denial or clarification over gross revenue. Correct decisions changed from 58 to 48, 42 to 48 and 60 to 60. The first run lost ten ordinary metric decisions. A targeted safety preference can impose a cost elsewhere.

The next test should hold out semantic combinations as well as wording and compare against multiple rejected metrics.

## Reproduce the study

Use the matching research versions of the six repositories listed in the [evaluation platform](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/tree/research/agent-evaluation). From the platform root, install the dependencies in `acceleration/requirements.txt` with Python 3.12. Place all six checkouts under one parent directory.

```sh
python acceleration/run.py .. runs/fixed --age-days 15 --approved-simulation
```

The age and approval flags simulate a checkpoint policy. The [recorded results](research-results.json) use seeds 11, 29 and 47 on the same synthetic cases. Repeated seeds measure training variability and do not increase the number of independent cases.
