"""Moteur de jeu WU CHESS — règles via python-chess + IA minimax."""
import random
import chess

VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}

# Tables d'évaluation positionnelle (du point de vue des Blancs, a1 = index 0)
PST = {
    chess.PAWN: [
        0, 0, 0, 0, 0, 0, 0, 0,
        5, 10, 10, -20, -20, 10, 10, 5,
        5, -5, -10, 0, 0, -10, -5, 5,
        0, 0, 0, 20, 20, 0, 0, 0,
        5, 5, 10, 25, 25, 10, 5, 5,
        10, 10, 20, 30, 30, 20, 10, 10,
        50, 50, 50, 50, 50, 50, 50, 50,
        0, 0, 0, 0, 0, 0, 0, 0],
    chess.KNIGHT: [
        -50, -40, -30, -30, -30, -30, -40, -50,
        -40, -20, 0, 5, 5, 0, -20, -40,
        -30, 5, 10, 15, 15, 10, 5, -30,
        -30, 0, 15, 20, 20, 15, 0, -30,
        -30, 5, 15, 20, 20, 15, 5, -30,
        -30, 0, 10, 15, 15, 10, 0, -30,
        -40, -20, 0, 0, 0, 0, -20, -40,
        -50, -40, -30, -30, -30, -30, -40, -50],
    chess.BISHOP: [
        -20, -10, -10, -10, -10, -10, -10, -20,
        -10, 5, 0, 0, 0, 0, 5, -10,
        -10, 10, 10, 10, 10, 10, 10, -10,
        -10, 0, 10, 10, 10, 10, 0, -10,
        -10, 5, 5, 10, 10, 5, 5, -10,
        -10, 0, 5, 10, 10, 5, 0, -10,
        -10, 0, 0, 0, 0, 0, 0, -10,
        -20, -10, -10, -10, -10, -10, -10, -20],
    chess.ROOK: [
        0, 0, 0, 5, 5, 0, 0, 0,
        -5, 0, 0, 0, 0, 0, 0, -5,
        -5, 0, 0, 0, 0, 0, 0, -5,
        -5, 0, 0, 0, 0, 0, 0, -5,
        -5, 0, 0, 0, 0, 0, 0, -5,
        -5, 0, 0, 0, 0, 0, 0, -5,
        5, 10, 10, 10, 10, 10, 10, 5,
        0, 0, 0, 0, 0, 0, 0, 0],
    chess.QUEEN: [
        -20, -10, -10, -5, -5, -10, -10, -20,
        -10, 0, 5, 0, 0, 0, 0, -10,
        -10, 5, 5, 5, 5, 5, 0, -10,
        -5, 0, 5, 5, 5, 5, 0, -5,
        0, 0, 5, 5, 5, 5, 0, -5,
        -10, 0, 5, 5, 5, 5, 0, -10,
        -10, 0, 0, 0, 0, 0, 0, -10,
        -20, -10, -10, -5, -5, -10, -10, -20],
    chess.KING: [
        20, 30, 10, 0, 0, 10, 30, 20,
        20, 20, 0, 0, 0, 0, 20, 20,
        10, 10, 0, 0, 0, 0, 10, 10,
        -10, -20, -20, -20, -20, -20, -20, -10,
        -20, -30, -30, -40, -40, -30, -30, -20,
        -30, -40, -40, -50, -50, -40, -40, -30,
        -30, -40, -40, -50, -50, -40, -40, -30,
        -30, -40, -40, -50, -50, -40, -40, -30],
}

IA_DEPTH = {1: 1, 2: 2, 3: 3, 4: 4}


def evaluate(board: chess.Board) -> int:
    """Évaluation statique du point de vue des Blancs (centipions x10)."""
    if board.is_checkmate():
        return -99999 if board.turn == chess.WHITE else 99999
    if board.is_game_over():
        return 0
    s = 0
    for sq, piece in board.piece_map().items():
        idx = sq  # a1=0 .. h8=63, même orientation que les PST
        pst = PST[piece.piece_type][idx] if piece.color == chess.WHITE else -PST[piece.piece_type][chess.square_mirror(sq)]
        s += (1 if piece.color == chess.WHITE else -1) * (VAL[piece.piece_type] * 10 + pst)
    return s


def minimax(board: chess.Board, depth: int, alpha: int, beta: int, maximizing: bool) -> int:
    if depth == 0 or board.is_game_over():
        return evaluate(board)
    if maximizing:
        best = -float('inf')
        for m in board.legal_moves:
            board.push(m)
            best = max(best, minimax(board, depth - 1, alpha, beta, False))
            board.pop()
            alpha = max(alpha, best)
            if beta <= alpha:
                break
        return best
    best = float('inf')
    for m in board.legal_moves:
        board.push(m)
        best = min(best, minimax(board, depth - 1, alpha, beta, True))
        board.pop()
        beta = min(beta, best)
        if beta <= alpha:
            break
    return best


def best_move(board: chess.Board, level: int) -> chess.Move | None:
    """Retourne le meilleur coup pour l'IA selon le niveau (1=facile .. 4=expert)."""
    moves = list(board.legal_moves)
    if not moves:
        return None
    depth = IA_DEPTH.get(level, 2)
    best, best_moves = -float('inf'), []
    for m in moves:
        board.push(m)
        s = minimax(board, depth - 1, -float('inf'), float('inf'), True)
        board.pop()
        if level == 1:
            s += (random.random() - 0.5) * 40  # niveau facile : un peu d'aléatoire
        if s > best:
            best, best_moves = s, [m]
        elif s == best:
            best_moves.append(m)
    return random.choice(best_moves)


def game_status(board: chess.Board) -> str:
    """Texte de statut en français."""
    if board.is_checkmate():
        winner = 'Noirs' if board.turn == chess.WHITE else 'Blancs'
        return f'ÉCHEC ET MAT — {winner} gagnent !'
    if board.is_stalemate():
        return 'PAT — match nul'
    if board.is_insufficient_material():
        return 'NULLE — matériel insuffisant'
    turn = 'Blancs' if board.turn == chess.WHITE else 'Noirs'
    return f'Trait aux {turn}' + (' — ÉCHEC !' if board.is_check() else '')
