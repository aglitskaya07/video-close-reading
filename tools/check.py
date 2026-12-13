#!/usr/bin/env python3
"""Offline smoke test for both archives. Requires the standard library only."""
import json
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile
from zipfile import ZipFile

from package import FILES, NAME, ROOT, content


def check(lang):
    path = ROOT/'downloads'/f'{NAME}-{lang}.zip'
    with tempfile.TemporaryDirectory() as temp, ZipFile(path) as archive:
        working = Path(temp)
        assert not archive.testzip()
        assert archive.namelist() == [f'{NAME}/{p}' for p in FILES]
        for name in FILES:
            assert archive.read(f'{NAME}/{name}') == content(name, lang), f'Out of date: {name}'
        archive.extractall(working)
        skill = working/NAME
        assert f'name: {NAME}\n' in (skill/'SKILL.md').read_text(encoding='utf-8')
        for s in skill.rglob('*.md'):
            for ref in re.findall(r'\]\(([^)]+)\)', s.read_text(encoding='utf-8')):
                assert (s.parent/ref).is_file(), ref
        for program in (skill/'scripts').glob('*.py'):
            compile(program.read_bytes(), str(program), 'exec')
        notes = json.loads((skill/'assets/example.json').read_text(encoding='utf-8'))
        assert len(notes['scenes']) == 3 and notes['focus'] == 2
        notes['title'] += '</script><img src=x>'
        cmd = [sys.executable, str(skill/'scripts/study.py'), 'notes.json', 'demo.html']

        def run(test):
            (working/'notes.json').write_text(json.dumps(test),encoding='utf-8')
            return sp.run(cmd, cwd=working, capture_output=True, text=True)

        result = run(notes)
        assert result.returncode == 0, result.stderr
        html = (working/'demo.html').read_text(encoding='utf-8')
        assert '</script><img src=x>' not in html and '@@PAYLOAD@@' not in html
        assert f'<html lang="{lang}">' in html
        assert ('Выбрать запись' if lang == 'ru' else 'Choose recording') in html
        notes['scenes'][1]['test']['takes'][1]['omit'] = [2,6]
        assert run(notes).returncode != 0, 'Out-of-range omission accepted'
        notes['scenes'][1].pop('test')
        notes['scenes'][1]['cues'][0][0] = 15
        assert run(notes).returncode != 0, 'Out-of-range cue accepted'
        print(lang, 'passed')


if __name__ == '__main__':
    for language in ('en', 'ru'):
        check(language)
