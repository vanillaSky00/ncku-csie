# HW4 反思報告

> 1–2 頁。每題數句即可。

## 1. 我如何判斷「記憶有效」？這個指標為何不可被作弊？
（提示：benchmark 的 Recall@k / MRR 是固定語料、固定標準答案，可客觀重跑。）

I judge memory effectiveness by whether the system retrieves the correct stored
observation for a new query before the agent answers. The main metrics are
Recall@5, MRR, and nDCG@5. Recall@5 measures whether the right memory appears in
the top five results; MRR measures whether it appears near rank 1; nDCG@5 also
penalizes lower-ranked or incomplete hits.

These metrics are hard to fake because the benchmark uses fixed corpus files,
fixed query files, and fixed gold `relevant_ids`. The benchmark also writes to a
temporary memory file, so the result is not affected by my personal PI memory
file. Anyone can rerun the same command and compare the same scores.

## 2. 我的 benchmark 分數
- 純 BM25：Recall@5 = 0.810，MRR = 0.810，nDCG@5 = 0.802
- （若做任務二 hybrid）改進後：not claimed as embedding hybrid; deterministic overlap mode matched BM25
- 哪幾題純 BM25 接不到？為什麼？（提示：語義/跨語言落差）

Pure BM25 on the default benchmark:

- Recall@5 = 0.810
- MRR = 0.810
- nDCG@5 = 0.802

Pure BM25 on the large benchmark:

- Recall@5 = 0.838
- MRR = 0.826
- nDCG@5 = 0.795

I do not claim an embedding-hybrid improvement in the reported score. I kept the
standard BM25 path as the authoritative benchmark path. The optional hybrid
hook currently uses deterministic tag/entity overlap and matched the BM25
scores, so it is not evidence of semantic improvement.

The small benchmark misses include queries about uploaded picture size, weekly
team sync, gradual feature rollout, and code style verification. The large
benchmark has total misses such as package manager, uploaded picture size, and
payment provider. These failures are mostly vocabulary mismatch: the query uses
terms that do not lexically overlap enough with the memory text. Some large-set
losses are also partial-recall cases where a query has two relevant memories
but BM25 only retrieves one of them in the top five.

## 3. 系統哪些部分是確定性的、哪些是機率性的？為什麼這樣切？

The deterministic parts are tokenization, BM25 scoring, JSON persistence,
SHA-256 deduplication, scoped conflict replacement, retrieval ordering, and
token-budget-based injection. These pieces must be deterministic because they
are tested by unit tests and benchmark metrics.

The probabilistic part is the agent/model that decides what to say and whether
to call the `remember` tool during a PI session. In a full mem0-style system,
LLM-based fact extraction could also be probabilistic. I kept that extraction
boundary replaceable, but the current homework implementation uses explicit
remember cues and deterministic storage so the core behavior remains verifiable.

## 4. 注入的 token 預算我設多少？太多 / 太少各有什麼代價？

The default injection budget is 2000 estimated tokens. This is large enough to
include several relevant memories, but still small compared with the full model
context window.

If the budget is too small, the correct memory may be retrieved but not injected
into the agent context. That becomes a silent failure. If the budget is too
large, stale or weakly related memories can distract the model and waste context
that should be used for the current task.

## 5. 我的記憶外掛和 `/compact` 是互補還是競爭？

They are complementary. `/compact` summarizes the current conversation so the
same session can continue with fewer tokens. My memory harness stores selected
observations on disk so future sessions can retrieve them.

In other words, `/compact` helps with short-term conversation compression, while
this assignment's memory layer helps with cross-session recall. A good agent can
use both: compact the current session when it gets long, and store durable
project conventions for later sessions.

## 6. 我的自動記憶系統 vs 人工手寫 `PROGRESS.md`，各有何優缺點？何時寧可手寫？

The automatic memory system is useful for small durable facts, preferences, and
project conventions because the agent can retrieve them exactly when they are
relevant. It is also searchable and can be injected within a token budget.

`PROGRESS.md` is better for human-readable project status, major decisions,
milestones, and longer explanations. It is easier for teammates to review and
edit manually. I would prefer `PROGRESS.md` when the information is important
enough to be maintained by humans, such as release status, migration plans, or
open blockers. I would prefer automatic memory for smaller facts like "use
pnpm", "commit messages use Conventional Commits", or "ask Alice before changing
the design system".

## 7. 環境記錄
- Python / 模型 / context size / 後端 / VRAM：

I rented a Google Cloud T4 GPU instance for a short time, and served the local model through a FastAPI API.

Python 3.12.0 <br>
model: Zephyr-7B-Beta <br>
Backend: Hugging Face Transformers with BitsAndBytes 4-bit quantization (`load_in_4bit=True`, NF4 quantization, double quantization, and `torch.bfloat16` compute dtype) <br>

```python
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
)

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    dtype=torch.bfloat16,
    quantization_config=bnb_config,
)
```
```
Model: HuggingFaceH4/zephyr-7b-beta
config.max_position_embeddings: 32768
config.sliding_window: 4096
tokenizer.model_max_length: 1000000000000000019884624838656

[Before loading model]
GPU: Tesla T4
Total VRAM: 14.56 GB
Free VRAM: 14.46 GB
Used VRAM: 0.10 GB
PyTorch allocated: 0.00 GB
PyTorch reserved: 0.00 GB

```

```
[After loading 4-bit model]
GPU: Tesla T4
Total VRAM: 14.56 GB
Free VRAM: 10.47 GB
Used VRAM: 4.09 GB
PyTorch allocated: 3.85 GB
PyTorch reserved: 3.98 GB
```

- 任務二做了哪一項，怎麼設計：privacy filtering and conflict detection.


I designed this as a deterministic mem0-style add pipeline. The system first
filters privacy risk before any memory is written, then normalizes scope and
checks whether the new fact should update an old fact. This keeps the memory
file useful while avoiding two common problems: storing secrets forever and
injecting stale contradictory memories later.

For privacy filtering, `memory/schema.py` redacts common credential patterns
such as `sk-...`, GitHub tokens, Slack tokens, AWS access keys, bearer tokens,
private keys, payment-card-like numbers, and assignments like `password=...`,
`token=...`, `secret=...`, or `api_key=...`. If the observation is only a
secret, the harness skips it and returns `False`. If the observation contains
useful context plus a secret, it stores the useful context with the secret
replaced by `[REDACTED]` and records `privacy.redacted` plus reason metadata.

For conflict detection, I use explicit conflict slots instead of broad tags.
Normal tags such as `backend` or `security` remain retrieval tags and do not
delete anything. A caller can pass `conflict_key="package-manager"` or tag a
memory with `conflict:package-manager`. `JsonStore.add()` replaces an older
memory only when both the conflict key and normalized scope match, then records
`supersedes` and `conflict_resolution.event = "UPDATE"` for auditability.

```mermaid
flowchart TD
    A[Capture summary or messages] --> B[Privacy filter]
    B --> C{Mostly only a secret?}
    C -- yes --> D[Skip write and return False]
    C -- no --> E[Redact sensitive values]
    E --> F[Normalize tags and MemoryScope]
    F --> G[Derive conflict_key from explicit key or conflict:slot tag]
    G --> H{Duplicate id?}
    H -- yes --> I[No-op]
    H -- no --> J{Same conflict_key and same scope?}
    J -- yes --> K[Replace older memory]
    J -- no --> L[Append new memory]
    K --> M[Persist JSON]
    L --> M
```

And my simple memory harness:
```mermaid
flowchart LR
    PI[PI agent runtime] --> Bridge[pi-bridge extension]
    Bridge --> CLI[python -m memory.cli]
    CLI --> Core[memory.core facade]
    Core --> Harness[PiMemoryHarness]
    Harness --> Schema[schema normalization and scopes]
    Harness --> Retrieval[BM25 or hybrid retrieval]
    Harness --> Store[JsonStore]
    Store --> Disk[(memory JSON file)]

    Retrieval --> BM25[bm25_search]
    Retrieval --> Entity[entity and tag overlap]
```
