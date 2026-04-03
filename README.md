# Virtual AI Bot

Neuro-sama 스타일의 AI 버츄얼 유튜버 봇. YouTube 라이브와 치지직(Chzzk)에서 실시간 채팅에 응답하는 AI VTuber.

## 주요 기능

- **실시간 채팅 응답** - YouTube/치지직 라이브 채팅을 읽고 AI가 음성으로 답변
- **Live2D 아바타** - 감정에 따른 표정 변화 + 립싱크
- **시각 인식** - 화면 캡처 후 AI가 분석 (Gemini Vision)
- **채팅 관리** - 후원 우선, 스팸 필터링, 우선순위 큐

## 기술 스택

| 구성요소 | 기술 | 비용 |
|---------|------|------|
| LLM | Gemini 2.0 Flash | 무료 |
| TTS | Edge TTS (한국어) | 무료 |
| 시각 인식 | Gemini Flash Vision | 무료 |
| YouTube 채팅 | pytchat | 무료 |
| 치지직 채팅 | chzzkpy | 무료 |
| 백엔드 | Python / FastAPI | - |
| 프론트엔드 | pixi-live2d-display | - |
| 방송 송출 | OBS Studio 브라우저 소스 | 무료 |

## 설치

```bash
# 1. 클론
git clone https://github.com/kaeba0616/virtualAIBot.git
cd virtualAIBot

# 2. 가상환경 + 의존성 설치
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# 3. 환경변수 설정
cp .env.example .env
# .env 파일을 열어 API 키 입력
```

## 환경변수 설정

`.env` 파일에 아래 값들을 입력:

```env
# 필수: Google AI Studio에서 발급 (https://aistudio.google.com)
GEMINI_API_KEY=your_key_here

# 사용할 모델 (기본값: gemini-2.0-flash)
GEMINI_MODEL=gemini-2.0-flash

# 선택: 치지직 연동 시 (https://chzzk.gitbook.io/chzzk)
CHZZK_CLIENT_ID=your_id
CHZZK_CLIENT_SECRET=your_secret
CHZZK_CHANNEL_ID=your_channel_id

# 선택: YouTube 라이브 연동 시
YOUTUBE_VIDEO_ID=your_video_id
```

## 실행

```bash
source .venv/bin/activate
python -m backend.main
```

브라우저에서 `http://localhost:8000` 접속 후 테스트 패널에서 메시지 입력.

## OBS 연동

1. OBS Studio에서 **소스 추가 > 브라우저** 선택
2. URL: `http://localhost:8000`
3. 너비/높이: 1920x1080
4. 투명 배경으로 아바타만 표시됨

## 프로젝트 구조

```
virtualAIBot/
├── backend/
│   ├── main.py           # FastAPI 서버 + WebSocket
│   ├── config.py          # 환경변수 설정
│   ├── core/
│   │   ├── llm.py         # Gemini Flash LLM 클라이언트
│   │   ├── tts.py         # Edge TTS 음성 생성
│   │   ├── vision.py      # 화면 캡처 + Vision AI
│   │   └── memory.py      # 대화 기록 관리
│   ├── chat/
│   │   ├── youtube.py     # YouTube 라이브 채팅
│   │   ├── chzzk.py       # 치지직 채팅
│   │   └── manager.py     # 채팅 큐 + 우선순위
│   └── character/
│       ├── persona.py     # 캐릭터 성격 관리
│       └── expressions.py # 감정 → 표정 매핑
├── frontend/
│   ├── index.html         # Live2D 뷰어 + 오버레이
│   └── js/                # WebSocket, 오디오, Live2D
├── characters/
│   └── default/           # 기본 캐릭터 "아이리"
├── .env.example
└── pyproject.toml
```

## 캐릭터 커스텀

`characters/` 폴더에 새 디렉토리를 만들고 아래 파일 작성:

- `config.yaml` - 이름, 성격, 말투, 금지어
- `persona.txt` - 시스템 프롬프트 (자유 형식)

`.env`에서 `DEFAULT_CHARACTER=디렉토리명`으로 변경.

## 데이터 흐름

```
시청자 채팅 → 채팅 매니저 (필터링/우선순위) → Gemini Flash (응답 생성)
→ Edge TTS (음성 변환) → WebSocket → Live2D 표정 + 립싱크 + 자막
→ OBS 브라우저 소스 → 방송 송출
```
