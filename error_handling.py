#!/usr/bin/env python3
"""
Error Handling for Voice AI Systems
Retry logic with exponential backoff and automatic voice fallback
"""

import time
import requests
from typing import Callable, Optional


def exponential_backoff_retry(
    func: Callable,
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0
) -> any:
    """
    Retry a function with exponential backoff
    
    Args:
        func: Function to retry
        max_retries: Maximum number of retry attempts
        base_delay: Initial delay in seconds
        max_delay: Maximum delay between retries
    
    Returns:
        Result of successful function call
    
    Raises:
        Exception from final failed attempt
    """
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            
            delay = min(base_delay * (2 ** attempt), max_delay)
            print(f"Retry {attempt + 1}/{max_retries} after {delay:.1f}s: {str(e)}")
            time.sleep(delay)


def tts_with_fallback(
    text: str,
    primary_voice: str,
    fallback_voice: str,
    api_key: str,
    model_id: str = "eleven_turbo_v2"
) -> bytes:
    """
    Generate TTS with automatic fallback to secondary voice on failure
    
    Args:
        text: Text to convert to speech
        primary_voice: Primary voice ID to try first
        fallback_voice: Fallback voice ID if primary fails
        api_key: ElevenLabs API key
        model_id: Model to use
    
    Returns:
        Audio bytes
    """
    def try_primary():
        return requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{primary_voice}",
            headers={"xi-api-key": api_key},
            json={
                "text": text,
                "model_id": model_id,
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75
                }
            },
            timeout=30
        )
    
    try:
        response = exponential_backoff_retry(try_primary)
        response.raise_for_status()
        return response.content
    
    except Exception as primary_error:
        print(f"Primary voice failed: {str(primary_error)}")
        print(f"Using fallback voice: {fallback_voice}")
        
        response = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{fallback_voice}",
            headers={"xi-api-key": api_key},
            json={
                "text": text,
                "model_id": model_id
            },
            timeout=30
        )
        response.raise_for_status()
        return response.content


def robust_tts_call(
    text: str,
    voice_id: str,
    api_key: str,
    timeout: int = 30,
    fallback_voice: Optional[str] = None
) -> bytes:
    """
    Production-ready TTS call with timeout and optional fallback
    
    Args:
        text: Text to synthesize
        voice_id: Primary voice ID
        api_key: API key
        timeout: Request timeout in seconds
        fallback_voice: Optional fallback voice ID
    
    Returns:
        Audio bytes
    """
    if fallback_voice:
        return tts_with_fallback(text, voice_id, fallback_voice, api_key)
    
    def make_request():
        response = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
            headers={"xi-api-key": api_key},
            json={"text": text},
            timeout=timeout
        )
        response.raise_for_status()
        return response
    
    response = exponential_backoff_retry(make_request)
    return response.content


if __name__ == "__main__":
    import os
    
    api_key = os.getenv("ELEVENLABS_API_KEY")
    
    # Example: TTS with fallback
    audio = tts_with_fallback(
        text="Hello, this is a test",
        primary_voice="EXAVITQu4vr4xnSDxMaL",
        fallback_voice="onwK4e9ZLuTAKqWW03F9",
        api_key=api_key
    )
    
    print(f"Generated {len(audio)} bytes of audio")
