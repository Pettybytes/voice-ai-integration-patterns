"""
Unit tests for voice agent functions
Run with: pytest tests/
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


def test_exponential_backoff_success():
    """Test successful retry after initial failures"""
    from error_handling import exponential_backoff_retry
    
    call_count = [0]
    
    def flaky_function():
        call_count[0] += 1
        if call_count[0] < 3:
            raise Exception("Temporary failure")
        return "Success"
    
    result = exponential_backoff_retry(flaky_function, max_retries=3)
    
    assert result == "Success"
    assert call_count[0] == 3


def test_exponential_backoff_max_retries():
    """Test that function raises after max retries"""
    from error_handling import exponential_backoff_retry
    
    def always_fails():
        raise ValueError("Persistent error")
    
    with pytest.raises(ValueError, match="Persistent error"):
        exponential_backoff_retry(always_fails, max_retries=2)


@patch('error_handling.requests.post')
def test_tts_with_fallback_success(mock_post):
    """Test TTS with successful primary voice"""
    from error_handling import tts_with_fallback
    
    mock_response = Mock()
    mock_response.content = b"audio_data"
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response
    
    result = tts_with_fallback(
        text="test",
        primary_voice="voice1",
        fallback_voice="voice2",
        api_key="test_key"
    )
    
    assert result == b"audio_data"
    assert mock_post.call_count == 1


@patch('error_handling.requests.post')
def test_tts_with_fallback_uses_fallback(mock_post):
    """Test fallback voice activation on primary failure"""
    from error_handling import tts_with_fallback
    
    # First call fails, second succeeds
    mock_response_fail = Mock()
    mock_response_fail.raise_for_status.side_effect = Exception("Primary failed")
    
    mock_response_success = Mock()
    mock_response_success.content = b"fallback_audio"
    mock_response_success.raise_for_status = Mock()
    
    mock_post.side_effect = [
        mock_response_fail,
        mock_response_fail,
        mock_response_fail,
        mock_response_success
    ]
    
    result = tts_with_fallback(
        text="test",
        primary_voice="voice1",
        fallback_voice="voice2",
        api_key="test_key"
    )
    
    assert result == b"fallback_audio"
    assert mock_post.call_count == 4  # 3 primary retries + 1 fallback


@pytest.mark.asyncio
async def test_async_streaming():
    """Test async streaming functionality"""
    from async_streaming import stream_speech_async
    
    # Mock httpx AsyncClient
    with patch('async_streaming.httpx.AsyncClient') as mock_client:
        mock_response = MagicMock()
        mock_response.__aenter__.return_value = mock_response
        mock_response.__aexit__.return_value = None
        
        async def mock_iter():
            for chunk in [b"chunk1", b"chunk2", b"chunk3"]:
                yield chunk
        
        mock_response.aiter_bytes = mock_iter
        mock_response.raise_for_status = Mock()
        
        mock_client_instance = MagicMock()
        mock_client_instance.__aenter__.return_value = mock_client_instance
        mock_client_instance.__aexit__.return_value = None
        mock_client_instance.stream.return_value = mock_response
        mock_client.return_value = mock_client_instance
        
        chunks = []
        async for chunk in stream_speech_async("test", "voice_id", "test_key"):
            chunks.append(chunk)
        
        assert len(chunks) == 3
        assert chunks[0] == b"chunk1"


@pytest.mark.asyncio
async def test_batch_tts_requests():
    """Test concurrent batch processing"""
    from async_streaming import batch_tts_requests
    
    with patch('async_streaming.stream_speech_async') as mock_stream:
        async def mock_generator(*args):
            yield b"audio_chunk"
        
        mock_stream.return_value = mock_generator()
        
        results = await batch_tts_requests(
            texts=["text1", "text2", "text3"],
            voice_id="voice_id",
            api_key="test_key"
        )
        
        assert len(results) == 3
        assert all(r == b"audio_chunk" for r in results)


def test_robust_tts_call_with_fallback():
    """Test robust TTS call delegates to tts_with_fallback"""
    from error_handling import robust_tts_call
    
    with patch('error_handling.tts_with_fallback') as mock_fallback:
        mock_fallback.return_value = b"audio"
        
        result = robust_tts_call(
            text="test",
            voice_id="voice1",
            api_key="key",
            fallback_voice="voice2"
        )
        
        assert result == b"audio"
        mock_fallback.assert_called_once()


@patch('error_handling.requests.post')
def test_robust_tts_call_without_fallback(mock_post):
    """Test robust TTS call without fallback"""
    from error_handling import robust_tts_call
    
    mock_response = Mock()
    mock_response.content = b"audio_data"
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response
    
    result = robust_tts_call(
        text="test",
        voice_id="voice1",
        api_key="key"
    )
    
    assert result == b"audio_data"
