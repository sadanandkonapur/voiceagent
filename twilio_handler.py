"""Twilio Phone Call Handler."""
import os

from twilio.rest import Client

from config import (
    NGROK_URL,
    PUBLIC_URL,
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN,
    TWILIO_PHONE_NUMBER,
    YOUR_PHONE_NUMBER,
)


def _normalize_url(url: str) -> str:
    value = (url or "").strip()
    if not value:
        return ""
    if not value.startswith(("http://", "https://")):
        value = f"https://{value.lstrip('/')}"
    return value.rstrip("/")


def _is_local_url(url: str) -> bool:
    return "localhost" in url or "127.0.0.1" in url


def get_public_base_url():
    """Return a public HTTPS URL Twilio can reach for webhooks."""
    for candidate in (PUBLIC_URL, os.getenv("PUBLIC_URL"), NGROK_URL, os.getenv("NGROK_URL")):
        normalized = _normalize_url(candidate)
        if normalized and not _is_local_url(normalized):
            return normalized

    for candidate in (
        os.getenv("VERCEL_PROJECT_PRODUCTION_URL"),
        os.getenv("VERCEL_URL"),
    ):
        normalized = _normalize_url(candidate)
        if normalized:
            return normalized

    try:
        from flask import has_request_context, request

        if has_request_context():
            root = request.url_root.rstrip("/")
            if root and not _is_local_url(root):
                return root
    except Exception:
        pass

    return _normalize_url(PUBLIC_URL or NGROK_URL or "http://localhost:5000")


def initialize_twilio_client():
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        raise RuntimeError("Twilio credentials are missing. Add TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN.")
    return Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


def normalize_phone_number(phone_number: str) -> str:
    """Normalize Indian mobile numbers to +91XXXXXXXXXX."""
    raw = (phone_number or "").strip()
    digits_only = "".join(char for char in raw if char.isdigit())

    if raw.startswith("+") and len(digits_only) >= 10:
        if digits_only.startswith("91") and len(digits_only) == 12:
            return f"+{digits_only}"
        if len(digits_only) == 10:
            return f"+91{digits_only}"
        return f"+{digits_only}"

    if digits_only.startswith("91") and len(digits_only) == 12:
        return f"+{digits_only}"

    if digits_only.startswith("0") and len(digits_only) == 11:
        digits_only = digits_only[1:]

    if len(digits_only) != 10:
        raise ValueError("Enter a valid 10-digit Indian mobile number.")

    return f"+91{digits_only}"


def make_phone_call():
    """Call YOUR_PHONE_NUMBER using the interactive webhook flow."""
    if not YOUR_PHONE_NUMBER:
        raise RuntimeError("YOUR_PHONE_NUMBER is missing.")
    return make_phone_call_to_customer(YOUR_PHONE_NUMBER, allow_international=True)


def make_phone_call_to_customer(customer_number: str, allow_international: bool = False):
    """Place an outbound call from the Twilio number to the customer."""
    if not TWILIO_PHONE_NUMBER:
        raise RuntimeError("TWILIO_PHONE_NUMBER is missing.")

    client = initialize_twilio_client()
    if allow_international and str(customer_number).startswith("+"):
        normalized_customer = normalize_phone_number(customer_number)
    else:
        normalized_customer = normalize_phone_number(customer_number)

    public_url = get_public_base_url()
    callback_url = f"{public_url}/handle-call"

    create_kwargs = {
        "to": normalized_customer,
        "from_": TWILIO_PHONE_NUMBER,
        "url": callback_url,
        "method": "POST",
        "timeout": 60,
    }
    if not _is_local_url(public_url):
        create_kwargs["status_callback"] = f"{public_url}/call-status-webhook"
        create_kwargs["status_callback_event"] = ["initiated", "ringing", "answered", "completed"]
        create_kwargs["status_callback_method"] = "POST"

    call = client.calls.create(**create_kwargs)
    print(f"Call initiated FROM {TWILIO_PHONE_NUMBER} TO {normalized_customer}. SID: {call.sid}")
    return call.sid, normalized_customer


def end_phone_call(call_sid: str):
    try:
        client = initialize_twilio_client()
        client.calls(call_sid).update(status="completed")
        print(f"Call ended: {call_sid}")
        return True
    except Exception as exc:
        print(f"Error hanging up: {exc}")
        return False


def hangup_call(call_sid: str):
    return end_phone_call(call_sid)
