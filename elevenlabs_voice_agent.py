"""
ElevenLabs Voice AI Integration
================================
Production-ready voice generation and streaming with the ElevenLabs API.
Demonstrates: text-to-speech, voice listing, streaming audio, and
webhook-triggered voice generation — patterns used in the Qitchen
bilingual restaurant voice AI system.

Author: Bryan Petty (Dreemzy AI LLC)
"""

import os
import json
import requests
from pathlib import Path
from typing import Optional

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY", "")
BASE_URL = "https://api.elevenlabs.io/v1"

HEADERS = {
    "xi-api-key": ELEVENLABS_API_KEY,
    "Content-Type": "application/json",
}

# Voice IDs for bilingual deployments (swap for your cloned/selected voices)
VOICE_CONFIG = {
    "en": "21m00Tcm4TlvDq8ikWAM",   # Rachel — English default
    "es": "AZnzlk1XvdvUeBnXmlld",   # Domi  — Spanish default
}


# ---------------------------------------------------------------------------
# 1. List available voices
# ---------------------------------------------------------------------------

def list_voices() -> list[dict]:
    """Fetch all voices available on the account."""
    response = requests.get(f"{BASE_URL}/voices", headers=HEADERS)
    response.raise_for_status()
    voices = response.json().get("voices", [])
    for v in voices:
        print(f"  {v['voice_id']}  {v['name']}  ({v.get('labels', {})})")
    return voices


# ---------------------------------------------------------------------------
# 2. Generate speech — save to file
# ---------------------------------------------------------------------------

def generate_speech(
    text: str,
    language: str = "en",
    output_path: str = "output.mp3",
    model_id: str = "eleven_multilingual_v2",
    stability: float = 0.5,
    similarity_boost: float = 0.75,
) -> str:
    """
    Convert text to speech using ElevenLabs API.

    Args:
        text:             The text to synthesize.
        language:         'en' or 'es' — selects voice from VOICE_CONFIG.
        output_path:      Where to save the MP3.
        model_id:         ElevenLabs model. eleven_multilingual_v2 handles EN+ES.
        stability:        Voice stability (0.0–1.0). Higher = more consistent.
        similarity_boost: Voice clarity (0.0–1.0). Higher = closer to original.

    Returns:
        Path to saved audio file.
    """
    voice_id = VOICE_CONFIG.get(language, VOICE_CONFIG["en"])
    url = f"{BASE_URL}/text-to-speech/{voice_id}"

    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": stability,
            "similarity_boost": similarity_boost,
        },
    }

    response = requests.post(url, headers={**HEADERS, "Accept": "audio/mpeg"}, json=payload)
    response.raise_for_status()

    Path(output_path).write_bytes(response.content)
    print(f"[generate_speech] Saved {len(response.content):,} bytes → {output_path}")
    return output_path


# ---------------------------------------------------------------------------
# 3. Streaming speech — for low-latency real-time use cases
# ---------------------------------------------------------------------------

def stream_speech(
    text: str,
    language: str = "en",
    output_path: str = "stream_output.mp3",
    model_id: str = "eleven_multilingual_v2",
) -> str:
    """
    Stream speech from ElevenLabs for lower time-to-first-byte.
    Writes chunks to disk as they arrive — suitable for real-time pipelines.
    """
    voice_id = VOICE_CONFIG.get(language, VOICE_CONFIG["en"])
    url = f"{BASE_URL}/text-to-speech/{voice_id}/stream"

    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
    }

    with requests.post(
        url,
        headers={**HEADERS, "Accept": "audio/mpeg"},
        json=payload,
        stream=True,
    ) as response:
        response.raise_for_status()
        total = 0
        with open(output_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=4096):
                if chunk:
                    f.write(chunk)
                    total += len(chunk)

    print(f"[stream_speech] Streamed {total:,} bytes → {output_path}")
    return output_path


# ---------------------------------------------------------------------------
# 4. Bilingual helper — used in Qitchen restaurant voice system
# ---------------------------------------------------------------------------

def speak(text: str, language: str = "en", output_path: Optional[str] = None) -> str:
    """
    High-level bilingual TTS helper.
    Detects language parameter and routes to correct voice automatically.

    Used in Qitchen for front-of-house order confirmations:
        speak("Your order is confirmed!", language="en")
        speak("Tu pedido ha sido confirmado.", language="es")
    """
    if output_path is None:
        output_path = f"speech_{language}.mp3"
    return generate_speech(text, language=language, output_path=output_path)


# ---------------------------------------------------------------------------
# 5. Order confirmation — Qitchen-style restaurant use case
# ---------------------------------------------------------------------------

def confirm_order(order: dict, language: str = "en") -> str:
    """
    Generate an order confirmation voice message from a structured order dict.

    Args:
        order:    e.g. {"items": ["Tacos al Pastor x2", "Agua de Jamaica x1"], "total": "$12.50"}
        language: 'en' or 'es'

    Returns:
        Path to generated audio file.
    """
    items_str = ", ".join(order.get("items", []))
    total = order.get("total", "")

    templates = {
        "en": f"Order confirmed! You've ordered {items_str}. Your total is {total}. "
               f"Your food will be ready shortly.",
        "es": f"¡Pedido confirmado! Has ordenado {items_str}. Tu total es {total}. "
               f"Tu comida estará lista en unos momentos.",
    }

    text = templates.get(language, templates["en"])
    print(f"[confirm_order] Generating: {text[:60]}...")
    return speak(text, language=language, output_path=f"order_confirmation_{language}.mp3")


# ---------------------------------------------------------------------------
# CLI demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    if not ELEVENLABS_API_KEY:
        print("Set ELEVENLABS_API_KEY environment variable to run this demo.")
        exit(1)

    print("\n=== ElevenLabs Voice AI Integration Demo ===\n")

    # Demo 1: List voices
    print("--- Available Voices ---")
    list_voices()

    # Demo 2: English order confirmation
    print("\n--- English Order Confirmation ---")
    order = {"items": ["Tacos al Pastor x2", "Agua de Jamaica x1"], "total": "$12.50"}
    confirm_order(order, language="en")

    # Demo 3: Spanish order confirmation
    print("\n--- Spanish Order Confirmation ---")
    confirm_order(order, language="es")

    # Demo 4: Streaming
    print("\n--- Streaming Demo ---")
    stream_speech(
        "Welcome to Qitchen. What would you like to order today?",
        language="en",
        output_path="streaming_demo.mp3",
    )

    print("\nAll demos complete. Check the generated .mp3 files.")
