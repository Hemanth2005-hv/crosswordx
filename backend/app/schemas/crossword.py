from typing import List, Optional
from pydantic import BaseModel, Field


class WordEntry(BaseModel):
    answer: str
    clue: str


class GenerateIn(BaseModel):
    title: str = "Untitled Crossword"
    words: List[WordEntry]
    difficulty: str = "medium"


class PlacementOut(BaseModel):
    answer: str
    clue: str
    direction: str
    start_row: int
    start_col: int
    number: int


class GenerateOut(BaseModel):
    success: bool
    grid: List[List[str]]
    words: List[PlacementOut]
    unplaced_words: List[str]
    statistics: dict


class ValidateIn(BaseModel):
    grid: List[List[str]]
    words: List[PlacementOut]
    user_grid: List[List[str]]


class HintIn(BaseModel):
    puzzle_id: Optional[int] = None
    grid: List[List[str]]
    words: List[PlacementOut]
    user_grid: List[List[str]]
    hint_type: str = "letter"  # letter | word | check
    index: Optional[int] = None