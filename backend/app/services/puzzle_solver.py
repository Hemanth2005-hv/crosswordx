from typing import List, Dict


def _cell(grid, r, c):
    if r < 0 or c < 0:
        return None
    if r >= len(grid) or c >= len(grid[r]):
        return None
    return grid[r][c]


def validate_solution(grid, words, user_grid):
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    total = 0
    correct = 0
    details = []
    for w in words:
        ans = w.answer if hasattr(w, "answer") else w["answer"]
        direction = w.direction if hasattr(w, "direction") else w["direction"]
        sr = w.start_row if hasattr(w, "start_row") else w["start_row"]
        sc = w.start_col if hasattr(w, "start_col") else w["start_col"]
        ok = True
        for i, ch in enumerate(ans):
            if direction == "across":
                r, c = sr, sc + i
            else:
                r, c = sr + i, sc
            total += 1
            ug = _cell(user_grid, r, c)
            if ug is None or ug == "" or ug == "#":
                ok = False
                continue
            if str(ug).upper() == ch:
                correct += 1
            else:
                ok = False
        details.append({"number": getattr(w, "number", w.get("number") if isinstance(w, dict) else 0), "correct": ok})
    # also check full grid match for white cells
    grid_ok = True
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "#":
                ug = _cell(user_grid, r, c)
                if ug is None or str(ug).upper() != grid[r][c]:
                    grid_ok = False
    return {
        "total_letters": total,
        "correct_letters": correct,
        "all_correct": grid_ok and correct == total and total > 0,
        "words": details,
    }


def reveal_letter(grid, words, user_grid, number=None, index=0):
    # reveal one letter of a word (first incorrect or first empty)
    target = None
    for w in words:
        n = w.number if hasattr(w, "number") else w["number"]
        if number is not None and n != number:
            continue
        target = w
        break
    if target is None and words:
        target = words[0]
    ans = target.answer if hasattr(target, "answer") else target["answer"]
    direction = target.direction if hasattr(target, "direction") else target["direction"]
    sr = target.start_row if hasattr(target, "start_row") else target["start_row"]
    sc = target.start_col if hasattr(target, "start_col") else target["start_col"]
    for i, ch in enumerate(ans):
        if direction == "across":
            r, c = sr, sc + i
        else:
            r, c = sr + i, sc
        ug = _cell(user_grid, r, c)
        if ug is None or str(ug).upper() != ch:
            # reveal this
            if isinstance(user_grid, list):
                user_grid[r][c] = ch
            return {"row": r, "col": c, "letter": ch}
    return None


def reveal_word(grid, words, user_grid, number):
    for w in words:
        n = w.number if hasattr(w, "number") else w["number"]
        if n != number:
            continue
        ans = w.answer if hasattr(w, "answer") else w["answer"]
        direction = w.direction if hasattr(w, "direction") else w["direction"]
        sr = w.start_row if hasattr(w, "start_row") else w["start_row"]
        sc = w.start_col if hasattr(w, "start_col") else w["start_col"]
        for i, ch in enumerate(ans):
            if direction == "across":
                r, c = sr, sc + i
            else:
                r, c = sr + i, sc
            user_grid[r][c] = ch
        return {"number": number, "answer": ans}
    return None