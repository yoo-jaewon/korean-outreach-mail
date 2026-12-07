"""README 의 스킬 표가 실제 스킬 폴더와 같은지, 예문 칸을 뺀 본문이 말투 검사를 통과하는지 본다."""
import glob
import importlib.util
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
README = open(os.path.join(ROOT, 'README.md'), encoding='utf-8').read()
spec = importlib.util.spec_from_file_location(
    'tone_check', os.path.join(ROOT, 'skills', 'mail-final-check', 'scripts', 'tone_check.py'))
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)


class README_검사(unittest.TestCase):
    def test_스킬_표(self):
        listed = set(re.findall(r'^\| (mail-[a-z-]+) \|', README, re.M))
        dirs = {os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, 'skills', '*', 'SKILL.md'))}
        self.assertEqual(listed, dirs)

    def test_스킬_수(self):
        n = len(glob.glob(os.path.join(ROOT, 'skills', '*', 'SKILL.md')))
        self.assertIn(f'스킬 {n}개', README)

    def test_본문_말투(self):
        body = re.sub(r'```.*?```', '', README, flags=re.S)
        ban = [h for h in tc.check(body) if h[0] == '금지']
        self.assertEqual(ban, [])


if __name__ == '__main__':
    unittest.main()
