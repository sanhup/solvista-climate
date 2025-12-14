
import base64
import hashlib
import os
import secrets
from urllib.parse import urlencode
import httpx
from fastapi import HTTPException


AUTHORIZATION_ENDPOINT = os.getenv("AUTHORIZATION_ENDPOINT", "https://auth.example.com/oauth/authorize")
TOKEN_ENDPOINT = os.getenv("TOKEN_ENDPOINT", "https://auth.example.com/oauth/token")
CLIENT_ID = os.getenv("CLIENT_ID", "YOUR_CLIENT_ID")
REDIRECT_URI = os.getenv("REDIRECT_URI", "http://localhost:8000/callback")
SCOPE = os.getenv("SCOPE", "openid profile email")

def generate_code_verifier() -> str:
    verifier = base64.urlsafe_b64encode(os.urandom(32)).decode("utf-8")
    return verifier.rstrip("=")

# code challenge for PKCE
def generate_code_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("utf-8")).digest()
    challenge = base64.urlsafe_b64encode(digest).decode("utf-8")
    return challenge.rstrip("=")

def get_auth_url_with_pkce():
    verifier = generate_code_verifier()
    challenge = generate_code_challenge(verifier)
    state = secrets.token_urlsafe(32)
    pkce_store[state] = verifier

    auth_params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": SCOPE,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "state": state
    }

    return f"{AUTHORIZATION_ENDPOINT}?{urlencode(auth_params)}"


async def handle_auth_callback(code: str, state: str):
    verifier = pkce_store.pop(state, None)

    if not verifier:
        raise HTTPException(status_code=400, detail="Invalid or expired state")

    async with httpx.AsyncClient() as client:
        response = await client.post(
            TOKEN_ENDPOINT,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                "grant_type": "authorization_code",
                "client_id": CLIENT_ID,
                "code": code,
                "redirect_uri": REDIRECT_URI,
                "code_verifier": verifier,
            },
        )

    response.raise_for_status()
    return response.json()

# Demo only
pkce_store: dict[str, str] = {}