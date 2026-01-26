from pydantic import BaseModel
from typing import Optional, Dict, Any

class JarvisAction(BaseModel):
    action: str
    target: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = {}
    confidence: float
    confirm_required: Optional[bool] = False
    say: Optional[str] = None
