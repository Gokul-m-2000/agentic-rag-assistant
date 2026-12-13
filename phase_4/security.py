import secrets
import hashlib

def generate_api_key() ->str:
    """Generate a secure API key."""
    return secrets.token_urlsafe(32)


def hash_api_key(api_key: str) -> str:
    """Hash the API key using SHA-256."""
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


def verify_api_key(api_key: str, hashed_api_key: str) -> bool:
    """Verify the API key against the hashed version."""
    incoming_hash = hash_api_key(api_key)
    return secrets.compare_digest(incoming_hash, hashed_api_key)
