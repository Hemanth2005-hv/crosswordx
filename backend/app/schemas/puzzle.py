from typing import List, Optional
from pydantic import BaseModel


class SavePuzzleIn(BaseModel):
    title: str
    difficulty: str = "medium"
    grid: List[List[str]]
    words: List[dict]


class PuzzleOut(BaseModel):
    id: int
    title: str
    difficulty: str
    grid: List[List[str]]
    grid_rows: int
    grid_columns: int
    words: List[dict]
    created_at: str

    class Config:
        from_attributes = True


class SubmitIn(BaseModel):
    user_grid: List[List[str]]
    time_seconds: float = 0.0


class HintReq(BaseModel):
    hint_type: str = "letter"
    word_index: Optional[int] = None
    user_grid: Optional[List[List[str]]] = None
    number: Optional[int] = None