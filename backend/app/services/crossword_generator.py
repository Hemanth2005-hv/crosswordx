import time
import random
from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Optional

BLOCK = "#"


def normalize_word(w: str) -> str:
    return "".join(ch for ch in (w or "").upper() if ch.isalpha())


@dataclass
class Placement:
    word: str
    clue: str
    direction: str  # "across" or "down"
    row: int
    col: int
    cells: List[Tuple[int, int]] = field(default_factory=list)

    def positions(self):
        if self.direction == "across":
            return [(self.row, self.col + i) for i in range(len(self.word))]
        return [(self.row + i, self.col) for i in range(len(self.word))]


class CrosswordGenerator:
    def __init__(self, words: List[Tuple[str, str]], time_limit: float = 10.0, max_attempts: int = 200):
        # words: list of (answer, clue)
        seen = set()
        cleaned = []
        for ans, clue in words:
            w = normalize_word(ans)
            if len(w) < 2:
                continue
            if w in seen:
                continue
            seen.add(w)
            cleaned.append((w, clue or ""))
        # sort by length desc for better intersections
        cleaned.sort(key=lambda x: -len(x[0]))
        self.words = cleaned
        self.time_limit = time_limit
        self.max_attempts = max_attempts
        self.start_time = 0.0
        self.attempts = 0
        self.best_placed: List[Placement] = []
        self.best_grid: Dict[Tuple[int, int], str] = {}

    def generate(self) -> dict:
        self.start_time = time.time()
        self.attempts = 0
        self.best_placed = []
        self.best_grid = {}

        if not self.words:
            return self._result([], {})

        # First word placed horizontally at origin
        first = self.words[0]
        first_placement = Placement(first[0], first[1], "across", 0, 0)
        first_placement.cells = first_placement.positions()

        remaining = self.words[1:]
        grid = {}
        for (r, c) in first_placement.positions():
            grid[(r, c)] = first_placement.word[(c - first_placement.col)]
        # Actually fill letters
        for i, ch in enumerate(first_placement.word):
            grid[(first_placement.row, first_placement.col + i)] = ch

        self._backtrack(grid, [first_placement], remaining)

        placed = self.best_placed if self.best_placed else [first_placement]
        grid = self.best_grid if self.best_grid else grid
        if not self.best_placed:
            # fallback: at least first
            placed = [first_placement]
            grid = {}
            for i, ch in enumerate(first_placement.word):
                grid[(0, i)] = ch

        return self._result(placed, grid)

    def _time_up(self):
        return (time.time() - self.start_time) > self.time_limit

    def _backtrack(self, grid, placed, remaining):
        if self._time_up() or self.attempts > self.max_attempts:
            return
        self.attempts += 1

        # update best
        if len(placed) > len(self.best_placed):
            self.best_placed = [p for p in placed]
            self.best_grid = dict(grid)

        if not remaining:
            # all placed
            if len(placed) > len(self.best_placed):
                self.best_placed = [p for p in placed]
                self.best_grid = dict(grid)
            return

        # choose word with fewest valid placements (MRV)
        candidates_per_word = []
        for idx, (w, clue) in enumerate(remaining):
            cands = self._valid_placements(w, clue, grid, placed)
            candidates_per_word.append((idx, w, clue, cands))

        # pick word with fewest (but >0) placements; if none have placements, try any with 0 -> fail branch
        # prefer words with fewest (but >0) placements
        best_idx = None
        fewest = None
        for idx, w, clue, cands in candidates_per_word:
            if not cands:
                continue
            if fewest is None or len(cands) < fewest:
                fewest = len(cands)
                best_idx = idx
        if best_idx is None:
            # no word can be placed now
            return

        idx, w, clue, cands = candidates_per_word[best_idx]

        # remove chosen from remaining
        new_remaining = [x for i, x in enumerate(remaining) if i != idx]

        # sort candidates by score desc
        cands_sorted = sorted(cands, key=lambda x: -x[0])
        for score, placement, new_grid in cands_sorted:
            # apply
            added_cells = []
            for pos in placement.positions():
                if pos not in grid:
                    added_cells.append(pos)
            # build new grid
            ng = dict(grid)
            for i, ch in enumerate(placement.word):
                if placement.direction == "across":
                    ng[(placement.row, placement.col + i)] = ch
                else:
                    ng[(placement.row + i, placement.col)] = ch
            np_ = placed + [placement]
            self._backtrack(ng, np_, new_remaining)
            if self._time_up():
                return
            # pruning: if even placing all remaining cannot beat best, prune
            if len(np_) + len(new_remaining) <= len(self.best_placed):
                break

    def _valid_placements(self, word, clue, grid, placed):
        results = []
        if not grid:
            # first word already placed; shouldn't happen here
            p = Placement(word, clue, "across", 0, 0)
            return [(0, p, None)]

        # try both directions
        for direction in ("across", "down"):
            # find candidate anchor positions: intersections with existing grid
            cands = self._placements_for_direction(word, clue, direction, grid)
            for (score, placement) in cands:
                # validate fully
                if self._validate_placement(placement, grid):
                    # build new grid not needed here
                    results.append((score, placement, None))
        return results

    def _placements_for_direction(self, word, clue, direction, grid):
        out = []
        # For each existing cell in grid whose letter appears in word, try placing word so that cell aligns with that letter occurrence.
        seen_positions = set()
        for (r, c), letter in grid.items():
            for i, ch in enumerate(word):
                if ch != letter:
                    continue
                # placement start such that word[i] lands on (r,c)
                if direction == "across":
                    sr, sc = r, c - i
                else:
                    sr, sc = r - i, c
                key = (direction, sr, sc)
                if key in seen_positions:
                    continue
                seen_positions.add(key)
                p = Placement(word, clue, direction, sr, sc)
                # quick boundary check
                # compute score = intersections
                score = self._intersection_count(p, grid)
                if score < 1:
                    # non-first word must intersect
                    continue
                out.append((score, p))
        # dedup by position already handled
        # score refine: prefer more intersections then fewer new cells
        refined = []
        for score, p in out:
            newcells = sum(1 for pos in p.positions() if pos not in grid)
            refined.append((score * 10 - newcells, p))
        return refined

    def _intersection_count(self, placement, grid):
        cnt = 0
        for pos in placement.positions():
            if pos in grid:
                cnt += 1
        return cnt

    def _validate_placement(self, placement, grid):
        word = placement.word
        direction = placement.direction
        positions = placement.positions()
        # boundary before/after
        if direction == "across":
            before = (placement.row, placement.col - 1)
            after = (placement.row, placement.col + len(word))
        else:
            before = (placement.row - 1, placement.col)
            after = (placement.row + len(word), placement.col)
        if before in grid:
            return False
        if after in grid:
            return False

        # check each cell
        for idx, pos in enumerate(positions):
            r, c = pos
            ch = word[idx]
            if pos in grid:
                if grid[pos] != ch:
                    return False
                # intersection: ok
            else:
                # new cell: perpendicular neighbors must be empty
                if direction == "across":
                    up = (r - 1, c)
                    down = (r + 1, c)
                else:
                    up = (r, c - 1)
                    down = (r, c + 1)
                if up in grid:
                    return False
                if down in grid:
                    return False
            # also ensure no conflicting same-line adjacency? handled by before/after
        # ensure at least one intersection (for non-empty grid)
        if grid:
            if not any(pos in grid for pos in positions):
                return False
        return True

    def _result(self, placed, grid):
        # normalize coordinates
        if grid:
            min_r = min(r for r, c in grid)
            min_c = min(c for r, c in grid)
        else:
            min_r = min_c = 0
        # shift
        shifted_grid = {}
        for (r, c), ch in grid.items():
            shifted_grid[(r - min_r, c - min_c)] = ch
        rows = (max(r for r, c in shifted_grid) + 1) if shifted_grid else 0
        cols = (max(c for r, c in shifted_grid) + 1) if shifted_grid else 0

        # build 2D
        grid2d = [["#" for _ in range(cols)] for _ in range(rows)]
        for (r, c), ch in shifted_grid.items():
            grid2d[r][c] = ch

        # shift placements
        placed_words = []
        for p in placed:
            sr = p.row - min_r
            sc = p.col - min_c
            placed_words.append({
                "answer": p.word,
                "clue": p.clue,
                "direction": "across" if p.direction == "across" else "down",
                "start_row": sr,
                "start_col": sc,
            })

        # numbering
        numbered = number_placements(placed_words, grid2d)
        # attach numbers
        for pw in placed_words:
            # find matching numbered entry
            pass
        # map number onto placed_words by matching start coords + direction
        num_map = {}
        for n in numbered:
            num_map[(n["start_row"], n["start_col"], n["direction"])] = n["number"]
        for pw in placed_words:
            pw["number"] = num_map.get((pw["start_row"], pw["start_col"], pw["direction"]), 0)

        unplaced = [w for w, c in self.words if w not in {p.word for p in placed}]

        # intersections count
        intersections = 0
        for i in range(len(placed)):
            for j in range(i + 1, len(placed)):
                a, b = placed[i], placed[j]
                if a.direction == b.direction:
                    continue
                # count shared cells
                sa = set(a.positions())
                sb = set(b.positions())
                intersections += len(sa & sb)

        return {
            "success": len(unplaced) == 0,
            "grid": grid2d,
            "words": placed_words,
            "unplaced_words": unplaced,
            "statistics": {
                "total_words": len(self.words),
                "placed_words": len(placed),
                "intersections": intersections,
                "rows": rows,
                "cols": cols,
            },
        }


def number_placements(placed_words, grid):
    # determine start cells
    # A cell is a start if it's the beginning of an across or down word.
    starts = set()
    for pw in placed_words:
        starts.add((pw["start_row"], pw["start_col"]))
    # sort starts in reading order
    sorted_starts = sorted(starts, key=lambda x: (x[0], x[1]))
    # assign numbers
    number_of = {}
    n = 1
    for (r, c) in sorted_starts:
        # is it actually a start of at least one word?
        is_start = False
        for pw in placed_words:
            if pw["start_row"] == r and pw["start_col"] == c:
                is_start = True
                break
        if is_start:
            number_of[(r, c)] = n
            n += 1
    out = []
    for pw in placed_words:
        num = number_of.get((pw["start_row"], pw["start_col"]), 0)
        out.append({
            "answer": pw["answer"],
            "clue": pw["clue"],
            "direction": pw["direction"],
            "start_row": pw["start_row"],
            "start_col": pw["start_col"],
            "number": num,
        })
    return out


# expose numbering helper at module level used by services
def number_clues(placed_words, grid):
    return number_placements(placed_words, grid)