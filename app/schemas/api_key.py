import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ---- INPUT: creating a key ----
class ApiKeyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)  # e.g. "Claude Desktop"


# ---- OUTPUT: shown in lists (NO secret) ----
class ApiKeyResponse(BaseModel):
    id: uuid.UUID
    name: str
    key_prefix: str
    is_active: bool
    created_at: datetime
    last_used_at: Optional[datetime]

    model_config = {"from_attributes": True}


# ---- OUTPUT: shown ONCE at creation (WITH full key) ----
class ApiKeyCreatedResponse(ApiKeyResponse):
    api_key: str  # the full plaintext key — only returned here, once!