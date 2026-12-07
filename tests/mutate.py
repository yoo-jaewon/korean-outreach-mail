"""변이 검사: 경비원의 한 부분을 일부러 망가뜨린 사본으로 시험을 돌려, 시험이 실패하는지 본다.
실패하지 않는 변이가 있으면 그 부분을 지키는 시험이 없다는 뜻이다.
실행: python3 tests/mutate.py
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, '..', 'scripts', 'send_guard.py'), encoding='utf-8').read()

MUTANTS = [
    ('숨은참조 검사 끄기', "        if bcc:\n", "        if False:\n"),
    ('링크 검사 끄기', "        if hits:\n", "        if False:\n"),
    ('txt·csv 검사 끄기', "    if files:\n", "    if False:\n"),
    ('보여 달라는 말 통과시키기', "    if look:\n", "    if False:\n"),
    ('보내지 말라는 말 무시', "    if DONT.search(msg):", "    if False:"),
    ('분명히 시키는 말도 막기', "    if STRONG.search(msg):", "    if False:"),
    ('애매한 말도 묻지 않고 통과', "            ask.append(", "            (lambda *a: None)("),
    ('규칙 위반을 묻기로 낮추기', "'deny' if why else 'ask'", "'ask'"),
    ('보내는 도구를 초안처럼 취급', "    is_send = bool(SEND_VERB.search(tool))", "    is_send = False"),
    ('메일 주소 지우기 빼기', "EMAIL.sub(' ', text or '')", "(text or '')"),
]

bad = 0
for name, a, b in MUTANTS:
    if a not in SRC:
        print(f'찾을 줄 없음  {name}  (send_guard.py 가 바뀌었으면 이 목록도 고친다)')
        bad += 1
        continue
    with tempfile.NamedTemporaryFile('w', suffix='.py', delete=False, encoding='utf-8') as f:
        f.write(SRC.replace(a, b, 1))
    r = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', HERE, '-p', 'test_send_guard.py'],
                       capture_output=True, text=True, env={**os.environ, 'SEND_GUARD': f.name})
    caught = r.returncode != 0
    print(('잡힘      ' if caught else '안 잡힘   ') + name)
    bad += not caught
print('결과:', '모든 변이가 잡힘' if not bad else f'{bad}개 안 잡힘')
sys.exit(1 if bad else 0)
