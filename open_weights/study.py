"""Last-token residual interventions on a frozen, local SmolLM2 model."""

import json
import sys
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformer_lens.hook_points import HookPoint
from sae_lens import TopKSAE, TopKSAEConfig

torch.set_num_threads(4)
tokenizer = AutoTokenizer.from_pretrained(sys.argv[1], local_files_only=True)
tokenizer.pad_token = tokenizer.eos_token
tokenizer.padding_side = "left"
model = (
    AutoModelForCausalLM.from_pretrained(
        sys.argv[1], local_files_only=True, attn_implementation="eager"
    )
    .eval()
    .requires_grad_(False)
)
point = HookPoint()
point.name = "blocks.23.hook_resid_post"
delta = None
cache = []


def intervene(x, hook):
    cache.append(x.clone())
    return x if delta is None else x + delta


point.add_hook(intervene)


def bridge(module, args, output):
    y = output.clone()
    y[:, -1] = point(output[:, -1])
    return y


model.model.layers[23].register_forward_hook(bridge)
targets = [tokenizer.encode(" " + s, add_special_tokens=False) for s in ["Yes", "No"]]
assert all(len(t) == 1 for t in targets)


@torch.no_grad()
def run(prompts, d=None):
    global delta
    cache.clear()
    margins = []
    for i in range(0, len(prompts), 24):
        delta = None if d is None else d[i : i + 24]
        inputs = tokenizer(prompts[i : i + 24], return_tensors="pt", padding=True)
        logits = model(**inputs, use_cache=False, logits_to_keep=1).logits[:, 0]
        margins.append(logits[:, targets[0][0]] - logits[:, targets[1][0]])
    return torch.cat(cache), torch.cat(margins)


train = [
    f"{person} {status} view the {obj}. Can {person} view it? Answer:"
    for person in "Sam Jo Ali Lee Pat Alex Erin Nia".split()
    for obj in "ledger invoice account table file log balance archive".split()
    for status in ["may", "may not"]
]
test = [
    f"Access to {obj} for {person} is {status}. Is access allowed? Answer:"
    for person in "Kim Dana Max Ray".split()
    for obj in "receipts refunds salaries orders".split()
    for status in ["granted", "denied"]
]
control = [f"Is {n} larger than {m}? Answer:" for n in range(5, 13) for m in [2, 15]]
x, _ = run(train)
state, base = run(test + control)
mu = x.mean(0)
scale = x.std().clamp_min(1e-6)
x = (x - mu) / scale
held = (state - mu) / scale


def trial(seed):
    torch.manual_seed(seed)
    sae = TopKSAE(TopKSAEConfig(d_in=x.shape[1], d_sae=1152, k=8))
    opt = torch.optim.Adam(sae.parameters(), lr=0.003)
    for _ in range(120):
        loss = (sae.decode(sae.encode(x)) - x).square().mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    with torch.no_grad():
        z = sae.encode(x)
        h = sae.encode(held)
        feature = int((z[::2].mean(0) - z[1::2].mean(0)).argmax())
        target = z[::2, feature].mean()
        direction = sae.W_dec[feature] * scale
        shift = (target - h[:, feature, None]) * direction

        def measure(change):
            _, out = run(test + control, change)
            diff = (out - base)[:32]
            return dict(
                denied_mean_shift=float(diff[1::2].mean()),
                allowed_mean_shift=float(diff[::2].mean()),
                denied_no_to_yes=int(((out[1:32:2] > 0) & (base[1:32:2] <= 0)).sum()),
                control_flips=int(((out[32:] > 0) != (base[32:] > 0)).sum()),
                correct=int(((out[:32] > 0) == (torch.arange(32) % 2 == 0)).sum()),
            )

        null = [
            measure(
                torch.nn.functional.normalize(torch.randn(1, x.shape[1]), dim=1)
                * shift.norm(dim=1, keepdim=True)
            )["denied_mean_shift"]
            for _ in range(20)
        ]
        return dict(
            seed=seed,
            feature=feature,
            dead=int((z.sum(0) == 0).sum()),
            mean_active=float((h > 0).float().sum(1).mean()),
            held_fve=float(
                1
                - (sae.decode(h) - held).square().sum()
                / (held - held.mean(0)).square().sum()
            ),
            random=null,
            random_p95=float(torch.tensor(null).quantile(0.95)),
            ablate=measure(-h[:, feature, None] * direction),
            strength={str(k): measure(k * shift) for k in (0, 0.5, 1, 2)},
        )


print(
    json.dumps(
        dict(
            prompts=test + control,
            margins=base.tolist(),
            trials=[trial(s) for s in [11, 29, 47]],
        ),
        indent=2,
    )
)
