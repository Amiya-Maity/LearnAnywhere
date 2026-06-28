import uuid
from typing import Optional

import jwt
from jwt import PyJWKClient
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.db.models import User


bearer_scheme = HTTPBearer()

# PyJWKClient fetches & caches Supabase's public keys automatically
_jwks_client = PyJWKClient(settings.SUPABASE_JWKS_URL)


def decode_supabase_jwt(token: str) -> dict:
    """Verify & decode a Supabase ES256 JWT using their public keys (JWKS)."""
    try:
        # Get the right public key based on the token's "kid"
        signing_key = _jwks_client.get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256"],
            audience="authenticated",
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired.",
        )
    except jwt.PyJWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
        )


def get_or_create_user(db: Session, supabase_user_id: uuid.UUID, email: Optional[str]) -> User:
    """Find our User row by supabase_user_id, or create it if first time."""
    user = db.query(User).filter(User.supabase_user_id == supabase_user_id).first()
    if user is None:
        user = User(supabase_user_id=supabase_user_id, email=email)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """FastAPI dependency: verifies JWT, returns our User object."""
    token = credentials.credentials
    payload = decode_supabase_jwt(token)

    supabase_user_id = payload.get("sub")
    email = payload.get("email")

    if supabase_user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing user id (sub).",
        )

    user = get_or_create_user(db, uuid.UUID(supabase_user_id), email)
    return user