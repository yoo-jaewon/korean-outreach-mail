<img src="assets/hackon-logo.png" alt="HACK:ON" width="88">

# 협력 메일 꾸러미 (korean-outreach-mail)

기관·기업·학교·가게에 협력과 후원을 부탁하고, 답장에 대응하고, 결과를 보고하는 한국어 메일을 Claude Code 가 사람이 쓴 것처럼 쓰게 하는 스킬 8개와, 메일이 나가기 직전에 막아 주는 경비원입니다.

A Claude Code plugin for Korean outreach email: eight skills for first contact, replies, follow-ups, sponsorship, apologies and thank-you reports, plus a pre-send guard hook.

## 고치기 전과 후

동아리 해커톤에 동네 카페 음료 협찬을 부탁하는 인스타 DM 입니다.

흔한 AI 초안 (예시)
```
안녕하세요 사장님! 저희 동아리 사람들이 카페에 정말 자주 와요!
간식이나 음료를 협찬해 주실 수 있을까요? 메뉴는 편하신 걸로 정해 주셔도 괜찮아요.
행사 포스터에 꼭 넣어 드릴게요. 사장님 가게가 더 번창하시길 바랍니다!
```

이 꾸러미를 쓴 초안 (실제 실행 결과)
```
안녕하세요, 사장님. [학교 이름] 창업 동아리 [동아리 이름]의 [이름]입니다.

[직접 와 본 사실 한 줄] 곳이라 제일 먼저 생각났어요.

12월 19일(토) [시간]에 학교 [장소]에서 30명이 모이는 해커톤을 열어요.
하루 동안 팀을 짜서 서비스 하나를 만들어 보는 행사예요.

학생 동아리라 예산이 빠듯해서요. 참가자 30명이 마실 음료 30잔을 협찬해 주실 수 있을까요?

행사 공지 게시물과 당일 안내판에 [카페 이름]을 넣고 계정도 태그할게요.
당일에는 저희가 가게로 받으러 갈게요.
[날짜]([요일])까지 행사 준비물을 정해야 해서, 그 전에 답 주시면 감사하겠습니다.
```

달라진 점
- 지어낸 친분 대신, 직접 겪은 사실을 넣을 빈칸을 남기고 꼭 바꾸라고 알려 줍니다.
- 부탁은 하나, 숫자로 닫힌 질문(음료 30잔)입니다. 더 가벼운 부탁은 거절을 받은 뒤에 냅니다.
- 실제로 할 수 있는 돌려줄 것만 적습니다. 축원, 느낌표, 허락하는 말투를 뺍니다.
- 초안을 보여 주고 멈춥니다. "보내"를 듣기 전에는 보내지 않습니다.

## In English

What it is. Eight Claude Code skills and one PreToolUse hook. They help Claude write Korean partnership and sponsorship email the way a careful junior person would write to someone senior: short, factual, one request per mail, and no AI-sounding blessings.

Where the rules came from. We collected 68 pairs of Claude drafts and the human edits made to them while running HACK:ON, a Seoul hackathon organizer. The edit we made most often was cutting things that were not needed.

The pre-send guard. The hook runs before any mail send, reply, forward or draft tool call. It blocks four things:
- Blind-copy recipients.
- Link-shaped text in the body. The Gmail connector rewrites body links into google.com redirect URLs.
- txt or csv attachments. Korean text breaks on the receiving side.
- Sends without a clear "send" from the human.

If the hook itself errors, it fails open, so it is a seatbelt and not a reason to skip review.

Install (Claude Code):
```
/plugin marketplace add yoo-jaewon/korean-outreach-mail
/plugin install korean-outreach-mail@korean-outreach-mail
```

Tests. The hook has unit tests plus mutation tests (`python3 tests/mutate.py`). Each part of the guard is broken on purpose to confirm that a test fails.

## 어디서 나온 방식인가

대학생 창업가가 학생 해커톤을 운영하면서 기관·대학·기업·가게 담당자와 주고받은 메일에서 나왔습니다. 그 과정에서 후원사 4곳이 함께했고, 16곳이 행사 소식을 직접 올려 주었습니다. 결과 보고를 받은 곳들은 답장에서 메일의 정성을 짚었습니다.

규칙은 감으로 정하지 않았습니다. Claude 가 쓴 초안을 사람이 고친 기록 68쌍, 실제로 받은 지적, 비슷한 실제 글 수십 개씩을 모은 레퍼런스 조사에서 뽑았습니다. 가장 많이 나온 고침은 "굳이 넣지 말자"였습니다.

## 바탕 원칙 일곱

1. 호의가 기본입니다. 거절도 넓게 받고, 끝줄은 답을 요구하지 않는 꼴로 다음을 엽니다.
2. 학생이 윗사람에게 씁니다. 짐작, 축원, 명령, 평가, 허락하는 말투를 쓰지 않고 내 사정과 사실만 씁니다.
3. 부탁은 한 메일에 하나, 상대 규모에 맞는 크기로 합니다. 상대가 얻는 것을 가장 구체적으로 씁니다.
4. 사람이 친 글처럼 짧게 씁니다. 검사기를 통과해도 소리 내어 한 번 읽습니다.
5. 사실은 원본에서 복사합니다. 확인 못 한 값은 빈칸으로 두고, 빠진 사람이 보이는 숫자는 쓰지 않습니다.
6. 보내는 것은 사람이 정합니다. 전문을 먼저 보여 주고, 여러 명이면 한 명씩 따로 보냅니다.
7. 기록하고 대조합니다. 보낸 곳은 연락 장부에 적고, 이미 연락한 곳인지 먼저 봅니다.

## 스킬 8개

| 스킬 | 언제 |
|---|---|
| mail-first-contact | 처음 연락하는 곳에 협력, 장소, 홍보를 부탁할 때 (메일, DM, 톡) |
| mail-sponsor-proposal | 기관·대학·기업에 후원이나 공동 개최를 제안할 때, 계약 뒤 연락 |
| mail-reply | 받은 답에 회신할 때, 특히 거절이나 미룸을 받았을 때 |
| mail-follow-up | 답이 없어 다시 여쭐 때 (두 번까지) |
| mail-apology | 실수를 사과하거나 정정을 부탁할 때 |
| mail-report | 행사가 끝나고 도와준 곳에 결과를 알리고 감사할 때 |
| mail-inbox-review | 들어온 메일을 훑어 답할 것을 고르고, 한 건씩 같이 끝낼 때 |
| mail-final-check | 보내기 직전에 말투, 기호, 사실, 링크, 첨부를 점검할 때 |

스킬은 평소 말로 부르면 알아서 불립니다("카페에 협찬 부탁 DM 써줘", "거절 답장 왔는데 뭐라고 하지"). 직접 부르려면 `/korean-outreach-mail:mail-first-contact` 처럼 씁니다.

## 보내기 전 경비원

플러그인으로 설치하면 메일 보내기·답장·전달·초안 도구가 불리기 직전에 자동으로 돕니다.

| 무엇을 보면 | 어떻게 |
|---|---|
| 숨은참조에 사람이 있다 | 막습니다. 여러 명에게는 한 명씩 따로 보냅니다 |
| 본문에 주소 모양 글자가 있다 | 막습니다. Gmail 연결 도구는 본문 링크를 우회 주소로 바꿔 보냅니다. 링크는 첨부 문서 안에 넣습니다 |
| txt·csv 를 붙였다 | 막습니다. 받는 쪽에서 한글이 깨집니다 |
| 사람이 마지막에 한 말에 "보내"가 분명하지 않다 | 받는 사람과 제목을 보여 주고 사람에게 묻습니다 |

경비원은 스스로 오류가 나면 아무것도 막지 않고 통과시킵니다. 경비원을 믿고 확인을 건너뛰지 않습니다.

## 설치

Claude Code 플러그인으로 (스킬과 경비원 모두)
```
/plugin marketplace add yoo-jaewon/korean-outreach-mail
/plugin install korean-outreach-mail@korean-outreach-mail
```

스킬만 (경비원은 오지 않습니다)
```
npx skills add yoo-jaewon/korean-outreach-mail
```

말투 검사기와 경비원은 파이썬 3 표준 라이브러리만 씁니다. 링크를 첨부 문서로 바꾸는 도구만 `pip install python-docx` 가 필요합니다.

## 하지 않는 일

혼자 메일을 보내지 않습니다. 대량 발송, 명단 긁어 오기, 스팸 도구가 아닙니다. 메일 계정에 로그인하거나 비밀번호를 다루지 않습니다. 자세한 것은 SCOPE.md 와 SECURITY.md 에 있습니다.

## 검사

```
python3 -m unittest discover -s tests
python3 tests/mutate.py
python3 skills/mail-final-check/scripts/tone_check.py --self-test
```

변이 검사(mutate.py)는 경비원의 각 부분을 일부러 망가뜨린 사본으로 시험을 돌려, 시험이 그 고장을 잡는지 봅니다. 통과만 하고 아무것도 지키지 않는 시험을 막기 위해서입니다.

## 만든 사람

HACK:ON 운영자. 학생 해커톤 HACK:ON 을 운영하며 쓴 메일에서 나온 방식입니다.

## 라이선스

MIT
