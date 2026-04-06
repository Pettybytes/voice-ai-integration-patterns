"""
Webhook Handler — Voice AI Pipeline
=====================================
Receives inbound webhook events (from n8n, Twilio, GoHighLevel, or any
external system) and triggers ElevenLabs voice generation.

This pattern is used in production Dreemzy AI deployments to connect
CRM events → voice agent responses → Twilio delivery.

Run locally:
    pip install flask python-dotenv
    python webhook_handler.py

Author: Bryan Petty (Dreemzy AI LLC)
"""

import os
import json
import hashlib
import hmac
from datetime import datetime
from flask import Flask, request, jsonify, abort
from elevenlabs_voice_agent import confirm_order, speak, generate_speech

app = Flask(__name__)

# Optional: webhook secret for signature verification
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")


# ---------------------------------------------------------------------------
# Signature verification (production pattern)
# ---------------------------------------------------------------------------

def verify_signature(payload: bytes, signature: str) -> bool:
    """
    Verify HMAC-SHA256 webhook signature.
    Prevents unauthorized webhook calls in production.
    """
    if not WEBHOOK_SECRET:
        return True  # Skip verification if no secret configured
    expected = hmac.new(
        WEBHOOK_SECRET.encode(), payload, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()})


@app.route("/webhook/order", methods=["POST"])
def handle_order_webhook():
    """
    Receives order events and generates voice confirmation.

    Expected payload:
    {
        "order_id": "ORD-001",
        "language": "en",
        "items": ["Tacos al Pastor x2", "Agua de Jamaica x1"],
        "total": "$12.50",
        "customer_phone": "+15551234567"
    }

    Returns:
        JSON with audio file path (in production: Twilio delivery URL)
    """
    # Signature check
    sig = request.headers.get("X-Webhook-Signature", "")
    if not verify_signature(request.data, sig):
        abort(401, "Invalid webhook signature")

    data = request.get_json(force=True)
    if not data:
        abort(400, "Missing JSON payload")

    order_id = data.get("order_id", "unknown")
    language = data.get("language", "en")
    items = data.get("items", [])
    total = data.get("total", "")

    print(f"[webhook/order] Received order {order_id} | lang={language} | items={items}")

    try:
        order = {"items": items, "total": total}
        audio_path = confirm_order(order, language=language)

        # In production: upload audio_path to S3 / Twilio media URL, then
        # trigger Twilio call to customer_phone with the audio URL.
        return jsonify({
            "status": "success",
            "order_id": order_id,
            "audio_file": audio_path,
            "language": language,
            "message": f"Voice confirmation generated for order {order_id}",
        })

    except Exception as e:
        print(f"[webhook/order] Error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/webhook/announcement", methods=["POST"])
def handle_announcement_webhook():
    """
    Generates a custom voice announcement from any text payload.
    Used for kitchen-to-floor announcements in Qitchen.

    Expected payload:
    {
        "text": "Table 4, your order is ready.",
        "language": "en",
        "output_filename": "announcement_table4.mp3"
    }
    """
    data = request.get_json(force=True)
    if not data or "text" not in data:
        abort(400, "Missing 'text' in payload")

    text = data["text"]
    language = data.get("language", "en")
    output_path = data.get("output_filename", "announcement.mp3")

    print(f"[webhook/announcement] Generating: '{text[:50]}...' | lang={language}")

    try:
        audio_path = generate_speech(text, language=language, output_path=output_path)
        return jsonify({
            "status": "success",
            "audio_file": audio_path,
            "text_preview": text[:80],
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/webhook/crm-followup", methods=["POST"])
def handle_crm_followup():
    """
    CRM-triggered voice follow-up.
    Pattern: GoHighLevel / Salesforce sends a contact event →
    this handler generates a personalized voice message →
    Twilio delivers it as an outbound call or voicemail drop.

    Expected payload:
    {
        "contact_name": "Maria",
        "event_type": "appointment_reminder",
        "language": "es",
        "appointment_time": "mañana a las 3pm"
    }
    """
    data = request.get_json(force=True)
    if not data:
        abort(400, "Missing payload")

    name = data.get("contact_name", "")
    event = data.get("event_type", "")
    language = data.get("language", "en")

    templates = {
        "appointment_reminder": {
            "en": f"Hi {name}, this is a reminder about your upcoming appointment. We look forward to seeing you.",
            "es": f"Hola {name}, este es un recordatorio de tu próxima cita. Te esperamos.",
        },
        "follow_up": {
            "en": f"Hi {name}, we're following up on your recent inquiry. Please call us back at your convenience.",
            "es": f"Hola {name}, estamos haciendo seguimiento a tu consulta reciente. Por favor llámanos cuando puedas.",
        },
    }

    text = templates.get(event, {}).get(language, f"Hi {name}, we have an update for you.")
    output_path = f"crm_{event}_{language}.mp3"

    try:
        audio_path = generate_speech(text, language=language, output_path=output_path)
        return jsonify({"status": "success", "audio_file": audio_path, "script": text})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    print(f"Webhook server starting on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=False)
