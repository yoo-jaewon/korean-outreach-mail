#!/usr/bin/env python3
"""send_guard — 메일이 나가기 직전에 막는 경비원 (Claude Code PreToolUse 훅).

메일 보내기·답장·전달·초안 도구가 불리기 직전에 넷을 본다.

  1. 숨은참조(bcc)에 사람이 들어 있다            → 막는다. 여러 명이면 한 명씩 따로 보낸다.
  2. 본문·제목에 주소 모양 글자가 있다           → 막는다. Gmail 연결 도구는 본문 링크를
                                                    google.com/url?q=... 우회 주소로 바꿔 보낸다.
  3. txt·csv 를 붙였다                          → 막는다. 받는 쪽에서 한글이 깨진다.
  4. (보내기·답장·전달일 때만) 사람이 마지막에 한 말에 "보내"가 분명하지 않다
                                                  → 막지 않고 사람에게 확인 창을 띄운다(ask).
                                                    "보내보자", "줘봐", "초안" 은 보여 달라는 뜻일 때가 많다.
1-3 은 규칙이라 막고(deny), 4 는 말을 읽어 짐작하는 것이라 사람에게 묻는다(ask).

초안 만들기는 4번을 보지 않는다. 초안은 사람이 보고 고칠 수 있으니까.
이 파일이 터지면 아무것도 막지 않고 통과시킨다(fail-open). 고장 난 경비원이 메일을 못 보내게 하면
사람들은 경비원을 지운다.

끄기(환경변수, 하나씩):
  OUTREACH_GUARD_ALLOW_LINKS=1   2번을 끈다 (링크를 바꾸지 않는 메일 도구를 쓸 때)
  OUTREACH_GUARD_ALLOW_BCC=1     1번을 끈다
  OUTREACH_GUARD_NO_SEND_WORD=1  4번을 끈다
"""
import json
import os
import re
import sys

TLD = ('com|net|org|kr|io|ai|co|app|dev|me|so|xyz|works|site|page|link|ly|gg|tv|edu|gov|info|biz|'
       'us|jp|cn|uk|world|team|tech|store|shop|online|studio|design|live|news|blog|cloud|fm|to|sh')
EMAIL = re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+')
ADDR = re.compile(r'https?://\S+|www\.\S+|(?<![\w.-])[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9-]+)*\.(?:'
                  + TLD + r')(?![a-z0-9-])', re.I)
TEXT_FIELDS = ('body', 'htmlBody', 'html_body', 'subject', 'text')
BADFILE = re.compile(r'[^\s"/:]+\.(?:txt|csv)$', re.I)

# 이름에 send·reply·forward 가 들어간 도구는 실제로 내보낸다고 본다(send_draft 포함).
SEND_VERB = re.compile(r'(send|reply|forward)', re.I)

# 분명히 시키는 꼴: "보내", "ㅇㅇ 보내", "검토하고 보내", "보내줘", "발송해", "보내자"
STRONG = re.compile(r'(?:^|\s|[,.])(?:보내(?:줘|주세요|요|자|라)?|발송\s*(?:해|하자|해줘|해요))(?=$|\s|[.!,~])')
# 약하게 시키는 꼴(영어 등): 보여 달라는 말이 없을 때만 보낸다
SEND_OK = re.compile(r'(\bsend\b|\bship it\b|발송)', re.I)
# 보여 달라는 말
LOOK_ONLY = re.compile(r'(보내\s*보|보내\s*볼|보내\s*봐|줘\s*봐|줘\s*볼|보여|초안|어때|어떨|draft|show me)', re.I)
# 보내지 말라는 말
DONT = re.compile(r'(보내지\s*마|보내지\s*말|보내면\s*안|don\'?t\s+send|do not send)', re.I)


def addresses(text):
    return [m.group(0) for m in ADDR.finditer(EMAIL.sub(' ', text or ''))]


def walk_strings(o, key=''):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk_strings(v, k)
    elif isinstance(o, list):
        for v in o:
            yield from walk_strings(v, key)
    elif isinstance(o, str):
        yield key, o


def as_list(v):
    if not v:
        return []
    if isinstance(v, str):
        return [x for x in re.split(r'[,;\s]+', v) if x]
    if isinstance(v, list):
        return [x for x in v if x]
    return [v]


def last_human_message(transcript_path):
    """대화 기록에서 사람이 마지막으로 친 말. 도구 결과·시스템 알림은 건너뛴다."""
    if not transcript_path or not os.path.exists(transcript_path):
        return None
    last = None
    with open(transcript_path, encoding='utf-8', errors='ignore') as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get('type') != 'user':
                continue
            c = (d.get('message') or {}).get('content')
            if isinstance(c, list):
                c = ' '.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
            if not isinstance(c, str):
                continue
            c = c.strip()
            if not c or c.startswith('<'):
                continue
            last = c
    return last


def send_word_problem(msg):
    """사람 말이 '보내라'로 분명하면 None, 아니면 이유."""
    if msg is None:
        return '사람이 마지막에 한 말을 찾지 못했습니다'
    if DONT.search(msg):
        return f'마지막 말에 보내지 말라는 뜻이 있습니다: "{msg[:60]}"'
    if STRONG.search(msg):
        return None
    look = LOOK_ONLY.search(msg)
    if look:
        return f'"{look.group(0)}" 는 보여 달라는 뜻일 수 있습니다: "{msg[:60]}"'
    if SEND_OK.search(msg):
        return None
    return f'마지막 말에 "보내"가 없습니다: "{msg[:60]}"'


def judge(event):
    """(막을 이유 목록, 물을 이유 목록)"""
    tool = event.get('tool_name', '')
    inp = event.get('tool_input') or {}
    why = []
    ask = []

    if not os.environ.get('OUTREACH_GUARD_ALLOW_BCC'):
        bcc = as_list(inp.get('bcc') or inp.get('Bcc'))
        if bcc:
            why.append(f'숨은참조에 {len(bcc)}명이 있습니다. 여러 명에게는 한 명씩 따로 보내고, 첫 줄에 받는 분 이름을 넣습니다.')

    if not os.environ.get('OUTREACH_GUARD_ALLOW_LINKS'):
        hits = []
        for k in TEXT_FIELDS:
            hits += addresses(inp.get(k, '') if isinstance(inp.get(k), str) else '')
        if hits:
            why.append('본문에 주소 모양 글자가 있습니다: ' + ', '.join(sorted(set(hits))[:5])
                       + '. Gmail 연결 도구는 이것을 google.com 우회 주소로 바꿔 보냅니다. '
                       '말로 바꾸거나("행사 홈페이지 첫 화면"), 링크는 첨부 문서(docx·pdf) 안에 넣습니다.')

    files = sorted({m.group(0) for k, s in walk_strings(inp) if k not in TEXT_FIELDS
                    for m in [BADFILE.search(s.strip())] if m})
    if files:
        why.append(f'txt·csv 첨부가 있습니다: {", ".join(files)}. 받는 쪽에서 한글이 깨집니다. 글은 docx·pdf, 표는 xlsx 로 붙입니다.')

    is_send = bool(SEND_VERB.search(tool))
    if is_send and not os.environ.get('OUTREACH_GUARD_NO_SEND_WORD'):
        p = send_word_problem(last_human_message(event.get('transcript_path')))
        if p:
            to = ', '.join(as_list(inp.get('to')))[:80] or '모름'
            ask.append(f'{p}. 받는 사람: {to} / 제목: {str(inp.get("subject", ""))[:60]}. 정말 보낼까요?')

    return why, ask


def main():
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return 0
        why, ask = judge(json.loads(raw))
        if why or ask:
            print(json.dumps({'hookSpecificOutput': {
                'hookEventName': 'PreToolUse',
                'permissionDecision': 'deny' if why else 'ask',
                'permissionDecisionReason': '[보내기 전 경비원] ' + ' '.join(why or ask),
            }}, ensure_ascii=False))
        return 0
    except Exception:
        return 0


if __name__ == '__main__':
    sys.exit(main())
