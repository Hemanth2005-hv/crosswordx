from fastapi import APIRouter, Depends
from app.schemas.crossword import GenerateIn, GenerateOut, ValidateIn
from app.services.crossword_generator import CrosswordGenerator
from app.services.puzzle_solver import validate_solution
from app.utils.deps import get_current_user_optional

router = APIRouter(prefix="/api/crossword", tags=["crossword"])


@router.post("/generate", response_model=GenerateOut)
def generate(data: GenerateIn):
    words = [(w.answer, w.clue) for w in data.words]
    gen = CrosswordGenerator(words, time_limit=8.0)
    result = gen.generate()
    return result


@router.post("/validate")
def validate(data: ValidateIn):
    return validate_solution(data.grid, data.words, data.user_grid)


@router.post("/regenerate", response_model=GenerateOut)
def regenerate(data: GenerateIn):
    words = [(w.answer, w.clue) for w in data.words]
    gen = CrosswordGenerator(words, time_limit=8.0)
    result = gen.generate()
    return result