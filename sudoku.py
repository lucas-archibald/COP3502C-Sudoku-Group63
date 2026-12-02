class Cell:
    def __init__(self, value, row, col, screen):

        """
        Constructor for the Cell class
        """

    def set_cell_value(self, value):

	    """

	    Setter for this cell’s value

	    """

    def set_sketched_value(self, value):

	    """

	    Setter for this cell’s sketched value
	    """

    def draw(self):
	    """
	    
	    Draws this cell, along with the value inside it.
	    If this cell has a nonzero value, that value is displayed.
	    Otherwise, no value is displayed in the cell.
	    The cell is outlined red if it is currently selected.


	    """


class Board:
    """Represents an entire Sudoku board (81 Cell objects)."""

    def __init__(self, width, height, screen, difficulty):
        self.width = width
        self.height = height
        self.screen = screen
        self.difficulty = difficulty

        removed = DIFFICULTY_TO_REMOVED[difficulty]
        self.board = generate_sudoku(9, removed)  # 2D list of ints
        self.original_board = copy.deepcopy(self.board)  # for reset

        # Grid is square; leftover vertical space is for the buttons
        self.cell_size = width // 9
        self.grid_size = self.cell_size * 9

        self.cells = [
            [Cell(self.board[r][c], r, c, screen, self.cell_size) for c in range(9)]
            for r in range(9)
        ]
        self.selected_cell = None

    # ---------- drawing ----------
    def draw(self):
        # Cells (values, sketches, selection outline)
        for row in self.cells:
            for cell in row:
                cell.draw()

        # Grid lines: bold every 3rd line to outline the 3x3 boxes
        for i in range(10):
            thickness = 4 if i % 3 == 0 else 1
            pos = i * self.cell_size
            pygame.draw.line(self.screen, (0, 0, 0), (0, pos), (self.grid_size, pos), thickness)
            pygame.draw.line(self.screen, (0, 0, 0), (pos, 0), (pos, self.grid_size), thickness)

    # ---------- selection / input ----------
    def select(self, row, col):
        if self.selected_cell is not None:
            self.selected_cell.selected = False
        self.selected_cell = self.cells[row][col]
        self.selected_cell.selected = True

    def move_selection(self, d_row, d_col):
        """Helper for arrow keys. Starts at (0, 0) if nothing is selected."""
        if self.selected_cell is None:
            self.select(0, 0)
            return
        row = max(0, min(8, self.selected_cell.row + d_row))
        col = max(0, min(8, self.selected_cell.col + d_col))
        self.select(row, col)

    def click(self, x, y):
        """Return (row, col) if (x, y) is on the grid, otherwise None."""
        if 0 <= x < self.grid_size and 0 <= y < self.grid_size:
            return (y // self.cell_size, x // self.cell_size)
        return None

    def clear(self):
        """Clear value and sketch of the selected cell (user-filled cells only)."""
        cell = self.selected_cell
        if cell is not None and cell.editable:
            cell.set_cell_value(0)
            cell.set_sketched_value(0)

    def sketch(self, value):
        cell = self.selected_cell
        if cell is not None and cell.editable and cell.value == 0:
            cell.set_sketched_value(value)

    def place_number(self, value):
        cell = self.selected_cell
        if cell is not None and cell.editable:
            cell.set_cell_value(value)
            cell.set_sketched_value(0)

    # ---------- state ----------
    def reset_to_original(self):
        for r in range(9):
            for c in range(9):
                self.cells[r][c].set_cell_value(self.original_board[r][c])
                self.cells[r][c].set_sketched_value(0)
        self.update_board()

    def is_full(self):
        return all(cell.value != 0 for row in self.cells for cell in row)

    def update_board(self):
        for r in range(9):
            for c in range(9):
                self.board[r][c] = self.cells[r][c].value

    def find_empty(self):
        """Return (row, col) of the first empty cell, or None if full."""
        for r in range(9):
            for c in range(9):
                if self.cells[r][c].value == 0:
                    return (r, c)
        return None

    def check_board(self):
        """True if every row, column, and 3x3 box contains 1-9 exactly once."""
        self.update_board()
        digits = set(range(1, 10))

        for i in range(9):
            if set(self.board[i]) != digits:  # row i
                return False
            if {self.board[r][i] for r in range(9)} != digits:  # column i
                return False

        for br in range(0, 9, 3):
            for bc in range(0, 9, 3):
                box = {self.board[br + r][bc + c] for r in range(3) for c in range(3)}
                if box != digits:
                    return False
        return True