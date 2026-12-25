def validate_grid(grid):
    if not grid or not isinstance(grid, list):
        return False, "Empty grid"
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    for r in grid:
        if len(r) != cols:
            return False, "Jagged grid"
        for cell in r:
            if cell not in ("#",) and not (isinstance(cell, str) and len(cell) == 1 and cell.isalpha()):
                if cell != "#":
                    return False, "Invalid cell"
    return True, "ok"