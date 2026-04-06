# Voice AI Integration Patterns
### ElevenLabs + Python + Webhook Architecture

Production integration patterns for building enterprise voice AI systems with ElevenLabs. Built and battle-tested through real client deployments — including **Qitchen**, a live bilingual English/Spanish voice AI system for a Colombian restaurant chain.

---

## What's In This Repo

| File | What it does |
|---|---|
| `elevenlabs_voice_agent.py` | Core TTS integration — voice generation, streaming, bilingual routing |
| `webhook_handler.py` | Flask webhook server — CRM events → voice generation → delivery |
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

---

## Author

**Bryan Petty** — AI Solutions Engineer, Dreemzy AI LLC  
[linkedin.com/in/bryanvpetty](https://linkedin.com/in/bryanvpetty) · [dreemzy.com](https://dreemzy.com)
