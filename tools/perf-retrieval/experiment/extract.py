"""Extract functions from a source tree with tree-sitter (TypeScript, TSX, JavaScript, Rust, C, C++).

    python tools/perf-retrieval/experiment/extract.py <repo-dir> <name> [subdir ...]

Uses `git ls-files`, so ignored and untracked files are skipped. Tests, type
declarations, generated and vendored files are left out. Functions shorter
than 6 lines are skipped. A function longer than 250 lines is split into
60-line windows (step 40) named `<name>#w<k>`; functions nested in it are also
kept on their own. Nested functions inside a kept function stay part of it.

Writes .cache/work/exp/scan-<name>.jsonl: path, name, start, end, code, kind (function | window)
       .cache/work/exp/scan-<name>.log.json: skipped files and counts
"""
import json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(__file__))
from data import EXP

SKIP = re.compile(r'(^|/)(node_modules|target|dist|build|vendor|third_party|generated|gen|__tests__|tests?|fixtures|benches|docs|public|outputs|rust_out)/|\.d\.ts$|\.(test|spec|bench|stories)\.|\.min\.')
KINDS = {
    'ts': {'function_declaration', 'method_definition', 'arrow_function', 'function_expression', 'generator_function_declaration'},
    'rs': {'function_item'},
    'c': {'function_definition'},
}
MIN_LINES, MAX_LINES, WIN, STEP = 6, 250, 60, 40


def parsers():
    from tree_sitter import Language, Parser
    import tree_sitter_typescript as tsts, tree_sitter_rust as tsrs, tree_sitter_c as tsc, tree_sitter_cpp as tscpp
    mk = lambda lang: Parser(Language(lang))
    ts, tsx = mk(tsts.language_typescript()), mk(tsts.language_tsx())
    return {'.ts': (ts, 'ts'), '.mts': (ts, 'ts'), '.tsx': (tsx, 'ts'), '.js': (tsx, 'ts'), '.mjs': (tsx, 'ts'), '.jsx': (tsx, 'ts'),
            '.rs': (mk(tsrs.language()), 'rs'), '.c': (mk(tsc.language()), 'c'), '.h': (mk(tscpp.language()), 'c'),
            '.cpp': (mk(tscpp.language()), 'c'), '.cc': (mk(tscpp.language()), 'c'), '.hpp': (mk(tscpp.language()), 'c')}


def name_of(node, src):
    n = node.child_by_field_name('name')
    if n is None and node.parent is not None and node.parent.type in ('variable_declarator', 'pair', 'public_field_definition', 'assignment_expression'):
        n = node.parent.child_by_field_name('name') or node.parent.child_by_field_name('key') or node.parent.child_by_field_name('left')
    if n is None:
        d = node.child_by_field_name('declarator')
        while d is not None and d.type not in ('identifier', 'field_identifier', 'qualified_identifier'):
            d = d.child_by_field_name('declarator')
        n = d
    return src[n.start_byte:n.end_byte].decode('utf8', 'replace') if n is not None else '(anonymous)'


def functions(tree, src, kinds):
    out = []

    def walk(node, inside):
        is_fn = node.type in kinds
        lines = node.end_point[0] - node.start_point[0] + 1
        take = is_fn and MIN_LINES <= lines <= MAX_LINES and not inside
        if take:
            out.append((name_of(node, src), node.start_point[0] + 1, node.end_point[0] + 1, src[node.start_byte:node.end_byte].decode('utf8', 'replace'), 'function'))
        elif is_fn and lines > MAX_LINES and not inside:
            body = src[node.start_byte:node.end_byte].decode('utf8', 'replace').split('\n')
            nm, s0 = name_of(node, src), node.start_point[0] + 1
            for k, i in enumerate(range(0, max(1, len(body) - WIN + STEP), STEP)):
                out.append((f'{nm}#w{k}', s0 + i, s0 + min(len(body), i + WIN) - 1, '\n'.join(body[i:i + WIN]), 'window'))
        for ch in node.children:
            walk(ch, inside or take)

    walk(tree.root_node, False)
    return out


def main():
    repo, name, subs = sys.argv[1], sys.argv[2], sys.argv[3:]
    P = parsers()
    files = subprocess.run(['git', '-C', repo, 'ls-files', '--', *subs], capture_output=True, text=True, encoding='utf8', check=True).stdout.split('\n')
    n_files = 0
    log = {'too_large': [], 'no_parser': 0, 'skipped_path': 0, 'no_functions': []}
    with open(os.path.join(EXP, f'scan-{name}.jsonl'), 'w', encoding='utf8') as out:
        total = 0
        for rel in files:
            ext = os.path.splitext(rel)[1]
            if ext not in P:
                log['no_parser'] += 1
                continue
            if SKIP.search(rel):
                log['skipped_path'] += 1
                continue
            try:
                src = open(os.path.join(repo, rel), 'rb').read()
            except OSError:
                continue
            if len(src) > 600_000:
                log['too_large'].append(rel)
                continue
            parser, lang = P[ext]
            fns = functions(parser.parse(src), src, KINDS[lang])
            n_files += 1
            if not fns:
                log['no_functions'].append(rel)
            for fname, s, e, code, kind in fns:
                out.write(json.dumps({'path': rel, 'name': fname, 'start': s, 'end': e, 'code': code, 'kind': kind}) + '\n'); total += 1
    json.dump(log, open(os.path.join(EXP, f'scan-{name}.log.json'), 'w', encoding='utf8'), indent=1)
    print(f'{name}: {total} chunks from {n_files} files; {len(log["no_functions"])} files without functions, {len(log["too_large"])} too large, {log["skipped_path"]} skipped by path')


if __name__ == '__main__':
    main()
