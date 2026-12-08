"""Claude 디렉토리에 낼 판(directory/)을 원본에서 만든다.

  python3 tools/build_directory.py          # directory/ 를 다시 만든다
  python3 tools/build_directory.py --check  # directory/ 가 원본과 맞는지만 본다 (CI)

directory/ 는 이 스크립트가 만든 생성물이다. 직접 고치지 않는다. 고칠 곳은 skills/ 원본이다.

왜 따로 만드나: 디렉토리는 인증된 조직이 아니면 훅(command), 스크립트(.py),
plugin.json 의 모르는 칸(network)을 받지 않는다. 그래서 디렉토리 판은 스킬 글만 담고,
검사기와 경비원은 깃허브 판(Claude Code 플러그인)에만 둔다.
"""
import csv
import filecmp
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_NAME = "directory"
REPO = "https://github.com/yoo-jaewon/korean-outreach-mail"

LEDGER_TSV = ROOT / "templates" / "연락장부.tsv"
LEDGER_MD = "skills/mail-inbox-review/references/contact-ledger.md"

TONE_CMD = "`python3 ../mail-final-check/scripts/tone_check.py 초안.txt`, 금지 0건까지"
TONE_EYE = "mail-final-check 의 references/banned-phrases.md 와 하나씩 대조해 걸리는 것 0건까지"

NOTE = (
    "> 디렉토리 판: 이 판에는 말투 검사기(tone_check.py), 링크 문서 도구(link_doc.py), "
    "보내기 전 경비원(send_guard.py)이 들어 있지 않다. 아래에서 그 도구를 부르라는 줄은 "
    "references 의 표로 눈으로 점검하는 것으로 대신한다. 도구까지 쓰려면 "
    f"{REPO} 의 Claude Code 판을 깐다.\n\n"
)

PLUGIN = {
    "name": "korean-outreach-mail",
    "displayName": "협력 메일 꾸러미",
    "description": "기관·기업·학교·가게에 협력과 후원을 부탁하고, 답장에 대응하고, "
                   "결과를 보고하는 한국어 메일 스킬 8개. 들어온 메일을 훑어 한 건씩 답장 초안까지 같이 끝낸다.",
    "version": "0.1.0",
    "license": "MIT",
    "keywords": ["email", "outreach", "korean", "partnership", "sponsorship", "writing", "inbox"],
    "author": {"name": "Jaewon Yoo"},
    "homepage": REPO,
    "repository": REPO,
    "supportUrl": REPO + "/issues",
    "documentationUrl": REPO + "#readme",
}

README = f"""# 협력 메일 꾸러미 (디렉토리 판)

기관·기업·학교·가게에 협력과 후원을 부탁하고, 답장에 대응하고, 결과를 보고하는 한국어 메일 스킬 8개입니다.
들어온 메일을 훑어 답할 것을 고르고, 한 건씩 주고받은 표와 답장 초안까지 같이 끝냅니다.

혼자 메일을 보내지 않습니다. 초안 전문을 보여 주고, "보내"를 들은 뒤에만 보냅니다.

이 판에는 스킬 글만 들어 있습니다. 말투 검사기와 보내기 전 경비원(훅)까지 쓰려면
{REPO} 의 Claude Code 판을 까세요.

라이선스: MIT
"""


def ledger_markdown():
    with LEDGER_TSV.open(encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    head, body = rows[0], rows[1:]
    lines = ["# 연락 장부 틀", "",
             "보낸 곳을 한 줄씩 적는 표다. 사용자가 정한 곳에 이 표를 복사해 쓴다. 첫 줄은 예시다.", "",
             "| " + " | ".join(head) + " |",
             "|" + "---|" * len(head)]
    for r in body:
        r = r + [""] * (len(head) - len(r))
        r = ["[주소]" if "@" in c else c for c in r]  # 예시 주소도 공개 검사에 걸린다
        lines.append("| " + " | ".join(c.replace("|", "/") for c in r) + " |")
    return "\n".join(lines) + "\n"


def transform(rel, text):
    text = text.replace(TONE_CMD, TONE_EYE)
    text = text.replace("꾸러미 뿌리의 templates/연락장부.tsv", "references/contact-ledger.md")
    text = text.replace("templates/연락장부.tsv", "mail-inbox-review 의 references/contact-ledger.md")
    if rel == "skills/mail-final-check/SKILL.md":
        end = text.index("\n---", 3) + len("\n---\n")
        text = text[:end] + "\n" + NOTE + text[end:].lstrip("\n")
    return text


def build(dest):
    if dest.exists():
        shutil.rmtree(dest)
    (dest / ".claude-plugin").mkdir(parents=True)
    (dest / ".claude-plugin" / "plugin.json").write_text(
        json.dumps(PLUGIN, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for src in sorted((ROOT / "skills").rglob("*.md")):
        rel = src.relative_to(ROOT).as_posix()
        if "/scripts/" in rel:
            continue
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(transform(rel, src.read_text(encoding="utf-8")), encoding="utf-8")
    (dest / LEDGER_MD).write_text(ledger_markdown(), encoding="utf-8")
    (dest / "README.md").write_text(README, encoding="utf-8")
    shutil.copy(ROOT / "LICENSE", dest / "LICENSE")
    # 목록 아이콘. 처음 제출할 때 한 번만 정해진다 (512-2048px 정사각 PNG)
    shutil.copy(ROOT / "assets" / "hackon-logo.png", dest / ".claude-plugin" / "icon.png")


def same_tree(a, b):
    c = filecmp.dircmp(a, b)
    if c.left_only or c.right_only or c.diff_files or c.funny_files:
        return False
    return all(same_tree(Path(a) / d, Path(b) / d) for d in c.common_dirs)


def main():
    out = ROOT / OUT_NAME
    if "--check" in sys.argv:
        with tempfile.TemporaryDirectory() as t:
            fresh = Path(t) / OUT_NAME
            build(fresh)
            if not out.exists() or not same_tree(fresh, out):
                sys.exit("directory/ 가 원본과 다르다. python3 tools/build_directory.py 로 다시 만든다.")
        print("directory/ 는 원본과 같다.")
        return
    build(out)
    left = [p for p in out.rglob("*") if p.is_file() and p.suffix not in (".md", ".json", ".png", "") ]
    if left:
        sys.exit(f"디렉토리 판에 들어가면 안 되는 파일: {left}")
    print(f"만듦: {out}")


if __name__ == "__main__":
    main()
