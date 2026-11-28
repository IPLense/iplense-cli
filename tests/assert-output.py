"""Check display widths, privacy and the bounded report body independently of rendering."""
import json
import re
import unicodedata
from pathlib import Path
VERSION = re.search(r'^VERSION=(\S+)$', open('iplense.sh').read(), re.M).group(1)

root = Path(__file__).resolve().parent
ansi = re.compile(r'\x1b\[[0-9;]*m')

def width(text):
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in text)

def has_background(code):
    parts = [int(part) for part in code.split(';')]
    i = 0
    while i < len(parts):
        if 40 <= parts[i] <= 48 or 100 <= parts[i] <= 107:
            return True
        if parts[i] == 38 and i + 1 < len(parts):
            i += 5 if parts[i + 1] == 2 else 3
        else:
            i += 1
    return False

assert not has_background('38;2;23;105;224')
assert has_background('97;42')
assert has_background('38;2;23;105;224;42')

for path in (root / 'snapshots').glob('*.txt'):
    text = ansi.sub('', path.read_text())
    if path.stem.startswith(('json', 'help', 'version')) or '-json-' in path.stem:
        continue
    columns = 120 if '-120-' in path.stem else 80
    for line in text.splitlines():
        assert width(line) <= columns, (path.name, width(line), line)
    if 'full' not in path.stem and path.stem != 'report-contract':
        assert '203.0.113.45' not in text, path.name
        assert '2001:db8:4860:1234' not in text, path.name
    assert 'Full result' not in text and '完整结果' not in text, path.name
    assert '\r' not in text and '\x1b[K' not in text, path.name

    if path.stem.endswith('-color'):
        section = 0
        backgrounds = {2: 0, 5: 0, 6: 0}
        for line in path.read_text().splitlines():
            plain = ansi.sub('', line)
            heading = re.match(r'^([1-6])\. |^([一二三四五六])、', plain)
            if heading:
                section = int(heading[1]) if heading[1] else '一二三四五六'.index(heading[2]) + 1
            codes = re.findall(r'\x1b\[([0-9;]+)m', line)
            background = any(has_background(code) for code in codes)
            if background:
                assert section in backgrounds, (path.name, plain)
                if section == 2:
                    assert 'IP Property' in plain or 'IP 属性' in plain, (path.name, plain)
                backgrounds[section] += 1
        assert all(backgrounds.values()), (path.name, backgrounds)

    if 'full' in path.stem and path.stem != 'report-contract':
        assert 'EXAMPLE-NET' not in text, path.name
        assert ('203.0.113.0/24' in text) if '-v6-' not in path.stem else ('2001:db8:4860::/48' in text), path.name

    if path.stem.endswith('-long'):
        names = dict(line.split('=', 1) for line in (root / 'fixtures/long-names.kv').read_text().splitlines())
        assert all(len(name) == 70 for name in names.values())
        basic = re.split(r'^(?:2\. Basics|二、基础信息).*\n', text, flags=re.M)[1]
        basic = re.split(r'^(?:3\. |三、)', basic, flags=re.M)[0]
        parallel = '-120-dual-' in path.stem
        starts = [23, 75] if parallel else [23]
        for heading, key in [('ASN name|ASN 名称', 'quick.asn.name'), ('Operator|运营公司', 'quick.company.name')]:
            blocks = re.findall(r'^  (?:' + heading + r').*(?:\n {16,}\S.*)*', basic, re.M)
            assert blocks, (path.name, heading)
            for block in blocks:
                for start in starts:
                    chunks = []
                    for line in block.splitlines():
                        column = 0
                        chunk = ''
                        for char in line:
                            if start <= column < (68 if parallel and start == 23 else columns):
                                chunk += char
                            column += width(char)
                        if chunks:
                            assert chunk and not chunk.startswith(' '), (path.name, start, line)
                        chunks.append(chunk.rstrip())
                    assert ''.join(chunks) == names[key], (path.name, start, chunks)

for path in (root / 'snapshots').glob('*json*.txt'):
    data = json.loads(path.read_text().split('\n\n[exit')[0])
    if 'full' not in path.stem and path.stem != 'report-contract':
        assert '203.0.113.45' not in json.dumps(data), path.name
        assert '2001:db8:4860:1234' not in json.dumps(data), path.name

request = json.loads((root / '.work/report.json').read_text())
assert set(request) == {'schema', 'clientVersion', 'locale', 'reportTokens', 'local'}
assert request['schema'] == 'cli-report/2' and request['clientVersion'] == VERSION
assert len(request['local']) == len(request['reportTokens']) == 2
platforms = {'chatgpt', 'claude', 'gemini', 'grok', 'netflix', 'disney', 'prime', 'hbo', 'paramount', 'tiktok', 'reddit'}
mail = {'gmail', 'outlook', 'yahoo', 'apple', 'qq', 'mailru', 'aol', 'gmx', 'mailcom', 'netease', 'sohu', 'sina'}
for local in request['local']:
    assert set(local) == {'family', 'platforms', 'port25', 'mail', 'exitDiffers', 'exitIp'}
    assert set(local['platforms']) == platforms
    for name, check in local['platforms'].items():
        assert set(check) == {'status', 'region'}
        states = {'supported', 'unsupported', 'region', 'failed', 'no_ipv6'} if name in ('chatgpt', 'claude') else {'available', 'unavailable', 'failed', 'no_ipv6'}
        if name == 'netflix':
            states.add('originals_only')
        assert check['status'] in states
        assert re.fullmatch('[A-Z]{2}|', check['region'])
    assert local['port25'] in {'available', 'unavailable', 'failed'}
    # Mail providers only where port 25 is open, all twelve then.
    assert (set(local['mail']) == mail) if local['port25'] == 'available' else local['mail'] == {}
    assert all(state in {'open', 'closed', 'no_ipv6', 'failed'} for state in local['mail'].values())
    assert type(local['exitDiffers']) is bool
    assert '*' in local['exitIp']
