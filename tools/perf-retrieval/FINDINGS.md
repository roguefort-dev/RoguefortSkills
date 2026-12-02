# Retrieval experiment: findings

Question: can code be matched to the technique card that applies to it by vector similarity, so that an LLM only has to verify a short list instead of reading the whole library?

This file is the running record. Numbers come from `.cache/work/exp/results.jsonl`; every table says which script produced it. Dates are 2026-12-02 unless noted.

## Setup

- **Library:** 5,521 cards from 38 projects.
- **Commit-labelled set:** 2,484 function versions from 903 commits in curl, liquid-dsp, Opus, VOLK and CMSIS-DSP (all C/C++). The code as it stood just before a commit that a card cites is a positive for that card. Commits are split in two halves by hash: "index" (may be used as examples or training data) and "query" (test only). A commit that is the source of a distilled example is never a query.
- **Review-labelled set:** 343 code excerpts (TypeScript, Rust, JS) from 127 opportunities in a finished perf-opportunities report on a private project, labelled with the cards that review cited. Kept in the ignored cache.
- **Metric:** recall@k = share of queries with at least one gold card in the top k. Unless stated, the ranking is over all 5,521 cards. Chance at k=10 is about 0.2%.
- **Models (local, RTX 5070 Ti):** `all-MiniLM-L6-v2` (22M, general), `jinaai/jina-code-embeddings-0.5b` (code), `Qwen/Qwen3-Embedding-0.6B` (general, instruction-following).

### Label noise to keep in mind

- A commit often touches helper functions that do not show the technique; they are labelled anyway. The "primary" function (most changed lines) is the cleaner subset. Scores on it are only a little higher, so this is not the main limit.
- A function can deserve several cards; only the one that was actually applied counts. Recall of the exact card understates how useful a shortlist is.
- Many cards are near-duplicates across lenses, so a "miss" can be a sibling card.

## Finding 1. Off-the-shelf embeddings reach about 15-20% recall@10, whatever the representation

`probe.py`, query fold (1,294 functions), ranking over all cards.

| Variation (jina-code unless noted) | r@1 | r@10 | r@50 |
|---|---|---|---|
| card = title | 2.1 | 10.5 | 24.2 |
| card = title + principle | 3.9 | 13.9 | 28.9 |
| card = title + principle + why | 4.1 | 16.8 | 31.8 |
| same, Qwen3 with a task instruction | 4.9 | 19.7 | 34.5 |
| same, MiniLM, title + principle | 2.0 | 7.4 | 18.2 |
| prompt variants (code2code / code2nl / none) | 3.5-3.9 | 12.8-14.5 | 27.9-30.0 |
| query = best of 12- or 24-line windows | 3.4-4.0 | 15.1 | 30 |
| ORACLE query = only the lines the commit changed | 3.6 | 14.9 | 31.2 |

- Longer card text helps a little. Prompts and windowing do not.
- Even handing the model the exact lines that were later changed does not help. The limit is not finding the right lines; the embedding does not encode "this code is missing technique X".

## Finding 2. Renaming identifiers hurts

`run.py`. The normaliser (`normalize.py`) strips comments, replaces literals, and renames identifiers to `v1, f1, m1…` while keeping keywords and well-known library names.

| jina-code, card prose | r@10 |
|---|---|
| raw code | 14.5 |
| identifiers renamed | 5.7 |

The same drop shows for every document type and for MiniLM. Names carry much of what these models use. Normalising is not the way to make matching "generic" for pretrained embeddings.

## Finding 3. Real examples look much better than prose, but most of that is an artefact

`fuse.py`. Matching code against distilled before-code, signal sentences, or raw labelled functions scores 27-47% recall@10 where prose scores 13%. But only about 370 cards have examples, so those rankings compete among 370 cards that happen to contain the answer, while prose competes among 5,521.

On equal footing (prose restricted to the same cards, same queries, documents from the query's own file excluded):

| Document type | cards in ranking | r@10 |
|---|---|---|
| prose | 373 | 43.0 |
| signal sentence of real examples | 373 | 36.0 |
| distilled before-code of real examples | 373 | 36.0 |
| prose | 269 | 35.1 |
| raw labelled functions (kNN) | 269 | 42.4 |

- A one-sentence signal or a distilled before-snippet is no better than the card's prose.
- Raw labelled functions are somewhat better, mostly from same-project similarity.
- Any evaluation where only some cards have examples favours those cards. Results below avoid this by giving every card in the ranking the same kinds of document.

## Finding 4. A small trained adapter learns which cards are popular, not what code needs them

`train.py`. Frozen jina-code vectors, two low-rank residual maps, softmax over all cards, trained on 1,553 real pairs (index-fold functions and distilled examples).

| Test functions | zero-shot r@10 | adapter r@10 |
|---|---|---|
| all (825) | 16.6 | 38.9 |
| gold card had training pairs, 30% of cards held out | 17.2 | 40.7 |
| gold card had NO training pairs, 30% of cards held out | 15.1 | 5.0 |

Recall more than doubles for cards with training pairs and collapses for cards without. With only a few hundred cards covered by real examples, a learned model cannot be trusted on the other five thousand. Training data has to cover every card.

## Finding 5. On another language and project, zero-shot search is close to useless

`review_eval.py`, review-labelled set, ranking over all cards.

| Model | per excerpt r@10 | per opportunity r@10 | per opportunity r@50 |
|---|---|---|---|
| jina-code | 2.6 | 4.7 | 11.8 |
| Qwen3 | 5.5 | 4.7 | 19.7 |

The gold cards here were chosen by an LLM reading lens indexes, so several other cards may be equally valid; still, a shortlist of 50 out of 5,521 contains a cited card for only one opportunity in five to eight.

## Finding 6. Synthetic "before" code for every card does not beat prose as a search document

`synth.py`. A small model wrote, from each card's prose alone, a signal sentence and generic before-snippets in C and TypeScript (`prompts/synth.md`) for a pilot of 1,108 cards: every card with labels or examples, every card the review set cites, and random others. All cards in the pool then have the same documents, so none is favoured. Queries are real C functions (query fold), first 950 cards of the pilot.

| Document (frozen jina-code) | r@1 | r@10 | r@50 |
|---|---|---|---|
| card prose | 9.2 | 29.3 | 52.4 |
| synthetic signal sentence | 5.9 | 26.4 | 50.8 |
| synthetic C snippet | 5.6 | 27.5 | 51.1 |
| synthetic TypeScript snippet | 6.1 | 23.8 | 42.8 |
| prose + signal + C + TS (mean of standardised scores) | 10.1 | 33.1 | 54.6 |

- Each synthetic view is slightly worse than prose; combining all four adds about 4 points.
- A linear adapter trained on the synthetic pairs alone gives no gain on real code (29.0 r@10). The frozen vectors do not hold the needed information in a form a linear map can pull out.

## Finding 7. Predicting the lens is only a little better than guessing the common lenses

Logistic regression on frozen embeddings, trained on the index fold, 24 lenses.

| | top-1 | top-3 | top-5 |
|---|---|---|---|
| classifier | 40.4 | 71.6 | 83.9 |
| always the most common lenses | 22.6 | 47.9 | 65.8 |

## Finding 8. Fine-tuning the embedding model on synthetic pairs helps on the other-language set, not on the commit set

`finetune.py`. LoRA (2.2M weights) on jina-code, about 2,000 synthetic (before-snippet, card prose) pairs, each snippet wrapped in unrelated real code so the pattern is buried as it is in real functions. Trained only on synthetic code; tested on real code. 3-4 epochs, about 8 minutes on the laptop GPU.

Ranking over the 1,108 pilot cards:

| Test set | before r@10 | after r@10 | before r@50 | after r@50 |
|---|---|---|---|---|
| commit set, C functions (825) | 27.9 | 26.1 | 49.9 | 51.6 |
| review set, per opportunity (127), cards trained | 10.2 | 22.0 | 33.9 | 52.8 |
| review set, per opportunity, cited cards given NO training pairs | 10.2 | 18.1 | 33.9 | 48.0 |

Ranking over all 5,521 cards (4,400 of them never seen in training), cited cards held out:

| Test set | before r@10 | after r@10 | before r@50 | after r@50 |
|---|---|---|---|---|
| commit set | 16.6 | 14.2 | 30.1 | 27.4 |
| review set, per opportunity | 1.6 | 5.5 | 13.4 | 16.5 |

- This is the only thing that moved the cross-language number: recall on the TypeScript/Rust review set doubled inside the trained pool, and most of that gain holds for cards that had no synthetic pairs. The model learns something general about matching slow code to technique prose.
- It does not carry to the thousands of cards outside the trained pool. Scaling needs synthetic pairs for the whole library (about 110 small-model batches) and a retrain. Extrapolating, that would put a 50-card shortlist somewhere around 25-35% on the review set. That figure is a guess, not a measurement.
- The commit set does not improve. Its labels say "this function was later changed", which is weaker than "this code shows the pattern".

## Finding 9. End-to-end test search on a real project: topical matches, no real opportunities

`extract.py` + `scan.py`, tuned model, ranking over all 5,521 cards, 12,925 TypeScript/Rust functions of the private test-bed project. A full LLM review of the same project (127 opportunities) is the reference.

| Measure | Result |
|---|---|
| flagged functions with a review-cited card in the top 10 / 50 | 4.8% / 18.5% |
| does the best-card score separate flagged functions from the rest (AUC, 0.5 = chance) | 0.527 |
| same, using function length alone | 0.683 |

Precision, judged by a strong model reading the code (60 function-card pairs: the 30 best-scoring, and the top card of 30 random functions):

| Group | real opportunity | technique already applied | same topic only | unrelated |
|---|---|---|---|---|
| 30 best-scoring pairs | 0 | 10 | 19 | 1 |
| 30 random functions, top card | 0 | 4 | 16 | 10 |

- The search finds code that is *about the same thing* as a card. The best hits are mostly code that already does what the card recommends, or shares its vocabulary.
- It cannot tell "before" from "after". That distinction is the whole job of a linter, and it is the one thing similarity does not carry.
- A higher score does not mean a likelier opportunity. Function length is a better signal of where the review found things.

## Finding 10. Exact-card recall understates quality, because the library has many near-equivalent cards

Text to card, frozen models, all cards, review set: even the review's own one-line title of the fix retrieves a cited card in the top 50 only 18-28% of the time, and its description of the current behaviour 20-30%. The review cited one to three cards out of several that would have served. So the recall figures above are a floor. The precision result in Finding 9 does not depend on these labels.

## Conclusion (2026-12-02)

A vector-similarity linter over this library does not work with today's local embedding models, and none of the representations tried changes that:

| Tried | Outcome |
|---|---|
| card prose, longer prose, prompt variants | 14-20% recall@10 over the library |
| identifier renaming to make code "generic" | much worse |
| best-window and oracle changed-lines queries | no change |
| real before/after examples, signal sentences | no better than prose on equal footing |
| synthetic generic before-code in C and TypeScript | no better than prose; small gain when combined |
| small adapter on frozen embeddings | learns card popularity; fails on cards without examples |
| LoRA fine-tune on synthetic pairs | doubles cross-language recall inside the trained pool; little effect over the full library |
| end-to-end scan with precision check | 0 real opportunities in the 30 best hits |

What the data says is worth doing instead:

1. **Keep the LLM as the one that decides.** Similarity cannot see whether the technique is missing.
2. **Spend tokens where findings are.** Cheap structural signals (function length here; loop nesting, allocation in loops and call frequency are the obvious next ones) rank functions better than embeddings did. Use them to choose what the LLM reads closely.
3. **Use the examples for verification, not retrieval.** The before/after examples (499 across 326 cards) give the reviewer a concrete model once it has a candidate. They do not help find the candidate.
4. **Write ast-grep rules for the crisp cards.** A card whose "before" shape is syntactic (a per-element copy loop, `strlen` in a loop condition, a `push` in a hot loop without `reserve`) can be matched exactly, in any language the rule is written for, at no token cost.
5. **If embeddings are revisited:** generate synthetic before-code for all 5,521 cards, add hard negatives made of the *after* code so the model must learn the before/after difference, and fine-tune. The LoRA result is the only sign of life; the after-code negatives are the untested part most likely to matter.

## Cost of this experiment

Subagents: 6 Opus batches for curl examples (about 0.84M tokens), 23 small-model batches for synthetic code (about 2.6M tokens), 1 Opus judge (0.11M). All embedding and training ran locally.
