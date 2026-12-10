"""Small behavioral checks for the capabilities present at each delivery stage."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), 'exec'), module.__dict__)
    return module


def tree():
    return {'type': 'Program', 'line': 1, 'col': 1, 'body': [
        {'type': 'VarDecl', 'line': 1, 'col': 1, 'name': 'x', 'init':
         {'type': 'Number', 'line': 1, 'col': 9, 'value': '7'}},
        {'type': 'Write', 'line': 2, 'col': 1, 'value':
         {'type': 'Identifier', 'line': 2, 'col': 7, 'name': 'x'}}]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', nargs='?', type=int)
    args = parser.parse_args()
    state = ROOT / '.delivery/state.json'
    current = json.loads(state.read_text(encoding='utf-8'))['stage'] if state.exists() else 13
    stage = current if args.stage is None else args.stage
    if not 0 <= stage <= 13:
        parser.error('stage 必须在 0 到 13 之间')
    with tempfile.TemporaryDirectory(prefix='minic-stage-') as directory:
        tmp = Path(directory)
        if stage == 0:
            assert all((ROOT / name).is_file() for name in ('Dockerfile', 'compose.yaml', 'README.md'))
        elif stage == 1:
            from ccgen.regex import parse
            from ccgen.nfa import NFA
            machine = NFA(); machine.add(parse('(a|b)*abb'), 0)
            assert machine.accepts('aabb') and not machine.accepts('abba')
        elif stage == 2:
            from ccgen.grammar import read_grammar, action_parse
            path = tmp / 'g'; path.write_text('S -> X\n', encoding='utf-8')
            grammar = read_grammar(path, [{'name': 'X', 'skip': False}])
            assert len(grammar['productions']) == 2
            assert action_parse('Node(value=$1)', 1, path, 1)[0] == 'node'
        elif stage == 3:
            from minic.semantic import check
            good = tree(); assert check(good) == []
            good['body'][1]['value']['name'] = 'missing'
            assert check(good)[0]['code'] == 'S001'
        elif stage == 4:
            from minic.astviz import html_tree, text_tree
            assert '<svg' in html_tree(tree()) and 'VarDecl x' in text_tree(tree())
            assert 'https://' not in html_tree(tree())
        elif stage == 5:
            from ccgen.regex import parse
            from ccgen.nfa import NFA
            from ccgen.dfa import determinize, minimize
            from ccgen.lexspec import build_tables
            nfa = NFA(); nfa.add(parse('(a|b)*abb'), 0)
            assert len(minimize(determinize(nfa)).trans) == 4
            assert build_tables(ROOT / 'rules/minic.lex')['stats']['min_dfa_states'] > 0
        elif stage == 6:
            from ccgen.grammar import read_grammar
            from ccgen.lr1 import build_tables
            path = tmp / 'g'; path.write_text('S -> X\n', encoding='utf-8')
            tables = build_tables(read_grammar(path, [{'name': 'X', 'skip': False}]))
            assert tables['states'] == 3 and not tables['conflicts']
        elif stage == 7:
            from minic.semantic import check
            from minic.irgen import generate
            ast = tree(); assert not check(ast)
            ir = generate(ast, 'stage.mc')
            assert 'store i32 7' in ir and 'call i32 (ptr, ...) @printf' in ir
        elif stage == 8:
            subprocess.run([sys.executable, 'scripts/container.py', '--help'], cwd=ROOT, check=True)
            assert 'network_mode: none' in (ROOT / 'compose.yaml').read_text(encoding='utf-8')
        elif stage == 9:
            from ccgen.lexcli import generate
            generate(ROOT / 'rules/minic.lex', tmp)
            tokens, errors = load(tmp / 'lexer.py').tokenize('int x = 7;')
            assert not errors and tokens[1]['attr'] == 'x'
        elif stage == 10:
            from ccgen.__main__ import generate
            generate(ROOT / 'rules/minic.lex', ROOT / 'rules/minic.grammar', tmp)
            lexer, parser_module = load(tmp / 'lexer.py'), load(tmp / 'parser.py')
            tokens, errors = lexer.tokenize('write(1+2*3);')
            assert not errors
            ast = parser_module.parse(tokens)
            assert ast['body'][0]['value']['right']['op'] == '*'
        elif stage in (11, 13):
            from ccgen.__main__ import generate
            generate(ROOT / 'rules/minic.lex', ROOT / 'rules/minic.grammar', tmp / 'frontend')
            command = [sys.executable, '-B', '-m', 'minic', 'examples/demo.mc',
                       '--frontend', str(tmp / 'frontend'), '--out', str(tmp / 'program')]
            if stage == 11:
                command += ['--stop-after', 'ir']
            else:
                command += ['--run']
            result = subprocess.run(command, cwd=ROOT, input='5\n', capture_output=True,
                                    text=True, encoding='utf-8')
            assert result.returncode == 0, result.stderr
            if stage == 13:
                assert result.stdout == '15\n120\n1\n', result.stdout
            else:
                assert (tmp / 'program/demo.ll').is_file()
        elif stage == 12:
            subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
                           cwd=ROOT, check=True)
    print(f'STAGE {stage:02d}: PASS')


if __name__ == '__main__':
    main()
