"""Interface graphique WU CHESS — tkinter, style Wu-Tang Clan doré/noir."""
import os
import tkinter as tk
from tkinter import messagebox
import chess

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')

# Pièces : vraies images PNG (set Cburnett, converti depuis SVG)
PIECE_FILES = {
    (chess.WHITE, chess.KING): 'klt45.png', (chess.WHITE, chess.QUEEN): 'qlt45.png',
    (chess.WHITE, chess.ROOK): 'rlt45.png', (chess.WHITE, chess.BISHOP): 'blt45.png',
    (chess.WHITE, chess.KNIGHT): 'nlt45.png', (chess.WHITE, chess.PAWN): 'plt45.png',
    (chess.BLACK, chess.KING): 'kdt45.png', (chess.BLACK, chess.QUEEN): 'qdt45.png',
    (chess.BLACK, chess.ROOK): 'rdt45.png', (chess.BLACK, chess.BISHOP): 'bdt45.png',
    (chess.BLACK, chess.KNIGHT): 'ndt45.png', (chess.BLACK, chess.PAWN): 'pdt45.png',
}

_piece_images = {}  # cache global tk.PhotoImage (évite le garbage collection)


def load_piece_images(cell_size: int) -> dict:
    """Charge (et redimensionne) les images de pièces pour la taille de case donnée."""
    global _piece_images
    key = cell_size
    if key in _piece_images:
        return _piece_images[key]
    from PIL import Image, ImageTk
    imgs = {}
    for k, fname in PIECE_FILES.items():
        path = os.path.join(ASSETS, 'pieces_png', fname)
        img = Image.open(path).resize((cell_size, cell_size), Image.LANCZOS)
        imgs[k] = ImageTk.PhotoImage(img)
    _piece_images[key] = imgs
    return imgs

LIGHT = '#f0d9b5'
DARK = '#b58863'
GOLD = '#d4af37'
BG = '#0d0d0d'
CELL = 64


class ChessBoard(tk.Canvas):
    """Canvas échiquier 8x8 cliquable."""

    def __init__(self, master, on_square_click=None, size=CELL):
        self.size = size
        super().__init__(master, width=8 * size, height=8 * size, highlightthickness=0, bg=BG)
        self.on_square_click = on_square_click
        self.selected = None        # chess.Square
        self.legal_targets = set()  # set de chess.Square
        self.last_move = None       # (from, to)
        self.bind('<Button-1>', self._click)
        self._items = {}

    def _click(self, event):
        f = event.x // self.size
        r = event.y // self.size
        sq = chess.square(f, 7 - r)  # r=0 en haut = rangée 8
        if self.on_square_click:
            self.on_square_click(sq)

    def set_interaction(self, selected, legal_targets, last_move):
        self.selected = selected
        self.legal_targets = legal_targets
        self.last_move = last_move
        self.draw(chess.Board())

    def draw(self, board: chess.Board):
        self.delete('all')
        for r in range(8):
            for f in range(8):
                sq = chess.square(f, 7 - r)
                color = LIGHT if (r + f) % 2 == 0 else DARK
                x0, y0 = f * self.size, r * self.size
                cell = self.create_rectangle(x0, y0, x0 + self.size, y0 + self.size, fill=color, outline='')
                if self.last_move and sq in self.last_move:
                    self.create_rectangle(x0, y0, x0 + self.size, y0 + self.size, fill='', outline=GOLD, width=4)
                if sq == self.selected:
                    self.create_rectangle(x0, y0, x0 + self.size, y0 + self.size, fill=GOLD, outline='')
                if sq in self.legal_targets:
                    cx, cy = x0 + self.size // 2, y0 + self.size // 2
                    self.create_oval(cx - 8, cy - 8, cx + 8, cy + 8, fill='#2d8a3e', outline='')
                piece = board.piece_at(sq)
                if piece:
                    imgs = load_piece_images(self.size)
                    self.create_image(x0 + self.size // 2, y0 + self.size // 2,
                                      image=imgs[(piece.color, piece.piece_type)])
        # coordonnées
        for f in range(8):
            self.create_text(f * self.size + 6, 7 * self.size + self.size - 8, text='abcdefgh'[f],
                             font=('Georgia', 9), fill='#888')
        for r in range(8):
            self.create_text(6, r * self.size + 10, text=str(8 - r), font=('Georgia', 9), fill='#888')
        # case du roi en échec
        if board.is_check():
            king_sq = board.king(board.turn)
            if king_sq is not None:
                f = chess.square_file(king_sq)
                r = 7 - chess.square_rank(king_sq)
                x0, y0 = f * self.size, r * self.size
                self.create_rectangle(x0, y0, x0 + self.size, y0 + self.size, fill='#e05555', outline='')
                piece = board.piece_at(king_sq)
                if piece:
                    imgs = load_piece_images(self.size)
                    self.create_image(x0 + self.size // 2, y0 + self.size // 2,
                                      image=imgs[(piece.color, piece.piece_type)])


class GameWindow:
    """Fenêtre de partie complète."""

    def __init__(self, root, board: chess.Board, on_move=None, status_callback=None,
                 opening_callback=None, my_color=chess.WHITE, interactive=True, on_exit=None):
        self.root = root
        self.on_exit = on_exit
        self.board = board
        self.on_move = on_move
        self.status_callback = status_callback or (lambda s: None)
        self.opening_callback = opening_callback or (lambda s: None)
        self.my_color = my_color
        self.interactive = interactive
        self.selected = None
        self.legal = set()

        root.title('WU CHESS — Da Mystery of Chessboxing')
        root.configure(bg=BG)

        # --- fond en filigrane : image Wu-Tang assombrie derrière tout ---
        bg_path = os.path.join(ASSETS, 'hero-3d.jpg')
        if not os.path.exists(bg_path):
            bg_path = os.path.join(ASSETS, 'hero-chessboard.jpeg')
        if os.path.exists(bg_path):
            try:
                from PIL import Image, ImageTk
                bg_img = Image.open(bg_path).convert('RGB')
                # assombrir fortement pour l'effet filigrane (~12% de luminosité)
                bg_img = bg_img.resize((root.winfo_screenwidth() // 2, root.winfo_screenheight() // 2))
                pixels = bg_img.load()
                for y in range(0, bg_img.height, 2):
                    for x in range(0, bg_img.width, 2):
                        r, g, b = pixels[x, y][:3]
                        pixels[x, y] = (int(r * 0.12), int(g * 0.12), int(b * 0.12))
                self._bg_photo = ImageTk.PhotoImage(bg_img)
                bg_lbl = tk.Label(root, image=self._bg_photo, bg=BG)
                bg_lbl.place(x=0, y=0, relwidth=1, relheight=1)
                bg_lbl.lower()
            except Exception:
                pass

        try:
            logo = os.path.join(ASSETS, 'logo.jpg')
            if os.path.exists(logo):
                self._logo_img = tk.PhotoImage(file=logo)
                tk.Label(root, image=self._logo_img, bg=BG).pack()
        except tk.TclError:
            pass
        tk.Label(root, text='WU CHESS', font=('Georgia', 24, 'bold'), fg=GOLD, bg=BG).pack()

        main = tk.Frame(root, bg=BG)
        main.pack(padx=10, pady=10)
        self.canvas = ChessBoard(main, on_square_click=self._on_sq, size=CELL)
        self.canvas.pack(side=tk.LEFT)
        side = tk.Frame(main, bg=BG)
        side.pack(side=tk.LEFT, padx=10)
        self.status_lbl = tk.Label(side, text='', font=('Georgia', 12), fg=GOLD, bg=BG, wraplength=240)
        self.status_lbl.pack()
        self.opening_lbl = tk.Label(side, text='', font=('Georgia', 10, 'italic'), fg='#8ab4f8', bg=BG, wraplength=240)
        self.opening_lbl.pack()
        self.eval_lbl = tk.Label(side, text='', font=('Consolas', 10), fg='#9f9', bg=BG)
        self.eval_lbl.pack()
        self.moves_txt = tk.Text(side, width=28, height=12, bg='#161616', fg='#bbb', font=('Consolas', 10))
        self.moves_txt.pack(pady=6)
        tk.Button(side, text='↺ Nouvelle partie', command=self._reset, bg='#1c1c1c', fg='#eee',
                  activebackground=GOLD, width=24).pack(pady=2)
        tk.Button(side, text='☰ Menu', command=self._exit, bg='#1c1c1c', fg='#eee',
                  activebackground=GOLD, width=24).pack(pady=2)
        self.refresh()

    def _on_sq(self, sq):
        if not self.interactive or self.board.turn != self.my_color:
            return
        if self.selected is not None:
            move = chess.Move(self.selected, sq)
            # promotion auto en dame si applicable
            if self.board.piece_at(self.selected) and self.board.piece_at(self.selected).piece_type == chess.PAWN \
               and chess.square_rank(sq) in (0, 7):
                move = chess.Move(self.selected, sq, promotion=chess.QUEEN)
            if move in self.board.legal_moves:
                self.selected = None
                self.legal = set()
                if self.on_move:
                    self.on_move(move)
                self.refresh()
                return
        piece = self.board.piece_at(sq)
        if piece and piece.color == self.board.turn:
            self.selected = sq
            self.legal = {m.to_square for m in self.board.legal_moves if m.from_square == sq}
        else:
            self.selected = None
            self.legal = set()
        self.refresh()

    def _reset(self):
        self.board.reset()
        self.selected = None
        self.legal = set()
        if self.on_move:
            self.on_move(None)  # None = reset
        self.refresh()

    def _exit(self):
        if self.on_exit:
            self.on_exit()
        else:
            self.root.destroy()

    def apply_move(self, move: chess.Move):
        self.board.push(move)
        self.selected = None
        self.legal = set()
        self.refresh()

    def refresh(self):
        last = None
        if self.board.move_stack:
            m = self.board.move_stack[-1]
            last = (m.from_square, m.to_square)
        self.canvas.selected = self.selected
        self.canvas.legal_targets = self.legal
        self.canvas.last_move = last
        self.canvas.draw(self.board)
        from game import game_status
        self.status_lbl.config(text=game_status(self.board))
        self.status_callback(game_status(self.board))
        # historique
        self.moves_txt.delete('1.0', tk.END)
        hist = self.board.move_stack
        for i, m in enumerate(hist):
            san = self.board.san(m) if False else None
        # on regénère les SAN proprement
        tmp = chess.Board()
        lines = []
        for i, m in enumerate(hist):
            san = tmp.san(m)
            tmp.push(m)
            if i % 2 == 0:
                lines.append(f'{i//2+1}. {san}')
            else:
                lines[-1] += f' {san}'
        self.moves_txt.insert('1.0', '\n'.join(lines))
        # ouverture
        tmp = chess.Board()
        sans = []
        for m in hist:
            sans.append(tmp.san(m))
            tmp.push(m)
        from openings import find_opening
        op = find_opening(sans)
        self.opening_lbl.config(text=('📖 ' + op['e'] + ' — ' + op['n']) if op else ('📖 Position libre' if sans else ''))
        self.opening_callback(self.opening_lbl.cget('text'))
