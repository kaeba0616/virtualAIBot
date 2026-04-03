const WS_URL = `ws://${window.location.host}/ws`;

const wsClient = new WebSocketClient(WS_URL);
const audioPlayer = new AudioPlayer();
const live2dManager = new Live2DManager("live2d-canvas");

// DOM elements
const statusEl = document.getElementById("status");
const currentChatEl = document.getElementById("current-chat");
const platformBadge = document.getElementById("chat-platform");
const chatUsername = document.getElementById("chat-username");
const chatText = document.getElementById("chat-text");
const botResponseEl = document.getElementById("bot-response");
const responseText = document.getElementById("response-text");
const subtitleArea = document.getElementById("subtitle-area");
const subtitleText = document.getElementById("subtitle-text");
const testInput = document.getElementById("test-input");
const testSend = document.getElementById("test-send");

let hideTimeout = null;

// Initialize
async function init() {
    // Live2D 모델 경로 (models 폴더에 모델이 있으면 로드)
    // 모델이 없으면 텍스트 전용 모드로 동작
    await live2dManager.init(null);

    // Audio → 립싱크 연결
    audioPlayer.onVolumeUpdate = (volume) => {
        live2dManager.setMouthOpen(volume);
    };

    audioPlayer.onPlayEnd = () => {
        hideSubtitle();
    };

    // WebSocket
    wsClient.onStatusChange = (status) => {
        statusEl.textContent = status === "connected" ? "연결됨 ✓" : "재연결 중...";
        statusEl.style.color = status === "connected" ? "#4ade80" : "#fbbf24";
    };

    wsClient.onMessage = handleServerMessage;
    wsClient.connect();
}

function handleServerMessage(data) {
    if (data.type === "response") {
        showChat(data.platform, data.username, data.original_text);
        showResponse(data.text);
        showSubtitle(data.text);

        if (data.expression) {
            live2dManager.setExpression(data.expression);
        }

        if (data.audio) {
            audioPlayer.playBase64(data.audio);
        }

        // 일정 시간 후 채팅/응답 숨김
        clearTimeout(hideTimeout);
        hideTimeout = setTimeout(() => {
            currentChatEl.classList.add("hidden");
            botResponseEl.classList.add("hidden");
        }, 10000);
    }
}

function showChat(platform, username, text) {
    platformBadge.textContent = platform;
    platformBadge.className = `platform-badge ${platform}`;
    chatUsername.textContent = username + ":";
    chatText.textContent = text;
    currentChatEl.classList.remove("hidden");
}

function showResponse(text) {
    responseText.textContent = text;
    botResponseEl.classList.remove("hidden");
}

function showSubtitle(text) {
    subtitleText.textContent = text;
    subtitleArea.classList.remove("hidden");
}

function hideSubtitle() {
    setTimeout(() => {
        subtitleArea.classList.add("hidden");
    }, 1000);
}

// Test panel
testSend.addEventListener("click", sendTestMessage);
testInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") sendTestMessage();
});

function sendTestMessage() {
    const text = testInput.value.trim();
    if (!text) return;

    wsClient.send({
        type: "chat",
        text: text,
        username: "테스터",
        platform: "direct",
    });

    testInput.value = "";
}

// Start
init();
