# perf-retrieval tools

Tooling for the `perf-opportunities` technique library: maintaining it, mining new projects into it, and building the labelled data for the retrieval experiment (matching code against technique cards without an LLM reading the whole library).

Everything runs with Node 24 and git. Working data lives in `.cache/` at the repository root, which is gitignored; only the scripts, prompts and test-set manifests are committed.

## Maintaining the library

The card files in `skills/perf-opportunities/references/cards/` are the source of truth.

```sh
node tools/perf-retrieval/library.mjs check        # validate every card (7 lines, or 8 with "Where it doesn't help"; valid id, lens and links)
node tools/perf-retrieval/library.mjs build        # regenerate references/index/ and references/README.md
node tools/perf-retrieval/library.mjs build --dry  # show what would change
node tools/perf-retrieval/paths.mjs check          # upgrade paths: every id exists, every case was measured, each target is the fastest or its exception is shown
node tools/perf-retrieval/paths.mjs build          # write references/paths/ from paths/*.txt and paths/measured.json
```

## Mining a project into cards and examples

Clone the project into `.cache/repos/<repo>`, then:

| Step | Command or prompt | Output in `.cache/work/<repo>/` |
|---|---|---|
| 1. List candidate commits by keyword | `select-commits.mjs <repo>` | `candidates.tsv` |
| 2. Triage subjects (cheap model) | keep the hashes that look like performance work | `perf*.txt` |
| 3. Batch | `make-batches.mjs <repo>` | `batches/batch-NN.tsv` |
| 4. Extract findings from diffs (one agent per batch) | `prompts/extract.md` | `findings/batch-NN.txt` |
| 5. Validate | `parse-findings.mjs <repo>` then `digest-findings.mjs <repo>` | `findings.jsonl`, `digest.txt` |
| 6. Group findings into cards (one agent) | `prompts/synthesize.md` | `cards-draft.txt` |
| 7. Check the draft | `assemble-cards.mjs <repo>` | `cards.json` |
| 8. Find duplicates (one agent per bucket) | `prepare-dedupe.mjs`, then `prompts/dedupe.md` | `.cache/work/dedupe/` |
| 9. Merge into the library | `add-projects.mjs`, then `library.mjs build` | `references/cards/`, `references/examples/` |

New projects are listed in `NEW_PROJECTS` in `prepare-dedupe.mjs` (repo folder, id prefix, display name, URL, license). `add-projects.mjs` keeps examples from projects in `UNSHIPPED_EXAMPLES` out of the skill and writes them to `.cache/work/examples-unshipped/` instead.

Each finding carries a before/after example cut down from the real diff, a one-sentence signal describing the code shape, and a pointer to the commit. Examples are stored under the id of the card the technique ended up on, so a project's example can sit in another project's examples file when its card was folded into an existing one.

## The labelled test set

```sh
node tools/perf-retrieval/build-testset.mjs <project-name> <repo-folder>
```

Every card cites the commits where its technique was applied, so the code as it stood just before such a commit is a known true positive for that card. For each cited commit the script records the functions the commit changed, before and after. The records with code go to `.cache/work/testset/<project>.jsonl`; a manifest without code (`testset/<project>.manifest.tsv`) is committed so the set can be rebuilt from the same clone.

## Examples for a project that already has cards

```sh
node tools/perf-retrieval/make-example-batches.mjs <project-name> <repo-folder>   # pick up to 2 cited commits per card
# one agent per batch with prompts/example.md -> .cache/work/<repo>-examples/out/batch-NN.txt
node tools/perf-retrieval/add-examples.mjs <project-name> <repo-folder> <repo-url> <license>
```

Commits from the "index" half of the test set are preferred as example sources, so the "query" half stays clean for evaluation.

## The retrieval experiment

Results and conclusions are in [FINDINGS.md](FINDINGS.md). The scripts are in `experiment/` and need a Python environment with PyTorch, sentence-transformers and peft (created here with `uv venv .cache/venv --python 3.12`). Embeddings are cached in `.cache/work/exp/emb`, so re-runs are quick.

| Script | What it does |
|---|---|
| `prep.py` | Builds `.cache/work/exp/`: all cards, and the labelled functions split by commit into an "index" and a "query" half |
| `normalize.py` | Language-neutral code normaliser (comments, literals, identifier renaming) |
| `embed.py` | Embedding models, their prompts, and the on-disk cache |
| `run.py` | Code against one document type at a time: card prose, example signals, example before-code, labelled functions |
| `fuse.py` | The same document types ranked over the whole library, alone and combined |
| `probe.py` | Prompt, card-text and query-window variations, including an oracle that queries with the changed lines only |
| `train.py` | A small adapter on frozen embeddings, with cards held out to test generalisation |
| `synth.py` | Synthetic before-code for every card (`prompts/synth.md`) as documents and as adapter training data |
| `finetune.py` | LoRA fine-tuning of the embedding model on the synthetic pairs, tested on real code |
| `review_set.py`, `review_eval.py` | A second labelled set taken from a finished perf-opportunities report (other languages, labelled by an LLM review) |

Commits that touch more than 12 functions are skipped as too broad to label, and functions are found by the column-0 brace convention, so the set covers C-family code only.
