"""hooks.json 의 matcher 가 보내는 도구에만 걸리는지 본다."""
import json
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, '..', 'hooks', 'hooks.json'), encoding='utf-8'))
MATCHER = CFG['hooks']['PreToolUse'][0]['matcher']

SHOULD = ['mcp__claude_ai_Gmail__send_message', 'mcp__claude_ai_Gmail__reply', 'mcp__claude_ai_Gmail__forward',
          'mcp__claude_ai_Gmail__create_draft', 'mcp__claude_ai_Gmail__update_draft', 'mcp__gmail__send_email']
SHOULD_NOT = ['mcp__claude_ai_Gmail__search_threads', 'mcp__claude_ai_Gmail__get_thread',
              'mcp__claude_ai_Gmail__list_drafts', 'mcp__claude_ai_Gmail__delete_draft', 'Bash', 'Write']


class 훅_설정(unittest.TestCase):
    def test_걸려야_할_도구(self):
        for t in SHOULD:
            self.assertTrue(re.fullmatch(MATCHER, t), t)

    def test_걸리면_안_될_도구(self):
        for t in SHOULD_NOT:
            self.assertFalse(re.fullmatch(MATCHER, t), t)

    def test_경비원_파일이_있음(self):
        cmd = CFG['hooks']['PreToolUse'][0]['hooks'][0]['command']
        rel = re.search(r'\$\{CLAUDE_PLUGIN_ROOT\}/([^"]+)', cmd).group(1)
        self.assertTrue(os.path.exists(os.path.join(HERE, '..', rel)), rel)


if __name__ == '__main__':
    unittest.main()
