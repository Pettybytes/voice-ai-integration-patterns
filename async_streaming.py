#!/usr/bin/env python3
"""
Async Streaming Speech - Python asyncio implementation
High-performance concurrent TTS requests for production voice AI systems
"""

import asyncio
import httpx
import os
from typing import AsyncGenerator

async def stream_speech_async(
    text: str,
    voice_id: str,
    api_key: str,
    model_id: str = "eleven_turbo_v2"
) -> AsyncGenerator[bytes, None]:
    """
    Stream TTS audio asynchronously using httpx
    
    Args:
        text: Text to convert to speech
        voice_id: ElevenLabs voice ID
        api_key: ElevenLabs API key
        model_id: Model to use (default: eleven_turbo_v2)
    
    Yields:
        Audio chunks as bytes
    """
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/stream"
    
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json"
    }
    
    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75,
            "style": 0.0,
            "use_speaker_boost": True
        }
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        async with client.stream("POST", url, headers=headers, json=payload) as response:
            response.raise_for_status()
            
            async for chunk in response.aiter_bytes(chunk_size=4096):
                if chunk:
                    yield chunk


async def batch_tts_requests(texts: list[str], voice_id: str, api_key: str) -> list[bytes]:
    """
    Process multiple TTS requests concurrently
    
    Args:
        texts: List of text strings to convert
        voice_id: ElevenLabs voice ID
        api_key: API key
    
    Returns:
        List of complete audio bytes for each text
    """
    async def collect_audio(text: str) -> bytes:
        chunks = []
        async for chunk in stream_speech_async(text, voice_id, api_key):
            chunks.append(chunk)
        return b''.join(chunks)
    
    tasks = [collect_audio(text) for text in texts]
    return await asyncio.gather(*tasks)


async def main():
    """Example usage"""
    api_key = os.getenv("ELEVENLABS_API_KEY")
    voice_id = "EXAVITQu4vr4xnSDxMaL"
    
    # Single request
    print("Streaming single request...")
    async for chunk in stream_speech_async("Hello world", voice_id, api_key):
        print(f"Received {len(chunk)} bytes")
    
    # Batch requests
    print("\nProcessing batch...")
    texts = ["First message", "Second message", "Third message"]
    results = await batch_tts_requests(texts, voice_id, api_key)
    print(f"Completed {len(results)} requests")


if __name__ == "__main__":
    asyncio.run(main())
