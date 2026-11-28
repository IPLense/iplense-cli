import pathlib
import re
import subprocess

script = pathlib.Path(__file__).resolve().parents[1] / 'iplense.sh'
source = script.read_text().rsplit('main "$@"', 1)[0]
colors = {'green': '38;2;18;136;90', 'blue': '38;2;23;105;224', 'yellow': '38;2;161;118;0', 'orange': '38;2;182;94;22', 'red': '38;2;183;47;61'}
for kind, bands in [('score5', ['red'] * 12 + ['orange'] * 2 + ['yellow'] * 2 + ['blue'] * 2 + ['green'] * 2), ('risk5', ['green'] * 2 + ['blue'] * 2 + ['yellow'] * 2 + ['orange'] * 2 + ['red'] * 12)]:
    for value in [0, 10, 20, 30, 40, 60, 70, 80, 90, 100]:
        output = subprocess.check_output(['/bin/bash', '-c', source + f'\nCOLOR=1; BAR=x; BAR_AT=I; scale {value} {kind}'], text=True)
        cells = [(char, color) for color, text in re.findall(r'\x1b\[([0-9;]+)m([^\x1b]*)\x1b\[0m', output) for char in text]
        marker = max(1, min(20, value // 5 + 1 if kind == 'score5' else (value + 4) // 5)) - 1
        assert len(cells) == 20
        for i, (char, color) in enumerate(cells):
            assert (char, color) == ('I', '1') if i == marker else (char, color) == ('x', colors[bands[i]])
for grade, level, tone in [('A+', 'very_low', 'green'), ('A', 'low', 'blue'), ('B+', 'lower', 'yellow'), ('B', 'moderate', 'orange'), ('C', 'high', 'red')]:
    setup = '''
COLOR=1; BAR=x; BAR_AT=I
v() { case $1 in quick.score) printf 72 ;; quick.purity.value) printf 18 ;; quick.grade) printf '%s' "GRADE" ;; quick.purity.level) printf '%s' "LEVEL" ;; esac; }
l() { printf '%s' "$1"; }
row() { printf '%s\\n' "$3"; }
rows_score
'''.replace('GRADE', grade).replace('LEVEL', level)
    output = subprocess.check_output(['/bin/bash', '-c', source + setup], text=True)
    assert f'\x1b[{colors[tone]}m72 {grade}' in output
    assert f'purity_{level}' in output
