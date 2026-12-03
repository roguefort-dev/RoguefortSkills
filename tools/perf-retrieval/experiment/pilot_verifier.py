"""Shared verifier: a small cross-encoder that reads a family, an example pair and a chunk, and says
whether the family's change applies to the chunk as written.

    python tools/perf-retrieval/experiment/pilot_verifier.py cv
    python tools/perf-retrieval/experiment/pilot_verifier.py final

Base: Qwen/Qwen3-Reranker-0.6B (Apache-2.0), scored as P("yes"), LoRA fine-tuned.
Training data: audited occurrences. applies -> yes; already and no -> no;
an applies occurrence shown with a different family's spec -> no.
Long chunks are scored as 60-line windows (step 40), taking the maximum.

cv: leave one project out; on the held-out project report, with the correct
family supplied, how often the before window outscores its own after window,
and the AUC of applies vs (already + no), for the base and the tuned model.
"""
import collections, json, os, random, sys
import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(__file__))
from pilot_common import PILOT, audited, example_pairs, families, family_entry

NAME = 'Qwen/Qwen3-Reranker-0.6B'
PREFIX = ('<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the Instruct provided. '
          'Note that the answer can only be "yes" or "no".<|im_end|>\n<|im_start|>user\n')
SUFFIX = '<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
INSTRUCT = ('Decide whether the performance change described in the Query applies to the code in the Document as written: '
            'the slow shape is present, the preconditions hold as far as the code shows, and the change has not already been made.')
MAXLEN, WIN, STEP = 1400, 60, 40


class Verifier:
    def __init__(self, adapter=None, lora_r=0):
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.tok = AutoTokenizer.from_pretrained(NAME, padding_side='left')
        self.model = AutoModelForCausalLM.from_pretrained(NAME, torch_dtype=torch.bfloat16).cuda()
        if adapter:
            from peft import PeftModel
            self.model = PeftModel.from_pretrained(self.model, adapter)
        elif lora_r:
            from peft import LoraConfig, get_peft_model
            self.model = get_peft_model(self.model, LoraConfig(r=lora_r, lora_alpha=2 * lora_r, lora_dropout=0.05,
                                                               target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj']))
        self.yes = self.tok.convert_tokens_to_ids('yes'); self.no = self.tok.convert_tokens_to_ids('no')

    def text(self, fam, pair, code):
        q = family_entry(fam)
        if pair:
            q += f"\nExample before:\n{pair[0]}\nExample after:\n{pair[1]}"
        return PREFIX + f"<Instruct>: {INSTRUCT}\n<Query>: {q}\n<Document>: {code}" + SUFFIX

    def batch_logits(self, texts):
        enc = self.tok(texts, padding=True, truncation=True, max_length=MAXLEN, return_tensors='pt').to('cuda')
        logits = self.model(**enc).logits[:, -1, :]
        return torch.stack([logits[:, self.no], logits[:, self.yes]], dim=1).float()

    @staticmethod
    def windows(code):
        lines = code.split('\n')
        if len(lines) <= WIN:
            return [code]
        return ['\n'.join(lines[i:i + WIN]) for i in range(0, len(lines) - WIN + STEP, STEP)]

    def score(self, items, bs=4):
        """items: [(fam, pair, code)] -> P(yes), max over windows."""
        flat, owner = [], []
        for k, (fam, pair, code) in enumerate(items):
            for w in self.windows(code):
                flat.append(self.text(fam, pair, w)); owner.append(k)
        self.model.eval(); probs = []
        order = sorted(range(len(flat)), key=lambda i: -len(flat[i]))
        out = np.zeros(len(flat), np.float32)
        with torch.no_grad():
            for i in range(0, len(order), bs):
                idx = order[i:i + bs]
                p = self.batch_logits([flat[j] for j in idx]).softmax(-1)[:, 1].cpu().numpy()
                out[idx] = p
        res = np.zeros(len(items), np.float32)
        np.maximum.at(res, np.array(owner), out)
        return res

    def train(self, examples, epochs=3, lr=1e-4, seed=0):
        """examples: [(fam, pair, code, y)]"""
        random.seed(seed); torch.manual_seed(seed)
        self.model.gradient_checkpointing_enable(); self.model.enable_input_require_grads()
        params = [p for p in self.model.parameters() if p.requires_grad]
        opt = torch.optim.AdamW(params, lr=lr, weight_decay=0.01)
        for ep in range(epochs):
            random.shuffle(examples); self.model.train(); tot = 0
            for i in range(0, len(examples), 2):
                b = examples[i:i + 2]
                texts = [self.text(f, p, self.windows(c)[0] if random.random() < 0.5 else random.choice(self.windows(c))) for f, p, c, _ in b]
                with torch.autocast('cuda', dtype=torch.bfloat16):
                    lg = self.batch_logits(texts)
                loss = F.cross_entropy(lg, torch.tensor([y for *_, y in b], device='cuda'))
                opt.zero_grad(); loss.backward(); opt.step(); tot += loss.item()
            print(f'  epoch {ep + 1}: loss {tot / max(1, len(examples) / 2):.3f}', flush=True)
        self.model.gradient_checkpointing_disable()


def build_examples(fams, aud, projects, pairs, seed=0):
    rnd = random.Random(seed)
    fam = {f['id']: f for f in fams}
    out = []
    rows = [r for r in aud if r['project'] in projects]
    for r in rows:
        cand = [p for p in pairs.get(r['family'], []) if r['item'] not in p[2]]
        pair = rnd.choice(cand)[:2] if cand else None
        out.append((fam[r['family']], pair, r['code'], 1 if r['label'] == 'applies' else 0))
        if r['label'] == 'applies':  # same code, wrong family
            other = rnd.choice([f for f in fams if f['id'] != r['family']])
            oc = [p for p in pairs.get(other['id'], [])]
            out.append((other, rnd.choice(oc)[:2] if oc else None, r['code'], 0))
    return out


def cv_eval(v, fams, aud, test_project, pairs):
    fam = {f['id']: f for f in fams}
    test = [r for r in aud if r['project'] == test_project]
    rnd = random.Random(1)
    items = []
    for r in test:
        cand = [p for p in pairs.get(r['family'], [])]
        items.append((fam[r['family']], rnd.choice(cand)[:2] if cand else None, r['code']))
    p = v.score(items)
    by = collections.defaultdict(dict)
    for i, r in enumerate(test):
        if r['side'] in ('before', 'after'):
            by[r['item']][r['side']] = p[i]
    wins = [d['before'] > d['after'] for d in by.values() if len(d) == 2]
    pos = [p[i] for i, r in enumerate(test) if r['label'] == 'applies']
    neg = [p[i] for i, r in enumerate(test) if r['label'] != 'applies']
    from pilot_train import auc
    acc = float(np.mean([(p[i] > 0.5) == (r['label'] == 'applies') for i, r in enumerate(test)]))
    return {'pairs': len(wins), 'before_wins': float(np.mean(wins)) if wins else None, 'auc': auc(pos, neg), 'acc@0.5': acc, 'n': len(test)}


def main():
    mode = sys.argv[1]
    fams, aud = families(), audited()
    projects = sorted({r['project'] for r in aud})
    log = open(os.path.join(PILOT, 'train-log.jsonl'), 'a', encoding='utf8')
    if mode == 'cv':
        for test in projects:
            tr = [p for p in projects if p != test]
            if sum(r['project'] == test for r in aud) < 6:
                continue
            pairs, _ = example_pairs(fams, exclude_projects=(test,))
            v = Verifier()
            base = cv_eval(v, fams, aud, test, pairs)
            del v; torch.cuda.empty_cache()
            v = Verifier(lora_r=16); v.train(build_examples(fams, aud, tr, pairs))
            tuned = cv_eval(v, fams, aud, test, pairs)
            print(f'verifier held out {test}: base {base} | tuned {tuned}', flush=True)
            log.write(json.dumps({'mode': 'verifier-cv', 'test': test, 'base': base, 'tuned': tuned}) + '\n'); log.flush()
            del v; torch.cuda.empty_cache()
    elif mode == 'final':
        pairs, _ = example_pairs(fams)
        v = Verifier(lora_r=16); v.train(build_examples(fams, aud, projects, pairs))
        out = os.path.join(PILOT, 'models', 'verifier'); v.model.save_pretrained(out); print('saved', out)


if __name__ == '__main__':
    main()
