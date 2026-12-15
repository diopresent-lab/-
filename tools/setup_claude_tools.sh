#!/usr/bin/env bash
# Claude Code 한도를 아끼는 무료 도구 5개를 설치하고 Claude Code에 연결합니다.
#   CodeBurn (토큰 사용량 대시보드) · Serena (심볼 단위 코드 검색 MCP)
#   RTK (명령 출력 압축 훅) · AnyDoc (문서 → 마크다운) · Code Mode (내장 실험 기능)
#
# macOS / Linux / Windows(WSL·Git Bash)에서 실행:
#   bash tools/setup_claude_tools.sh
# 필요: Node.js 22.15+, curl, claude CLI.  uv 가 없으면 자동 설치합니다.
set -euo pipefail

say()  { printf '\n\033[1;32m▶ %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m! %s\033[0m\n' "$*"; }

command -v node   >/dev/null || { echo "Node.js 22.15+ 가 필요합니다: https://nodejs.org"; exit 1; }
command -v claude >/dev/null || { echo "claude CLI 가 필요합니다: npm install -g @anthropic-ai/claude-code"; exit 1; }
export PATH="$HOME/.local/bin:$PATH"

# 이미 등록된 MCP 서버는 건너뜁니다.
add_mcp() {
  local name=$1; shift
  if claude mcp get "$name" >/dev/null 2>&1; then
    echo "  '$name' MCP 는 이미 등록되어 있어요"
  else
    claude mcp add --scope user "$name" -- "$@"
  fi
}

say "1/5 CodeBurn: 토큰이 어디에 쓰이는지 보여주는 대시보드 (MIT)"
npm install -g codeburn
add_mcp codeburn npx -y codeburn mcp

say "2/5 Serena: 파일 통째 대신 함수·클래스 단위로 코드 읽기 (GPL-3.0, 개인 사용은 무료)"
if ! command -v uv >/dev/null; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi
uv tool install -p 3.13 serena-agent
serena init
add_mcp serena serena start-mcp-server --context claude-code --project-from-cwd

say "3/5 RTK: git·테스트 같은 명령 출력을 압축하는 훅 (MIT/Apache-2.0)"
if command -v brew >/dev/null; then
  brew install rtk
else
  curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh | sh
fi
# rtk-proxy 데몬은 별도 라이선스(BUSL-1.1)이므로 init 메뉴에서 물으면 No 를 골라도 됩니다.
rtk init -g --agent claude

say "4/5 AnyDoc: 워드·엑셀·PPT·PDF를 마크다운으로 변환 (MIT)"
npm install -g @firecrawl/anydoc
npx -y skills add firecrawl/anydoc || warn "AnyDoc 스킬 추가에 실패했어요. 'npx skills add firecrawl/anydoc' 를 직접 실행해 주세요"

say "5/5 Code Mode: Claude Code 내장 실험 기능 켜기"
SETTINGS="$HOME/.claude/settings.json"
mkdir -p "$HOME/.claude"
node -e '
  const fs = require("fs"), p = process.argv[1];
  const s = fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : {};
  s.env = Object.assign({}, s.env, { CLAUDE_CODE_EXPERIMENTAL_CODE_MODE: "1" });
  fs.writeFileSync(p, JSON.stringify(s, null, 2) + "\n");
' "$SETTINGS"
echo "  $SETTINGS 에 CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1 을 넣었어요"

say "설치 확인"
codeburn --version || true
serena --version 2>/dev/null | tail -1 || true
rtk --version && rtk init --show || true
anydoc --version || true
claude mcp list || true

cat <<'EOF'

완료! Claude Code를 완전히 껐다가 다시 켜야 RTK 훅과 Code Mode가 적용됩니다.
  - 토큰 사용 현황:  codeburn
  - RTK 절약 통계:   rtk gain
  - Serena 연결 확인: Claude Code 안에서 /mcp
  - Serena가 늦게 뜨면 셸 설정에 export MCP_TIMEOUT=60000 추가
EOF
