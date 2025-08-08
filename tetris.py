# tetris_tk.py
import tkinter as tk
import random
import time

# ---------------- Config ----------------
CELL = 26
COLS = 10
ROWS = 20
SIDE_WIDTH = 6 * CELL
INITIAL_SPEED_MS = 700
SPEED_STEP_MS = 60
LINES_PER_LEVEL = 10
PREVIEW_CELL = 4  # preview grid size

# Colors for pieces
COLORS = {
    'I': '#00FFFF', 'O': '#FFD700', 'T': '#A020F0',
    'S': '#00FF00', 'Z': '#FF3333', 'J': '#3333FF', 'L': '#FFAA00',
    None: '#101010'
}

# Base (minimal) matrices for tetrominoes
BASE = {
    'I': [[0,0,0,0],
          [1,1,1,1],
          [0,0,0,0],
          [0,0,0,0]],
    'O': [[1,1],
          [1,1]],
    'T': [[0,1,0],
          [1,1,1],
          [0,0,0]],
    'S': [[0,1,1],
          [1,1,0],
          [0,0,0]],
    'Z': [[1,1,0],
          [0,1,1],
          [0,0,0]],
    'J': [[1,0,0],
          [1,1,1],
          [0,0,0]],
    'L': [[0,0,1],
          [1,1,1],
          [0,0,0]],
}

# rotate a matrix clockwise
def rotate_cw(mat):
    return [list(row) for row in zip(*mat[::-1])]

# generate rotation variants (unique) for each piece
ROTATIONS = {}
for k, m in BASE.items():
    rots = [m]
    for _ in range(3):
        m = rotate_cw(m)
        if m not in rots:
            rots.append(m)
    ROTATIONS[k] = rots

# ---------- Piece & Game classes ----------
class Piece:
    def __init__(self, kind):
        self.kind = kind
        self.rotations = ROTATIONS[kind]
        self.rot = 0
        self.shape = self.rotations[self.rot]
        # spawn row slightly above visible field depending on height
        self.row = - (len(self.shape) - 1)
        self.col = (COLS - len(self.shape[0])) // 2

    def rotate(self, idx):
        self.rot = idx % len(self.rotations)
        self.shape = self.rotations[self.rot]

    def rotate_next_index(self, clockwise=True):
        if clockwise:
            return (self.rot + 1) % len(self.rotations)
        else:
            return (self.rot - 1) % len(self.rotations)

    def width(self): return len(self.shape[0])
    def height(self): return len(self.shape)

class Tetris:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=COLS*CELL + SIDE_WIDTH, height=ROWS*CELL, bg='#0b0b0b')
        self.canvas.pack()
        self._init_state()
        self._bind_keys()
        self._draw_ui_static()
        self._tick()  # start loop

    def _init_state(self):
        self.grid = [[None]*COLS for _ in range(ROWS)]
        self.level = 0
        self.lines = 0
        self.score = 0
        self.drop_interval = INITIAL_SPEED_MS
        self.bag = []
        self._refill_bag()
        self.current = self._next_piece()
        self.hold = None
        self.can_hold = True
        self.paused = False
        self.game_over = False
        self.last_time = time.time()
        self.accumulator = 0

    def _refill_bag(self):
        pieces = list(ROTATIONS.keys())
        random.shuffle(pieces)
        self.bag += pieces

    def _next_piece(self):
        if len(self.bag) < 7:
            self._refill_bag()
        kind = self.bag.pop(0)
        return Piece(kind)

    def _bind_keys(self):
        self.root.bind("<Left>", lambda e: self.move(-1))
        self.root.bind("<Right>", lambda e: self.move(1))
        self.root.bind("<Up>", lambda e: self.rotate(True))
        self.root.bind("z", lambda e: self.rotate(False))
        self.root.bind("<space>", lambda e: self.hard_drop())
        self.root.bind("<Down>", lambda e: self.soft_drop())
        self.root.bind("c", lambda e: self.hold_swap())
        self.root.bind("p", lambda e: self.toggle_pause())
        self.root.bind("r", lambda e: self.restart())

    # ---------- Drawing ----------
    def _draw_ui_static(self):
        x0 = COLS*CELL
        self.canvas.create_rectangle(x0, 0, x0+SIDE_WIDTH, ROWS*CELL, fill='#121212', outline='#333', tags='side')
        self.score_text = self.canvas.create_text(x0+10, 24, anchor='w', fill='white', font=('Courier', 12), text=f"Score: {self.score}")
        self.lines_text = self.canvas.create_text(x0+10, 48, anchor='w', fill='white', font=('Courier', 12), text=f"Lines: {self.lines}")
        self.level_text = self.canvas.create_text(x0+10, 72, anchor='w', fill='white', font=('Courier', 12), text=f"Level: {self.level}")
        self.canvas.create_text(x0 + SIDE_WIDTH//2, 110, text="Next", fill='white', font=('Courier', 12))
        self.canvas.create_text(x0 + SIDE_WIDTH//2, 230, text="Hold", fill='white', font=('Courier', 12))
        controls = ["← → : Move", "↑ or z : Rotate", "Space : Hard Drop", "Down : Soft Drop", "c : Hold", "p : Pause", "r : Restart"]
        for i, line in enumerate(controls):
            self.canvas.create_text(x0+10, 300 + i*18, anchor='w', fill='white', font=('Courier', 9), text=line)
        # initial draw
        self.draw()

    def draw(self):
        self.canvas.delete('play')
        # draw grid cells
        for r in range(ROWS):
            for c in range(COLS):
                x1 = c*CELL; y1 = r*CELL; x2 = x1+CELL; y2 = y1+CELL
                val = self.grid[r][c]
                if val is None:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill='#0f0f0f', outline='#222', tags='play')
                else:
                    self._draw_block(x1, y1, val, tag='play')

        # draw current piece
        if self.current and not self.game_over:
            for i, row in enumerate(self.current.shape):
                for j, cell in enumerate(row):
                    if cell:
                        r = self.current.row + i
                        c = self.current.col + j
                        if 0 <= r < ROWS and 0 <= c < COLS:
                            x1 = c*CELL; y1 = r*CELL
                            self._draw_block(x1, y1, self.current.kind, tag='play')

        # draw next preview
        self.canvas.delete('next')
        nx = COLS*CELL + 10; ny = 130
        next_kind = self.bag[0] if self.bag else random.choice(list(ROTATIONS.keys()))
        mat = ROTATIONS[next_kind][0]
        for i, row in enumerate(mat):
            for j, cell in enumerate(row):
                if cell:
                    x1 = nx + j*CELL; y1 = ny + i*CELL
                    self._draw_block(x1, y1, next_kind, tag='next')

        # draw hold preview
        self.canvas.delete('hold')
        hx = COLS*CELL + 10; hy = 250
        if self.hold:
            mat = ROTATIONS[self.hold.kind][0]
            for i, row in enumerate(mat):
                for j, cell in enumerate(row):
                    if cell:
                        x1 = hx + j*CELL; y1 = hy + i*CELL
                        self._draw_block(x1, y1, self.hold.kind, tag='hold')

        # update texts
        self.canvas.itemconfigure(self.score_text, text=f"Score: {self.score}")
        self.canvas.itemconfigure(self.lines_text, text=f"Lines: {self.lines}")
        self.canvas.itemconfigure(self.level_text, text=f"Level: {self.level}")

        # overlay pause/game over
        self.canvas.delete('overlay')
        if self.paused:
            self.canvas.create_text(COLS*CELL//2, ROWS*CELL//2, text="PAUSED", fill='white', font=('Courier', 28), tags='overlay')
        if self.game_over:
            self.canvas.create_text(COLS*CELL//2, ROWS*CELL//2, text="GAME\nOVER", fill='red', font=('Courier', 28), tags='overlay')

    def _draw_block(self, x1, y1, kind, tag=None):
        x2 = x1 + CELL; y2 = y1 + CELL
        color = COLORS.get(kind, '#fff')
        self.canvas.create_rectangle(x1+1, y1+1, x2-1, y2-1, fill=color, outline='#111', tags=tag)
        # small highlight
        self.canvas.create_line(x1+2, y1+2, x2-3, y1+2, fill='#ffffff', tags=tag)
        self.canvas.create_line(x1+2, y1+2, x1+2, y2-3, fill='#ffffff', tags=tag)

    # ---------- Collisions & locking ----------
    def collides(self, piece, row_off=0, col_off=0, rot_idx=None):
        mat = piece.shape if rot_idx is None else piece.rotations[rot_idx]
        for i, row in enumerate(mat):
            for j, cell in enumerate(row):
                if not cell:
                    continue
                r = piece.row + i + row_off
                c = piece.col + j + col_off
                if c < 0 or c >= COLS or r >= ROWS:
                    return True
                if r >= 0 and self.grid[r][c] is not None:
                    return True
        return False

    def lock(self):
        mat = self.current.shape
        for i, row in enumerate(mat):
            for j, cell in enumerate(row):
                if cell:
                    r = self.current.row + i
                    c = self.current.col + j
                    if 0 <= r < ROWS and 0 <= c < COLS:
                        self.grid[r][c] = self.current.kind
                    else:
                        # locked outside -> game over
                        self.game_over = True
        self._clear_lines()
        self.current = self._next_piece()
        self.can_hold = True
        if self.collides(self.current):
            self.game_over = True

    def _clear_lines(self):
        new_grid = []
        cleared = 0
        for r in range(ROWS):
            if all(self.grid[r][c] is not None for c in range(COLS)):
                cleared += 1
            else:
                new_grid.append(self.grid[r])
        for _ in range(cleared):
            new_grid.insert(0, [None]*COLS)
        self.grid = new_grid
        if cleared:
            # classic scoring: 1->40,2->100,3->300,4->1200 times (level+1)
            pts = {1:40,2:100,3:300,4:1200}.get(cleared, 0)
            self.score += pts * (self.level + 1)
            self.lines += cleared
            new_level = self.lines // LINES_PER_LEVEL
            if new_level > self.level:
                self.level = new_level
                self.drop_interval = max(100, INITIAL_SPEED_MS - self.level * SPEED_STEP_MS)

    # ---------- Player actions ----------
    def move(self, delta):
        if self.paused or self.game_over: return
        if not self.collides(self.current, col_off=delta):
            self.current.col += delta
            self.draw()

    def rotate(self, clockwise=True):
        if self.paused or self.game_over: return
        new_idx = self.current.rotate_next_index(clockwise)
        # try wall kicks: no kick, left, right, up
        kicks = [(0,0),(0,-1),(0,1),(-1,0),(1,0),(0,-2),(0,2)]
        for dy, dx in kicks:
            if not self.collides(self.current, row_off=dy, col_off=dx, rot_idx=new_idx):
                self.current.rotate(new_idx)
                self.current.row += dy
                self.current.col += dx
                self.draw()
                return

    def soft_drop(self):
        if self.paused or self.game_over: return
        if not self.collides(self.current, row_off=1):
            self.current.row += 1
            self.score += 1
        else:
            self.lock()
        self.draw()

    def hard_drop(self):
        if self.paused or self.game_over: return
        dist = 0
        while not self.collides(self.current, row_off=dist+1):
            dist += 1
        self.current.row += dist
        self.score += 2*dist
        self.lock()
        self.draw()

    def hold_swap(self):
        if self.paused or self.game_over or not self.can_hold: return
        if self.hold is None:
            self.hold = Piece(self.current.kind)
            self.current = self._next_piece()
        else:
            # swap kinds (preserve spawn offsets for new piece)
            temp = Piece(self.hold.kind)
            self.hold = Piece(self.current.kind)
            self.current = temp
            self.current.row = - (self.current.height() - 1)
            self.current.col = (COLS - self.current.width()) // 2
        self.can_hold = False
        self.draw()

    def toggle_pause(self):
        if self.game_over: return
        self.paused = not self.paused
        if not self.paused:
            self.last_time = time.time()
            self.accumulator = 0
        self.draw()

    def restart(self):
        self._init_state()
        self.draw()

    # ---------- Game loop ----------
    def _tick(self):
        now = time.time()
        dt = (now - self.last_time) * 1000  # ms
        self.last_time = now
        if not self.paused and not self.game_over:
            self.accumulator += dt
            if self.accumulator >= self.drop_interval:
                self.accumulator = 0
                if not self.collides(self.current, row_off=1):
                    self.current.row += 1
                else:
                    self.lock()
                self.draw()
        # redraw periodically for UI updates
        self.root.after(30, self._tick)

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Tetris (Tkinter)")
    game = Tetris(root)
    root.mainloop()
