import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.puzzle import Puzzle, Word, PuzzleAttempt, Hint
from app.models.user import User
from app.schemas.puzzle import SavePuzzleIn, PuzzleOut, SubmitIn, HintReq
from app.schemas.crossword import PlacementOut
from app.utils.deps import get_current_user, get_current_user_optional
from app.services.puzzle_solver import validate_solution, reveal_letter, reveal_word
from app.services.hint_engine import hint_incorrect_letter, remaining_words

router = APIRouter(prefix="/api/puzzles", tags=["puzzles"])


def _puzzle_to_out(p: Puzzle):
    grid = json.loads(p.grid_data)
    words = []
    for w in p.words:
        words.append({
            "answer": w.answer,
            "clue": w.clue,
            "direction": w.direction,
            "start_row": w.start_row,
            "start_col": w.start_column,
            "number": w.word_number,
        })
    return {
        "id": p.id,
        "title": p.title,
        "difficulty": p.difficulty,
        "grid": grid,
        "grid_rows": p.grid_rows,
        "grid_columns": p.grid_columns,
        "words": words,
        "created_at": p.created_at.isoformat() if p.created_at else "",
    }


@router.post("/save")
def save_puzzle(data: SavePuzzleIn, db: Session = Depends(get_db), current_user=Depends(get_current_user_optional)):
    import json as _j
    grid = data.grid
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    puzzle = Puzzle(
        user_id=current_user.id if current_user else None,
        title=data.title,
        difficulty=data.difficulty,
        grid_rows=rows,
        grid_columns=cols,
    )
    puzzle.set_grid(grid)
    db.add(puzzle)
    db.flush()
    for w in data.words:
        word = Word(
            puzzle_id=puzzle.id,
            answer=w["answer"],
            clue=w["clue"],
            direction=w["direction"],
            start_row=w["start_row"],
            start_column=w["start_col"],
            word_number=w["number"],
        )
        db.add(word)
    db.commit()
    db.refresh(puzzle)
    return {"id": puzzle.id, **_puzzle_to_out(puzzle)}


@router.get("")
def list_puzzles(db: Session = Depends(get_db), current_user=Depends(get_current_user_optional)):
    q = db.query(Puzzle)
    if current_user:
        q = q.filter(Puzzle.user_id == current_user.id)
    puzzles = q.order_by(Puzzle.created_at.desc()).all()
    return [_puzzle_to_out(p) for p in puzzles]


@router.get("/{puzzle_id}")
def get_puzzle(puzzle_id: int, db: Session = Depends(get_db)):
    p = db.query(Puzzle).filter(Puzzle.id == puzzle_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    return _puzzle_to_out(p)


@router.put("/{puzzle_id}")
def update_puzzle(puzzle_id: int, data: SavePuzzleIn, db: Session = Depends(get_db), current_user=Depends(get_current_user_optional)):
    p = db.query(Puzzle).filter(Puzzle.id == puzzle_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    p.title = data.title
    p.difficulty = data.difficulty
    p.set_grid(data.grid)
    p.grid_rows = len(data.grid)
    p.grid_columns = len(data.grid[0]) if data.grid else 0
    # replace words
    db.query(Word).filter(Word.puzzle_id == p.id).delete()
    for w in data.words:
        db.add(Word(
            puzzle_id=p.id,
            answer=w["answer"],
            clue=w["clue"],
            direction=w["direction"],
            start_row=w["start_row"],
            start_column=w["start_col"],
            word_number=w["number"],
        ))
    db.commit()
    db.refresh(p)
    return _puzzle_to_out(p)


@router.delete("/{puzzle_id}")
def delete_puzzle(puzzle_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user_optional)):
    p = db.query(Puzzle).filter(Puzzle.id == puzzle_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    db.delete(p)
    db.commit()
    return {"deleted": True}


@router.post("/{puzzle_id}/submit")
def submit(puzzle_id: int, data: SubmitIn, db: Session = Depends(get_db), current_user=Depends(get_current_user_optional)):
    p = db.query(Puzzle).filter(Puzzle.id == puzzle_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    grid = json.loads(p.grid_data)
    words = []
    for w in p.words:
        words.append({"answer": w.answer, "clue": w.clue, "direction": w.direction,
                      "start_row": w.start_row, "start_col": w.start_column, "number": w.word_number})
    # convert to objects with attributes
    class W:
        pass
    wobjs = []
    for w in words:
        o = W()
        for k, v in w.items():
            setattr(o, k, v)
        o.start_col = w["start_col"]
        wobjs.append(o)
    res = validate_solution(grid, wobjs, data.user_grid)
    # record attempt
    attempt = PuzzleAttempt(
        user_id=current_user.id if current_user else None,
        puzzle_id=p.id,
        completion_status="completed" if res["all_correct"] else "in_progress",
        completion_time=data.time_seconds,
        score=100.0 if res["all_correct"] else (res["correct_letters"] / max(res["total_letters"], 1) * 100),
    )
    db.add(attempt)
    db.commit()
    return res


@router.post("/{puzzle_id}/hint")
def hint(puzzle_id: int, data: HintReq, db: Session = Depends(get_db)):
    p = db.query(Puzzle).filter(Puzzle.id == puzzle_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    grid = json.loads(p.grid_data)
    words = []
    for w in p.words:
        o = type("W", (), {})()
        o.answer = w.answer; o.clue = w.clue; o.direction = w.direction
        o.start_row = w.start_row; o.start_col = w.start_column; o.number = w.word_number
        words.append(o)
    ug = data.user_grid if data.user_grid is not None else [["" for _ in range(p.grid_columns)] for _ in range(p.grid_rows)]
    if data.hint_type == "letter":
        from app.services.puzzle_solver import reveal_letter
        target_num = data.number if data.number is not None else (words[data.word_index].number if (data.word_index is not None and 0 <= data.word_index < len(words)) else words[0].number)
        r = reveal_letter(grid, words, ug, number=target_num)
        return {"type": "letter", "reveal": r}
    if data.hint_type == "word":
        from app.services.puzzle_solver import reveal_word
        target_num = data.number if data.number is not None else (words[data.word_index].number if (data.word_index is not None and 0 <= data.word_index < len(words)) else words[0].number)
        r = reveal_word(grid, words, ug, target_num)
        return {"type": "word", "reveal": r, "grid": ug}
    if data.hint_type == "incorrect":
        from app.services.hint_engine import hint_incorrect_letter
        r = hint_incorrect_letter(grid, words, ug)
        return {"type": "incorrect", "cell": r}
    if data.hint_type == "remaining":
        from app.services.hint_engine import remaining_words
        r = remaining_words(grid, words, ug)
        return {"type": "remaining", "numbers": r}
    return {"type": data.hint_type}


@router.get("/{puzzle_id}/pdf")
def export_pdf(puzzle_id: int, db: Session = Depends(get_db)):
    p = db.query(Puzzle).filter(Puzzle.id == puzzle_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    grid = json.loads(p.grid_data)
    words = []
    for w in p.words:
        words.append((w.answer, w.clue, w.direction, w.start_row, w.start_column, w.word_number))
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from io import BytesIO
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 750, p.title)
    cell = 22
    start_x, start_y = 50, 700
    rows = len(grid); cols = len(grid[0]) if rows else 0
    for r in range(rows):
        for col in range(cols):
            x = start_x + col * cell
            y = start_y - r * cell
            if grid[r][col] == "#":
                c.setFillColorRGB(0, 0, 0)
                c.rect(x, y - cell, cell, cell, fill=1)
            else:
                c.setFillColorRGB(1, 1, 1)
                c.rect(x, y - cell, cell, cell, fill=1, stroke=1)
    c.setFont("Helvetica", 10)
    y = start_y - rows * cell - 20
    c.drawString(50, y, "Across:")
    y -= 14
    for ans, clue, direction, sr, sc, num in sorted(words, key=lambda x: x[5]):
        if direction == "across":
            c.drawString(50, y, f"{num}. {clue}")
            y -= 12
    y -= 8
    c.drawString(50, y, "Down:")
    y -= 14
    for ans, clue, direction, sr, sc, num in sorted(words, key=lambda x: x[5]):
        if direction == "down":
            c.drawString(50, y, f"{num}. {clue}")
            y -= 12
    c.save()
    pdf = buf.getvalue()
    return Response(content=pdf, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=puzzle_{puzzle_id}.pdf"})


@router.get("/{puzzle_id}/solution")
def solution(puzzle_id: int, db: Session = Depends(get_db)):
    p = db.query(Puzzle).filter(Puzzle.id == puzzle_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    grid = json.loads(p.grid_data)
    words = []
    for w in p.words:
        words.append({"answer": w.answer, "clue": w.clue, "direction": w.direction,
                      "start_row": w.start_row, "start_col": w.start_column, "number": w.word_number})
    return {"grid": grid, "words": words}