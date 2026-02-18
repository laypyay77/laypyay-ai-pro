from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx
import base64
import os
from dotenv import load_dotenv

# .env ဖိုင်ထဲက Key တွေကို ဖတ်ဖို့
load_dotenv()

app = FastAPI()

# Cloud ပေါ်မှာ အလုပ်လုပ်ဖို့ CORS ခွင့်ပြုချက်ပေးခြင်း
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://laypyayai.com",
        "https://api.laypyayai.com",
        "https://laypyay-ai.web.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 🔑 .env ထဲက Key တွေကို လှမ်းယူမယ်
GEMINI_KEY = os.getenv("GEMINI_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

@app.post("/chat")
async def chat(request: Request):
    try:
        data = await request.json()
        user_message = data.get("message", "")

        # Gemini API သို့ လှမ်းမေးခြင်း
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_KEY}",
                json={"contents": [{"parts": [{"text": user_message}]}]},
                timeout=30.0
            )
            result = response.json()
            ai_response = result['candidates'][0]['content']['parts'][0]['text']
            return {"reply": ai_response}
    except Exception as e:
        return {"error": str(e)}

@app.post("/generate-voice")
async def generate_voice(request: Request):
    try:
        data = await request.json()
        user_text = data.get("text", "")
        voice_map = {"female": "nova", "male": "onyx", "child": "alloy"}
        selected_voice = voice_map.get(data.get("voice"), "nova")

        # OpenAI Text-to-Speech သုံးပြီး အသံထုတ်ခြင်း
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/audio/speech",
                headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
                json={
                    "model": "tts-1-hd",
                    "input": user_text,
                    "voice": selected_voice,
                    "response_format": "mp3"
                },
                timeout=60.0
            )
            audio_base64 = base64.b64encode(response.content).decode('utf-8')
            return {"audioBase64": audio_base64}
    except Exception as e:
        return {"error": str(e), "audioBase64": ""}
@app.get("/")
def root():
    return {"status": "ok"}

@app.get("/health")
def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)