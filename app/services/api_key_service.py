import uuid
import secrets
import hashlib
from datetime import datetime, timezone
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.db.models import ApiKey, User


KEY_PREFIX = "lt_"  # LearnTracker prefix


def _generate_raw_key() -> str:
    """Generate a secure random API key like 'lt_<43 url-safe chars>'."""
    return KEY_PREFIX + secrets.token_urlsafe(32)


def _hash_key(raw_key: str) -> str:
    """Hash a key with SHA-256 for storage/lookup."""
    return hashlib.sha256(raw_key.encode()).hexdigest()


def create_api_key(db: Session, user_id: uuid.UUID, name: str) -> Tuple[ApiKey, str]:
    """
    Create a new API key.
    Returns (ApiKey row, raw_key) — raw_key shown to user ONCE.
    """
    raw_key = _generate_raw_key()
    key_hash = _hash_key(raw_key)
    # store a short prefix for display, e.g. "lt_abc123"
    display_prefix = raw_key[:11]  # "lt_" + 8 chars

    api_key = ApiKey(
        user_id=user_id,
        name=name,
        key_hash=key_hash,
        key_prefix=display_prefix,
        is_active=True,
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    return api_key, raw_key


def list_api_keys(db: Session, user_id: uuid.UUID) -> List[ApiKey]:
    return (
        db.query(ApiKey)
        .filter(ApiKey.user_id == user_id)
        .order_by(ApiKey.created_at.desc())
        .all()
    )


def get_api_key(db: Session, user_id: uuid.UUID, key_id: uuid.UUID) -> Optional[ApiKey]:
    return (
        db.query(ApiKey)
        .filter(ApiKey.id == key_id, ApiKey.user_id == user_id)
        .first()
    )


def revoke_api_key(db: Session, api_key: ApiKey) -> None:
    """Soft-disable a key (keeps record, stops it working)."""
    api_key.is_active = False
    db.commit()


def verify_api_key(db: Session, raw_key: str) -> Optional[User]:
    """
    Used by MCP server: given a raw key, return the User if valid.
    """
    key_hash = _hash_key(raw_key)
    api_key = (
        db.query(ApiKey)
        .filter(ApiKey.key_hash == key_hash, ApiKey.is_active == True)  # noqa: E712
        .first()
    )
    if api_key is None:
        return None

    # update last_used_at
    api_key.last_used_at = datetime.now(timezone.utc)
    db.commit()

    return api_key.user