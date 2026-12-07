"""SKILL.md 가 가리키는 스킬 이름과 파일이 실제로 있는지 본다."""
import glob
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SKILLS = {os.path.basename(os.path.dirname(p)): p for p in glob.glob(os.path.join(ROOT, 'skills', '*', 'SKILL.md'))}


class 가리킴(unittest.TestCase):
    def test_스킬_이름(self):
        for name, p in SKILLS.items():
            text = open(p, encoding='utf-8').read()
            for ref in set(re.findall(r'\bmail-[a-z]+(?:-[a-z]+)*\b', text)):
                self.assertIn(ref, SKILLS, f'{name} 이 없는 스킬 {ref} 를 가리킴')

    def test_참고_파일(self):
        for name, p in SKILLS.items():
            base = os.path.dirname(p)
            text = open(p, encoding='utf-8').read()
            for ref in set(re.findall(r'((?:\.\./[\w\-]+/)?(?:references|examples|scripts)/[\w.\-]+\.(?:md|py))', text)):
                self.assertTrue(os.path.exists(os.path.join(base, ref)) or os.path.exists(os.path.join(ROOT, ref)),
                                f'{name}: {ref} 없음')

    def test_설명_합계(self):
        total = 0
        for p in SKILLS.values():
            m = re.search(r'^description:\s*(.*)$', open(p, encoding='utf-8').read(), re.M)
            total += len(m.group(1))
        self.assertLessEqual(total, 5000, f'설명 합계 {total}자')


if __name__ == '__main__':
    unittest.main()
