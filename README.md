# Voice AI Integration Patterns
### ElevenLabs + Python + Webhook Architecture

Production integration patterns for building enterprise voice AI systems with ElevenLabs. Built and battle-tested through real client deployments — including **Qitchen**, a live bilingual English/Spanish voice AI system for a Colombian restaurant chain.

---

## What's In This Repo

| File | What it does |
|---|---|
| `elevenlabs_voice_agent.py` | Core TTS integration — voice generation, streaming, bilingual routing |
| `webhook_handler.py` | Flask webhook server — CRM events → voice generation → delivery |
| `async_streaming.py` | Async version using Python asyncio and httpx for concurrent requests |
| `error_handling.py` | Retry logic with exponential backoff + automatic voice fallback |
| `tests/test_voice_agent.py` | Unit tests with pytest and mock API responses |
| `requirements.txt` | Python dependencies |

---

## Architecture Overview

```
External Event (CRM / n8n / Twilio)
          │
          ▼
  Webhook Handler (Flask)
          │
          ├─► verify signature
          ├─► parse event type + language
          └─► route to voice generator
                    │
                    ▼
         ElevenLabs API (eleven_multilingual_v2)
                    │
                    ▼
         Audio file / Twilio delivery / S3 URL
```

This is the same architecture pattern running in production for Dreemzy AI client deployments across healthcare, hospitality, and restaurant verticals.

---

## Live Production Deployment

**Qitchen** — bilingual restaurant voice AI  
Live at: [qitchen.dreemzy.com](https://qitchen.dreemzy.com)

- Real-time front-of-house ordering interactions
- Kitchen coordination announcements  
- Bilingual EN/ES via ElevenLabs `eleven_multilingual_v2`
- Integrated with Twilio for call handling + n8n for CRM sync
- Sandbox-validated for latency, NLP accuracy, and error recovery before production go-live

---

## Quick Start

```bash
git clone https://github.com/Pettybytes/voice-ai-integration-patterns
cd voice-ai-integration-patterns
pip install -r requirements.txt

# Set your API key
export ELEVENLABS_API_KEY=your_key_here

# Run the voice generation demo
python elevenlabs_voice_agent.py

# Run the webhook server
python webhook_handler.py
```

---

## 🔄 Async Streaming

For production systems requiring concurrent TTS requests, use the async implementation:

```python
from async_streaming import stream_speech_async, batch_tts_requests

# Single async stream
async for audio_chunk in stream_speech_async(text, voice_id, api_key):
    # Process chunk in real-time
    await send_to_client(audio_chunk)

# Batch concurrent requests (3x-5x faster than sequential)
texts = ["Message 1", "Message 2", "Message 3"]
audio_files = await batch_tts_requests(texts, voice_id, api_key)
```

**Performance:**
- Sequential: ~3 seconds per request (9 seconds total for 3 requests)
- Async batch: ~3 seconds total for 3 concurrent requests

---

## 🛡️ Error Handling

Production-grade retry logic with exponential backoff and automatic voice fallback:

```python
from error_handling import tts_with_fallback, robust_tts_call

# Automatic fallback to secondary voice on primary failure
audio = tts_with_fallback(
    text="Hello world",
    primary_voice="EXAVITQu4vr4xnSDxMaL",  # Try this first
    fallback_voice="onwK4e9ZLuTAKqWW03F9",  # Use this if primary fails
    api_key=api_key
)

# Retry with exponential backoff (1s → 2s → 4s delays)
audio = robust_tts_call(
    text="Important message",
    voice_id="voice_id",
    api_key=api_key,
    fallback_voice="backup_voice_id"  # Optional
)
```

**Features:**
- Exponential backoff: 1s → 2s → 4s (configurable)
- Max 3 retry attempts by default
- Automatic voice fallback on persistent failures
- Timeout protection (30s default)

---

## 🧪 Testing

Run the test suite:

```bash
pip install pytest pytest-asyncio
pytest tests/
```

**Test coverage:**
- Async streaming functionality
- Exponential backoff retry behavior
- Voice fallback activation
- Batch request concurrency
- Error handling edge cases
- Mock API responses (no live API calls during tests)

---

## Webhook Endpoints

### `POST /webhook/order`
Generates bilingual order confirmation audio from a structured order payload.

```json
{
  "order_id": "ORD-001",
  "language": "es",
  "items": ["Tacos al Pastor x2", "Agua de Jamaica x1"],
  "total": "$12.50"
}
```

### `POST /webhook/announcement`
Generates a custom voice announcement — used for kitchen-to-floor comms in Qitchen.

```json
{
  "text": "Mesa 4, tu pedido está listo.",
  "language": "es"
}
```

### `POST /webhook/crm-followup`
CRM-triggered personalized voice message — connects GoHighLevel/Salesforce events to Twilio outbound call delivery.

```json
{
  "contact_name": "Maria",
  "event_type": "appointment_reminder",
  "language": "es",
  "appointment_time": "mañana a las 3pm"
}
```

---

## Integration Stack

This repo covers the voice generation layer. Full production stack:

- **Voice AI:** ElevenLabs API (`eleven_multilingual_v2`)
- **Telephony:** Twilio Voice / SMS  
- **Orchestration:** n8n (workflow automation)
- **CRM:** GoHighLevel / Salesforce Health Cloud
- **Infrastructure:** AWS Lambda + API Gateway (production webhook hosting)
- **Storage:** S3 (audio file delivery)

---

## Production Patterns Demonstrated

1. **Bilingual voice routing** — single codebase, language-aware voice selection
2. **Webhook signature verification** — HMAC-SHA256 for secure production deployments
3. **Streaming vs. blocking** — `stream_speech()` for low-latency real-time use cases
4. **CRM-to-voice pipeline** — event-driven architecture from CRM trigger to audio delivery
5. **Reusable templates** — parameterized message templates across event types
6. **Async concurrency** — batch processing for high-throughput scenarios
7. **Resilient error handling** — retry + fallback for production reliability

---

## Author

**Bryan Petty** — AI Solutions Engineer, Dreemzy AI LLC  
[linkedin.com/in/bryanvpetty](https://linkedin.com/in/bryanvpetty) · [dreemzy.com](https://dreemzy.com)
