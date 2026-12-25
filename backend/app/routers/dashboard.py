from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.puzzle import Puzzle, PuzzleAttempt
from app.models.user import User
from app.utils.deps import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/statistics")
def stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    puzzles = db.query(Puzzle).filter(Puzzle.user_id == current_user.id).all()
    attempts = db.query(PuzzleAttempt).filter(PuzzleAttempt.user_id == current_user.id).all()
    solved = [a for a in attempts if a.completion_status == "completed"]
    avg_time = (sum(a.completion_time for a in solved) / len(solved)) if solved else 0.0
    success_rate = (len(solved) / len(attempts) * 100) if attempts else 0.0
    return {
        "total_puzzles_created": len(puzzles),
        "total_puzzles_solved": len(solved),
        "recent_puzzles": [{"id": p.id, "title": p.title, "created_at": p.created_at.isoformat()} for p in puzzles[:5]],
        "saved_puzzles": len(puzzles),
        "average_completion_time": round(avg_time, 2),
        "success_rate": round(success_rate, 2),
    }