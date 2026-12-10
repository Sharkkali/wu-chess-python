"""Moteur de jeu WU CHESS — règles via python-chess + IA négamax."""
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
    """Évaluation statique du point de vue du joueur au trait (centipions x10)."""
    if board.is_checkmate():
        return -99999  # le joueur au trait est échec et mat
    if board.is_game_over():
        return 0
    s = 0
    for sq, piece in board.piece_map().items():
        if piece.color == chess.WHITE:
            s += VAL[piece.piece_type] * 10 + PST[piece.piece_type][sq]
        else:
            s -= VAL[piece.piece_type] * 10 + PST[piece.piece_type][chess.square_mirror(sq)]
    # score global = Blancs - Noirs ; on le renvoie du point de vue du joueur au trait
    return s if board.turn == chess.WHITE else -s


def negamax(board: chess.Board, depth: int, alpha: int, beta: int) -> int:
    """Recherche négamax avec élagage alpha-bêta : score du point de vue du joueur au trait."""
    if depth == 0 or board.is_game_over():
        return evaluate(board)
    best = -float('inf')
    for m in board.legal_moves:
        board.push(m)
        best = max(best, -negamax(board, depth - 1, -beta, -alpha))
        board.pop()
        alpha = max(alpha, best)
        if alpha >= beta:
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
        s = -negamax(board, depth - 1, -float('inf'), float('inf'))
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
