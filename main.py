#!/usr/bin/env python3
"""WU CHESS — Da Mystery of Chessboxing (version Python).

Lancer :  ./venv/bin/python main.py
Menu : 2 joueurs local · Contre l'IA (4 niveaux) · Héberger/Rejoindre en ligne
"""
import os
import sys
import threading
import tkinter as tk
from tkinter import simpledialog, messagebox

import chess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game import best_move, game_status
from ui import GameWindow, GOLD, BG
from network import GameServer, GameClient

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title('WU CHESS')
        self.root.configure(bg=BG)
        self.ia_level = 2
        self.server = None
        self.client = None
        self.game_win = None
        self.my_color = chess.WHITE
        self._net_handler = None
        self._send_fn = None
        self._build_menu()

    def _build_menu(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.root.title('WU CHESS — menu')
        self.root.configure(bg=BG)

        # --- image hero (nouvelle photo 3D si présente, sinon l'ancienne) ---
        hero = os.path.join(ASSETS, 'hero-3d.jpg')
        if not os.path.exists(hero):
            hero = os.path.join(ASSETS, 'hero-chessboard.jpeg')
        if os.path.exists(hero):
            try:
                from PIL import Image, ImageTk
                img = Image.open(hero)
                img.thumbnail((420, 300), Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                frame = tk.Frame(self.root, bg=BG, highlightbackground=GOLD, highlightthickness=3)
                frame.pack(pady=10)
                lbl = tk.Label(frame, image=photo, bg=BG)
                lbl.image = photo
                lbl.pack()
            except Exception:
                pass

        tk.Label(self.root, text='WU CHESS', font=('Georgia', 36, 'bold'), fg=GOLD, bg=BG).pack()
        tk.Label(self.root, text='Da Mystery of Chessboxing 🎶', font=('Georgia', 12, 'italic'), fg='#888', bg=BG).pack(pady=4)

        def btn(text, cmd):
            # bouton doré stylisé : bordure dorée, fond sombre, hover doré
            b = tk.Button(self.root, text=text, command=cmd, font=('Georgia', 14, 'bold'),
                          bg='#1c1c1c', fg=GOLD, activebackground=GOLD, activeforeground='#000',
                          highlightbackground=GOLD, highlightthickness=2,
                          relief=tk.RIDGE, bd=2, width=34, pady=6)
            b.pack(pady=5)
            return b

        btn('⚔  2 joueurs (local)', lambda: self.start_local('2j'))
        btn(f'🤖  Contre l\'IA ({"Facile" if self.ia_level==1 else "Moyen" if self.ia_level==2 else "Difficile" if self.ia_level==3 else "Expert"})',
            lambda: self.start_local('ia'))
        btn('⚙️  Changer le niveau de l\'IA…', self.choose_level)
        btn('🌐  Héberger une partie en ligne', self.host_game)
        btn('🔑  Rejoindre une partie (IP:port)', self.join_game)
        self.net_lbl = tk.Label(self.root, text='', font=('Consolas', 10), fg='#9f9', bg=BG)
        self.net_lbl.pack(pady=6)
        tk.Label(self.root, text='Pièces Cburnett · Moteur python-chess · Ouvertures Lichess · Réseau TCP',
                 font=('Georgia', 9), fg='#666', bg=BG).pack(side=tk.BOTTOM, pady=8)

    def choose_level(self):
        lvl = simpledialog.askinteger('Niveau de l\'IA', '1=Facile  2=Moyen  3=Difficile  4=Expert',
                                      initialvalue=self.ia_level, minvalue=1, maxvalue=4, parent=self.root)
        if lvl:
            self.ia_level = lvl
            self._build_menu()

    def _open_game_window(self, board, on_move, color):
        """Ouvre la partie dans une fenêtre séparée et cache le menu."""
        self.root.withdraw()
        win = tk.Toplevel(self.root)
        win.configure(bg=BG)
        def on_exit():
            win.destroy()
            self.game_win = None
            self.root.deiconify()
            self._build_menu()
        self.game_win = GameWindow(win, board, on_move=on_move, my_color=color, on_exit=on_exit)

    def start_local(self, mode):
        board = chess.Board()
        def on_move(move):
            if move is None:
                return
            self.game_win.apply_move(move)
            if mode == 'ia' and not board.is_game_over() and board.turn == chess.BLACK:
                self.root.after(400, self._ia_play, board)
        self._open_game_window(board, on_move, chess.WHITE)

    def _ia_play(self, board):
        if board.is_game_over() or not self.game_win:
            return
        mv = best_move(board, self.ia_level)
        if mv and self.game_win:
            self.game_win.apply_move(mv)

    def host_game(self):
        self.server = GameServer(port=0, on_event=self._on_server_event)
        port = self.server.start()
        import socket as _s
        local_ip = _s.gethostbyname(_s.gethostname())
        # L'hôte joue aussi : il se connecte à son propre serveur en local (1er client => Blancs)
        self.client = GameClient('127.0.0.1', port, on_message=self._on_net)
        if not self.client.connect():
            messagebox.showerror('Erreur', 'Impossible de se connecter au serveur local.')
            return
        board = chess.Board()
        self._setup_net_game(board, self.client.send)
        self.net_lbl.config(text=f'Serveur lancé !\nIP locale : {local_ip}:{port}\n(à donner à ton ami, port à ouvrir sur ta box)\nEn attente d\'un adversaire…')

    def _on_server_event(self, ev):
        if ev.get('t') == 'peer_joined':
            self.root.after(0, lambda: self.net_lbl.config(text='Un adversaire se connecte…'))

    def _setup_net_game(self, board, send_fn):
        """Prépare une partie réseau. La fenêtre s'ouvre à la réception de {"t":"start","color":...}."""
        def on_net(msg):
            def handle():
                t = msg.get('t')
                if t == 'start':
                    color = chess.WHITE if msg.get('color') == 'w' else chess.BLACK
                    self._open_net_window(board, send_fn, color)
                elif t == 'move':
                    mv = chess.Move.from_uci(msg['uci'])
                    if mv in board.legal_moves and self.game_win:
                        self.game_win.apply_move(mv)
                elif t == 'reset':
                    board.reset()
                    if self.game_win:
                        self.game_win.selected = None
                        self.game_win.legal = set()
                        self.game_win.refresh()
                elif t == '__disconnected__':
                    messagebox.showinfo('Réseau', 'Adversaire déconnecté.')
            self.root.after(0, handle)
        self._net_handler = on_net
        self._send_fn = send_fn

    def _open_net_window(self, board, send_fn, color):
        """Ouvre la fenêtre de partie en ligne avec la couleur reçue du serveur."""
        self.my_color = color
        def on_move(move):
            if move is None:
                send_fn({'t': 'reset'})
                return
            send_fn({'t': 'move', 'uci': move.uci()})
        self._open_game_window(board, on_move, color)

    def join_game(self):
        addr = simpledialog.askstring('Rejoindre', 'Adresse du serveur (IP:port) :', parent=self.root)
        if not addr or ':' not in addr:
            return
        host, port_s = addr.rsplit(':', 1)
        try:
            port = int(port_s)
        except ValueError:
            return
        self.client = GameClient(host, port, on_message=self._on_net)
        if not self.client.connect():
            messagebox.showerror('Erreur', f'Impossible de se connecter à {host}:{port}')
            return
        board = chess.Board()
        self._setup_net_game(board, self.client.send)
        self.net_lbl.config(text=f'Connecté à {host}:{port} — en attente du démarrage…')

    def _on_net(self, msg):
        if self._net_handler:
            self._net_handler(msg)

    def run(self):
        self.root.mainloop()


if __name__ == '__main__':
    App().run()
