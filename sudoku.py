import copy

import pygame

from sudoku_generator import generate_sudoku


DIFFICULTY_TO_REMOVED = {"Easy": 30, "Medium": 40, "Hard": 50}

class Cell:
    def __init__(self, value, row, col, screen, *, width=None, height=None):
        self.value = value
        self.row = row
        self.col = col
        self.screen = screen
        self.sketched_value = 0
        self.selected = False
        self.is_given = value != 0
        self.width = screen.get_width() / 9 if width is None else width
        self.height = self.width if height is None else height
        self.value_font = pygame.font.Font(None, max(1, int(self.height * 0.65)))
        self.sketch_font = pygame.font.Font(None, max(1, int(self.height * 0.35)))

    def set_cell_value(self, value):
        self.value = value

    def set_sketched_value(self, value):
        self.sketched_value = value

    def draw(self):
        left = round(self.col * self.width)
        top = round(self.row * self.height)
        right = round((self.col + 1) * self.width)
        bottom = round((self.row + 1) * self.height)
        cell_rect = pygame.Rect(left, top, right - left, bottom - top)
        if self.value != 0:
            number = self.value_font.render(str(self.value), True, (0, 0, 0))
            self.screen.blit(number, number.get_rect(center=cell_rect.center))
        if self.sketched_value != 0:
            sketch = self.sketch_font.render(str(self.sketched_value), True, (75, 75, 75))
            padding = max(1, int(self.height * 0.08))
            self.screen.blit(sketch, (left + padding, top + padding))
        if self.selected:
            pygame.draw.rect(self.screen, (255, 0, 0), cell_rect, 2)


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
            [Cell(self.board[r][c], r, c, screen, width=self.cell_size) for c in range(9)]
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
        if cell is not None and not cell.is_given:
            cell.set_cell_value(0)
            cell.set_sketched_value(0)

    def sketch(self, value):
        cell = self.selected_cell
        if cell is not None and not cell.is_given and cell.value == 0:
            cell.set_sketched_value(value)

    def place_number(self, value):
        cell = self.selected_cell
        if cell is not None and not cell.is_given:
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


def draw_buttons(screen, font, buttons):
    for label, rect in buttons.items():
        pygame.draw.rect(screen, (28, 63, 98), rect, border_radius=8)
        text = font.render(label, True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=rect.center))


def main():
    pygame.init()
    try:
        run_game()
    finally:
        pygame.quit()


def run_game():
    width, height = 540, 620
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Sudoku")
    clock = pygame.time.Clock()
    heading_font = pygame.font.Font(None, 64)
    button_font = pygame.font.Font(None, 32)

    difficulty_buttons = {
        label: pygame.Rect(30 + index * 165, 300, 150, 55)
        for index, label in enumerate(DIFFICULTY_TO_REMOVED)
    }
    game_buttons = {
        label: pygame.Rect(30 + index * 165, 553, 150, 52)
        for index, label in enumerate(("Reset", "Restart", "Exit"))
    }
    loss_buttons = {"Restart": pygame.Rect(195, 300, 150, 55)}
    win_buttons = {"Exit": pygame.Rect(195, 300, 150, 55)}
    directions = {
        pygame.K_UP: (-1, 0),
        pygame.K_DOWN: (1, 0),
        pygame.K_LEFT: (0, -1),
        pygame.K_RIGHT: (0, 1),
    }
    board = None
    state = "start"

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state == "start":
                    for difficulty, rect in difficulty_buttons.items():
                        if rect.collidepoint(event.pos):
                            board = Board(width, height, screen, difficulty)
                            state = "playing"
                            break
                elif state == "playing":
                    position = board.click(*event.pos)
                    if position is not None:
                        board.select(*position)
                    elif game_buttons["Reset"].collidepoint(event.pos):
                        board.reset_to_original()
                    elif game_buttons["Restart"].collidepoint(event.pos):
                        state = "start"
                    elif game_buttons["Exit"].collidepoint(event.pos):
                        return
                elif state == "lost" and loss_buttons["Restart"].collidepoint(event.pos):
                    state = "start"
                elif state == "won" and win_buttons["Exit"].collidepoint(event.pos):
                    return

            if state == "playing" and event.type == pygame.KEYDOWN:
                if event.key in directions:
                    board.move_selection(*directions[event.key])
                elif event.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                    board.clear()
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    cell = board.selected_cell
                    if cell is not None and cell.sketched_value:
                        board.place_number(cell.sketched_value)
                        if board.is_full():
                            state = "won" if board.check_board() else "lost"
                elif event.unicode in "123456789" and len(event.unicode) == 1:
                    board.sketch(int(event.unicode))

        screen.fill((240, 246, 252))
        if state == "playing":
            board.draw()
            draw_buttons(screen, button_font, game_buttons)
        else:
            heading, buttons = {
                "start": ("Welcome to Sudoku", difficulty_buttons),
                "won": ("Game Won!", win_buttons),
                "lost": ("Game Over", loss_buttons),
            }[state]
            title = heading_font.render(heading, True, (28, 63, 98))
            screen.blit(title, title.get_rect(center=(width // 2, 210)))
            draw_buttons(screen, button_font, buttons)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
