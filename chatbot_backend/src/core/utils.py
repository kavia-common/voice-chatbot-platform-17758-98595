import hashlib
import time
import uuid
from typing import Optional


# PUBLIC_INTERFACE
def now_ms() -> int:
    """Return current unix epoch time in milliseconds."""
    return int(time.time() * 1000)


# PUBLIC_INTERFACE
def new_uuid() -> str:
    """Generate a new UUIDv4 string."""
    return str(uuid.uuid4())


# PUBLIC_INTERFACE
def hash_key_material(material: str, salt: Optional[str] = None) -> str:
    """Return a SHA-256 hash hex digest with optional salt."""
    m = hashlib.sha256()
    m.update((salt or "").encode("utf-8"))
    m.update(material.encode("utf-8"))
    return m.hexdigest()
