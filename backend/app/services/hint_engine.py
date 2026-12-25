from app.services.puzzle_solver import reveal_letter, reveal_word


def hint_incorrect_letter(grid, words, user_grid):
    for w in words:
        ans = w.answer if hasattr(w, "answer") else w["answer"]
        direction = w.direction if hasattr(w, "direction") else w["direction"]
        sr = w.start_row if hasattr(w, "start_row") else w["start_row"]
        sc = w.start_col if hasattr(w, "start_col") else w["start_col"]
        for i, ch in enumerate(ans):
            r = sr + (0 if direction == "across" else i)
            c = sc + (i if direction == "across" else 0)
            ug = user_grid[r][c] if (0 <= r < len(user_grid) and 0 <= c < len(user_grid[r])) else None
            if ug and str(ug).upper() not in ("", "#") and str(ug).upper() != ch:
                return {"row": r, "col": c, "wrong": str(ug).upper(), "correct": ch}
    return None


def remaining_words(grid, words, user_grid):
    out = []
    for w in words:
        ans = w.answer if hasattr(w, "answer") else w["answer"]
        direction = w.direction if hasattr(w, "direction") else w["direction"]
        sr = w.start_row if hasattr(w, "start_row") else w["start_row"]
        sc = w.start_col if hasattr(w, "start_col") else w["start_col"]
        done = True
        for i, ch in enumerate(ans):
            r = sr + (0 if direction == "across" else i)
            c = sc + (i if direction == "across" else 0)
            ug = user_grid[r][c] if (0 <= r < len(user_grid) and 0 <= c < len(user_grid[r])) else None
            if not ug or str(ug).upper() != ch:
                done = False
                break
        if not done:
            out.append(w.number if hasattr(w, "number") else w["number"])
    return out