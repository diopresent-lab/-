# DIO Present Instagram

DIO Present 인스타그램 카드뉴스 작업물과 제작 도구.

## 인스타 릴스 성과 리포트

`tools/insta_report.py`는 Windsor.ai instagram 커넥터에서 최근 30일 데이터를 받아
릴스별 조회수, 3초 이탈률, 평균 시청 시간, 저장/공유와 팔로워 증감을 마크다운으로 정리합니다.
외부 패키지 없이 Python 3.9+ 표준 라이브러리만 씁니다.

```bash
export WINDSOR_API_KEY=...        # 필수: Windsor.ai API 키
export WINDSOR_IG_ACCOUNT=...     # 선택: 연결된 계정이 여러 개일 때 계정 ID
python tools/insta_report.py -o reports/ig_report.md   # --days 14 로 기간 변경

# API 키 없이 샘플 데이터로 확인
python tools/insta_report.py --sample tests/fixtures/windsor_sample.json

# 테스트
python -m unittest discover -s tests
```

## 릴스 업로드 자동화 (`tools/ig_upload`)

Instagram Graph API(비즈니스·크리에이터 계정)로 릴스 영상과 캡션을 올립니다.

### 준비
1. 계정마다 Facebook 페이지에 연결된 Instagram 비즈니스/크리에이터 계정과,
   `instagram_basic`, `instagram_content_publish`, `pages_read_engagement` 권한이 있는 장기 액세스 토큰이 필요합니다.
2. 계정 목록은 `config/ig_accounts.json` 에 있습니다 (현재 `diopresent`, `aimusic_chart`). 비밀값은 넣지 않습니다.
3. 토큰과 IG 사용자 ID는 환경변수로 넣습니다. 형식은 `.env.example` 참고:
   `IG_<계정키 대문자>_ACCESS_TOKEN`, `IG_<계정키 대문자>_USER_ID`
4. `pip install -r requirements.txt`

### 사용법
```bash
# 실제 업로드 없이 검증과 요청 계획만 확인
python -m tools.ig_upload --account aimusic_chart \
  --video reels_2026-11-21/건축과음악사이_릴스.mp4 --caption-file caption.txt --dry-run

# 실제 업로드 (여러 계정: --account 반복, 또는 --all)
python -m tools.ig_upload --account diopresent --account aimusic_chart --video reel.mp4 --caption "캡션 #해시태그"
```
옵션: `--video-url`(공개 https 주소), `--no-feed`(피드 공유 안 함), `--cover-url`, `--thumb-offset-ms`.

업로드 전 확인 항목: mp4/mov, 300MB 이하, 캡션 2200자·해시태그 30개·멘션 20개 이하.

### 계정 추가
`config/ig_accounts.json` 의 `accounts` 에 키를 하나 추가하고 해당 환경변수 두 개를 설정하면 됩니다.

### 테스트
```bash
python -m pytest -q tests
```

## Claude Code 무료 도구 5개 설치 (`tools/setup_claude_tools.sh`)

Claude Code 토큰을 아껴 주는 CodeBurn, Serena, RTK, AnyDoc, Code Mode를 한 번에 설치하고 Claude Code에 연결합니다.
Node.js 22.15+와 `claude` CLI가 필요하고, uv가 없으면 스크립트가 설치합니다.

```bash
bash tools/setup_claude_tools.sh   # macOS / Linux / WSL
```

| 도구 | 하는 일 | Claude Code 연결 |
|---|---|---|
| CodeBurn | 토큰·비용이 어디에 쓰였는지 대시보드 | `codeburn` MCP |
| Serena | 파일 전체 대신 함수·클래스 단위로 코드 탐색 (GPL-3.0) | `serena` MCP |
| RTK | git·테스트 등 명령 출력을 압축 | `rtk init -g` 훅 |
| AnyDoc | docx·xlsx·pptx·pdf → 마크다운 | 스킬 |
| Code Mode | 여러 도구 호출을 코드 한 번으로 묶는 내장 실험 기능 | `~/.claude/settings.json` 의 `env` |

설치 후 Claude Code를 다시 켜야 적용됩니다. 확인: `codeburn`, `rtk gain`, Claude Code 안에서 `/mcp`.
