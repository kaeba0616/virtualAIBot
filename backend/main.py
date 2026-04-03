import asyncio
import json
import logging
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend import config
from backend.core.llm import LLMClient
from backend.core.tts import TTSEngine
from backend.core.memory import ConversationMemory
from backend.character.persona import CharacterManager
from backend.character.expressions import ExpressionMapper

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Virtual AI Bot")

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

llm_client: LLMClient | None = None
tts_engine: TTSEngine | None = None
character_manager: CharacterManager | None = None
expression_mapper: ExpressionMapper | None = None
conversation_memory: ConversationMemory | None = None

connected_clients: set[WebSocket] = set()


@app.on_event("startup")
async def startup():
    global llm_client, tts_engine, character_manager, expression_mapper, conversation_memory

    character_manager = CharacterManager(config.CHARACTERS_DIR)
    character_manager.load_character(config.DEFAULT_CHARACTER)

    expression_mapper = ExpressionMapper()

    conversation_memory = ConversationMemory(max_turns=20)

    llm_client = LLMClient(
        api_key=config.GEMINI_API_KEY,
        model=config.GEMINI_MODEL,
        system_prompt=character_manager.get_system_prompt(),
    )

    tts_engine = TTSEngine(voice=config.TTS_VOICE, rate=config.TTS_RATE)

    logger.info("Virtual AI Bot started successfully")


@app.get("/")
async def root():
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    connected_clients.add(ws)
    logger.info(f"Client connected. Total: {len(connected_clients)}")

    try:
        while True:
            data = await ws.receive_text()
            message = json.loads(data)
            await handle_message(ws, message)
    except WebSocketDisconnect:
        connected_clients.discard(ws)
        logger.info(f"Client disconnected. Total: {len(connected_clients)}")


async def handle_message(ws: WebSocket, message: dict):
    msg_type = message.get("type")

    if msg_type == "chat":
        await process_chat(ws, message)
    elif msg_type == "ping":
        await ws.send_text(json.dumps({"type": "pong"}))


async def process_chat(ws: WebSocket, message: dict):
    user_text = message.get("text", "")
    username = message.get("username", "시청자")
    platform = message.get("platform", "direct")

    if not user_text.strip():
        return

    conversation_memory.add_message("user", f"[{platform}] {username}: {user_text}")

    llm_response = await llm_client.generate(
        messages=conversation_memory.get_messages(),
    )

    text = llm_response["text"]
    emotion = llm_response["emotion"]

    conversation_memory.add_message("assistant", text)

    expression = expression_mapper.map_emotion(emotion)

    audio_data = await tts_engine.synthesize(text)

    response = {
        "type": "response",
        "text": text,
        "emotion": emotion,
        "expression": expression,
        "audio": audio_data,
        "username": username,
        "platform": platform,
        "original_text": user_text,
    }

    await broadcast(response)


async def broadcast(message: dict):
    payload = json.dumps(message)
    disconnected = set()
    for client in connected_clients:
        try:
            await client.send_text(payload)
        except Exception:
            disconnected.add(client)
    connected_clients.difference_update(disconnected)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host=config.HOST, port=config.PORT, reload=True)
