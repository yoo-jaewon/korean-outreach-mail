"""send_guard 시험. 실행: python3 -m unittest discover -s tests"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.environ.get('SEND_GUARD') or os.path.join(HERE, '..', 'scripts', 'send_guard.py')
AT = '@' + 'example.com'  # 공개전검사가 예시 주소도 막으니 실행할 때 조립한다
SEND = 'mcp__claude_ai_Gmail__send_message'
DRAFT = 'mcp__claude_ai_Gmail__create_draft'


def transcript(last_words):
    f = tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8')
    rows = [
        {'type': 'user', 'message': {'content': '메일 초안 써 줘'}},
        {'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': '초안입니다'}]}},
        {'type': 'user', 'message': {'content': last_words}},
        {'type': 'user', 'message': {'content': [{'type': 'tool_result', 'content': 'ok'}]}},
        {'type': 'user', 'message': {'content': '<system-reminder>무시</system-reminder>'}},
    ]
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
    f.close()
    return f.name


def run(tool, inp, last_words=None, env=None):
    ev = {'tool_name': tool, 'tool_input': inp}
    if last_words is not None:
        ev['transcript_path'] = transcript(last_words)
    p = subprocess.run([sys.executable, GUARD], input=json.dumps(ev, ensure_ascii=False),
                       capture_output=True, text=True, env={**os.environ, **(env or {})})
    if not p.stdout.strip():
        return None
    o = json.loads(p.stdout)['hookSpecificOutput']
    return o['permissionDecision'] + ': ' + o['permissionDecisionReason']


BODY = {'to': 'a' + AT, 'subject': '협조 요청', 'body': '안녕하세요. 다음 주 행사 안내 드립니다.'}


class 보내라는말(unittest.TestCase):
    def test_분명히_보내면_통과(self):
        for w in ['ㅇㅇ 보내', '보내', '검토하고 보내', '이대로 발송해', 'send it']:
            self.assertIsNone(run(SEND, BODY, w), w)

    def test_보여달라는_말이면_막힘(self):
        for w in ['보내보자', '보내볼까', '초안 줘봐', '이거 어때', '줘볼래']:
            self.assertIsNotNone(run(SEND, BODY, w), w)

    def test_발송과_보여달라가_섞이면_막힘(self):
        for w in ['발송 초안 줘봐', 'send 전에 보여줘']:
            self.assertIn('보여 달라', run(SEND, BODY, w) or '', w)

    def test_초안을_보내는_도구도_말을_봄(self):
        self.assertIsNotNone(run('mcp__x__send_draft', BODY, '보내보자'))
        self.assertIsNone(run('mcp__x__send_draft', BODY, 'ㅇㅇ 보내'))

    def test_보내지_말라면_막힘(self):
        self.assertIn('보내지 말라', run(SEND, BODY, '아직 보내지 마') or '')

    def test_보내가_없으면_막힘(self):
        self.assertIn('없습니다', run(SEND, BODY, '좋네') or '')

    def test_기록이_없으면_막힘(self):
        self.assertIsNotNone(run(SEND, BODY))

    def test_초안은_말을_안_봄(self):
        self.assertIsNone(run(DRAFT, BODY, '보내보자'))


class 막기와_묻기(unittest.TestCase):
    def test_말이_애매하면_묻는다(self):
        self.assertTrue((run(SEND, BODY, '보내보자') or '').startswith('ask:'))

    def test_규칙_위반은_막는다(self):
        self.assertTrue((run(SEND, {**BODY, 'bcc': ['b' + AT]}, 'ㅇㅇ 보내') or '').startswith('deny:'))

    def test_규칙_위반과_애매한_말이_같이면_막는다(self):
        self.assertTrue((run(SEND, {**BODY, 'bcc': ['b' + AT]}, '보내보자') or '').startswith('deny:'))


class 숨은참조(unittest.TestCase):
    def test_목록(self):
        self.assertIn('숨은참조', run(DRAFT, {**BODY, 'bcc': ['b' + AT, 'c' + AT]}) or '')

    def test_글자(self):
        self.assertIn('숨은참조', run(DRAFT, {**BODY, 'bcc': 'b' + AT + ', c' + AT}) or '')

    def test_끄기(self):
        self.assertIsNone(run(DRAFT, {**BODY, 'bcc': ['b' + AT]}, env={'OUTREACH_GUARD_ALLOW_BCC': '1'}))


class 링크와_첨부(unittest.TestCase):
    def test_본문_주소(self):
        for t in ['자세한 건 mysite.kr 에서', 'https://example.com/a 참고', 'www.example.org']:
            self.assertIn('주소 모양', run(DRAFT, {**BODY, 'body': t}) or '', t)

    def test_메일주소는_통과(self):
        self.assertIsNone(run(DRAFT, {**BODY, 'body': '회신은 hi' + AT + ' 으로 부탁드립니다.'}))

    def test_txt_csv(self):
        self.assertIn('txt', run(DRAFT, {**BODY, 'attachments': ['/tmp/명단.csv']}) or '')

    def test_pdf는_통과(self):
        self.assertIsNone(run(DRAFT, {**BODY, 'attachments': ['/tmp/안내.pdf']}))


class 고장나면_통과(unittest.TestCase):
    def test_이상한_입력(self):
        p = subprocess.run([sys.executable, GUARD], input='{깨진', capture_output=True, text=True)
        self.assertEqual((p.returncode, p.stdout), (0, ''))


if __name__ == '__main__':
    unittest.main()
