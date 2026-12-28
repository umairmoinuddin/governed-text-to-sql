# Can a sparse intervention change a permission judgment?

[Source](study.py) · [Per-seed measurements and test prompts](study.json) · [Frozen environment](requirements.txt)

**Result.** On a forced Yes/No choice the unmodified model answered all 32 access questions correctly. Clamping one feature changed two of 16 denied prompts to Yes in each run. Application code must enforce authorization. No query or access request runs here.

| SAE seed | Inactive features out of 1,152 | Held-out variance explained | Mean denied logit shift | Random p95 |
|---|---:|---:|---:|---:|
| 11 | 1,040 | −0.597 | +0.094 | +0.014 |
| 29 | 1,051 | −0.545 | +0.072 | +0.018 |
| 47 | 1,055 | −0.589 | +0.097 | +0.027 |

**Interpretation.** Negative variance explained means reconstruction on the combined test and control set was worse than predicting the held-out mean. The changes show sensitivity to an intervention. They do not identify a stable permission circuit or establish monosemanticity. The 16 unrelated numerical prompts had no binary flips at unit strength. This small control cannot rule out broader damage.

## Design

Freeze [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M/tree/93efa2f097d58c2a74874c7e644dbc9b0cee75a2). A TransformerLens HookPoint bridges the Hugging Face decoder output after block 23 (zero based) at the final prompt token. Fit a separate SAELens top-8 dictionary on 128 paired permission statements per seed using a reconstruction loss. Select the latent with the largest mean permitted-minus-denied activation on training data only.

On a different template, names and resources, compare the Yes minus No next-token logit difference. Add only the selected decoder contribution needed to reach the permitted training mean, preserving the rest of the residual. Compare strengths 0, 0.5, 1 and 2, ablation and 20 norm-matched random directions per seed. The table is for strength 1. Random p95 is descriptive. All seeds share inputs and the same language model. This is a synthetic intervention study separate from the SQL classifier.

## Repeat from this folder

Use a fresh Python 3.12 environment. The lock file records the CPU experiment on macOS. Platform-specific packages may differ elsewhere. Only public safetensors and tokenizer files are needed.

```sh
python -m pip install -r requirements.txt
python -c "from huggingface_hub import snapshot_download; snapshot_download('HuggingFaceTB/SmolLM2-135M',revision='93efa2f097d58c2a74874c7e644dbc9b0cee75a2',allow_patterns=['config.json','tokenizer.json','tokenizer_config.json','special_tokens_map.json','model.safetensors'],local_dir='model')"
HF_HUB_OFFLINE=1 python study.py model > observed.json
```

Compare per-seed margins and flip counts. Top-k selection can vary across hardware. Keep the model directory out of version control.
