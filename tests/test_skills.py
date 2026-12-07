"""스킬 폴더 모양과 공개 안전 검사. 스킬이 늘거나 바뀌어도 그대로 돈다."""
import glob
import importlib.util
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SKILLS = sorted(glob.glob(os.path.join(ROOT, 'skills', '*', 'SKILL.md')))
spec = importlib.util.spec_from_file_location(
    'tone_check', os.path.join(ROOT, 'skills', 'mail-final-check', 'scripts', 'tone_check.py'))
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)

NAME = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
# 공개하면 안 되는 것: 실제 메일 주소(example.* 제외), 이 맥 경로, 금액, 전화
PRIVATE = [
    (re.compile(r'[\w.+-]+@(?!example\.)[\w-]+\.[\w.]+'), '메일 주소'),
    (re.compile(r'/Users/|C:\\\\Users'), '개인 컴퓨터 경로'),
    (re.compile(r'(?<![\d.])[1-9][\d,]*\s*만?\s*원(?![가-힣])'), '금액'),  # 0원 규칙 문장은 통과
    (re.compile(r'01[016789]-?\d{3,4}-?\d{4}'), '전화번호'),
]


def frontmatter(text):
    m = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    if not m:
        return None
    out = {}
    for line in m.group(1).splitlines():
        if ':' in line and not line.startswith(' '):
            k, v = line.split(':', 1)
            out[k.strip()] = v.strip()
    return out


class 스킬_모양(unittest.TestCase):
    def test_스킬이_있음(self):
        self.assertGreaterEqual(len(SKILLS), 1)

    def test_머리말(self):
        for p in SKILLS:
            fm = frontmatter(open(p, encoding='utf-8').read())
            folder = os.path.basename(os.path.dirname(p))
            self.assertIsNotNone(fm, p)
            self.assertEqual(fm.get('name'), folder, p)
            self.assertRegex(fm['name'], NAME)
            d = fm.get('description', '')
            self.assertTrue(20 <= len(d) <= 1024, f'{folder} 설명 {len(d)}자')

    def test_본문_길이(self):
        for p in SKILLS:
            n = len(open(p, encoding='utf-8').read().splitlines())
            self.assertLessEqual(n, 220, f'{p} {n}줄')


class 스킬_말투(unittest.TestCase):
    def test_검사기_통과(self):
        for p in SKILLS:
            ban = [h for h in tc.check(open(p, encoding='utf-8').read()) if h[0] == '금지']
            self.assertEqual(ban, [], p)


class 공개_안전(unittest.TestCase):
    def test_개인정보_없음(self):
        files = [f for f in glob.glob(os.path.join(ROOT, '**', '*'), recursive=True)
                 if os.path.isfile(f) and '/.git/' not in f and f.endswith(('.md', '.py', '.json', '.tsv', '.yml'))
                 and not f.endswith('test_skills.py')]
        for f in files:
            text = open(f, encoding='utf-8', errors='ignore').read()
            for rx, what in PRIVATE:
                m = rx.search(text)
                self.assertIsNone(m, f'{os.path.relpath(f, ROOT)}: {what} "{m.group(0) if m else ""}"')


if __name__ == '__main__':
    unittest.main()
