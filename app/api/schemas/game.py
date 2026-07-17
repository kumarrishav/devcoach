from pydantic import BaseModel


class GameSummary(BaseModel):
    id: str
    name: str
