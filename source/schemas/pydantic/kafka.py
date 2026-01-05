from typing import Optional, Any

from pydantic import BaseModel


class KafkaPayload(BaseModel):
    entry_data: Any
    correlation_id: Optional[str] = None
