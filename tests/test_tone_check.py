"""tone_check 시험. 규칙 목록과 따로, 꼭 걸려야 하는 문장과 걸리면 안 되는 문장을 둔다.
규칙 하나를 지워도 자체 시험(--self-test)은 그 규칙을 안 돌리니 못 잡는다. 여기서 잡는다.
"""
import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.environ.get('TONE_CHECK') or os.path.join(HERE, '..', 'skills', 'mail-final-check', 'scripts', 'tone_check.py')
spec = importlib.util.spec_from_file_location('tone_check', PATH)
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)

MUST_FAIL = [
    '하시는 일 잘 되시길 바랍니다.',
    '참가자 반응까지 정리해 드립니다.',
    '마음이 머무는 공간을 만듭니다.',
    '신청은 계속 받습니다 — 마감은 금요일입니다.',
    '«행사 안내»를 보냅니다.',
    '자료를 금요일까지 보내주셔야 합니다.',
    '**중요** 회신 부탁드립니다.',
    '감사합니다 \U0001F64F',
]
MUST_PASS = [
    '안녕하세요, 다음 주 화요일 행사 건으로 연락드립니다.',
    '참가자 40명의 작품 목록을 금요일까지 보내드리겠습니다.',
    '2-4명이 한 팀이고, 11시부터 20시까지 진행합니다.',
    '회신은 이 메일로 주시면 됩니다. 감사합니다.',
]


class 걸려야_하는_문장(unittest.TestCase):
    def test_금지(self):
        for s in MUST_FAIL:
            self.assertTrue(any(h[0] == '금지' for h in tc.check(s)), s)


class 걸리면_안_되는_문장(unittest.TestCase):
    def test_깨끗(self):
        for s in MUST_PASS:
            self.assertEqual([h for h in tc.check(s) if h[0] == '금지'], [], s)


class 자체_시험(unittest.TestCase):
    def test_self_test(self):
        self.assertEqual(tc.self_test(), 0)


if __name__ == '__main__':
    unittest.main()
