# BITBOARDS
bitboards = {
    "wP": 0x000000000000FF00,
    "wN": 0x0000000000000042,
    "wB": 0x0000000000000024,
    "wR": 0x0000000000000081,
    "wQ": 0x0000000000000008,
    "wK": 0x0000000000000010,
    "bP": 0x00FF000000000000,
    "bN": 0x4200000000000000,
    "bB": 0x2400000000000000,
    "bR": 0x8100000000000000,
    "bQ": 0x0800000000000000,
    "bK": 0x1000000000000000,
}

white_to_move = True
en_passant_square = None


def piece_at(sq):
    if sq < 0 or sq > 63:
        return None

    for name, bitboard in bitboards.items():
        if (bitboard >> sq) & 1:
            return name
    return None


def occupied():
    occupied_bb = 0
    for name, bitboard in bitboards.items():
        occupied_bb |= bitboard
    return occupied_bb


def color_at(sq):
    piece = piece_at(sq)
    if piece is None or sq is None:
        return None
    return piece[0]


def move_piece(from_sq, to_sq, promotion="Q"):
    global white_to_move, en_passant_square

    moving = piece_at(from_sq)
    captured = piece_at(to_sq)
    if moving is None:
        return

    is_ep_capture = moving[1] == "P" and to_sq == en_passant_square and captured is None

    if is_ep_capture:
        if color_at(from_sq) == "w":
            bitboards["bP"] &= ~(1 << (to_sq - 8))
        elif color_at(from_sq) == "b":
            bitboards["wP"] &= ~(1 << (to_sq + 8))

    en_passant_square = None

    if captured is not None:
        bitboards[captured] = bitboards[captured] & ~(1 << to_sq)

    if moving[1] == "P" and abs(to_sq - from_sq) == 16:
        if color_at(from_sq) == "w":
            en_passant_square = from_sq + 8
        elif color_at(from_sq) == "b":
            en_passant_square = from_sq - 8

    bitboards[moving] = bitboards[moving] & ~(1 << from_sq)
    bitboards[moving] = bitboards[moving] | (1 << to_sq)

    if moving[1] == "P":
        last_rank = 7 if moving[0] == "w" else 0
        if to_sq // 8 == last_rank:
            bitboards[moving] &= ~(1 << to_sq)
            bitboards[moving[0] + promotion] |= 1 << to_sq

    white_to_move = not white_to_move


def is_promotion_move(from_sq, to_sq):
    piece = piece_at(from_sq)
    if piece is None or piece[1] != "P":
        return False
    last_rank = 7 if piece[0] == "w" else 0
    return to_sq // 8 == last_rank


def turn_color():
    return "w" if white_to_move else "b"


def colored_pieces(color):
    result = 0
    for name, bitboard in bitboards.items():
        if name[0] == color:
            result = result | bitboard
    return result


def knight_attacks(knight):
    not_h_file = 0xFEFEFEFEFEFEFEFE
    not_gh_file = 0xFCFCFCFCFCFCFCFC
    not_a_file = 0x7F7F7F7F7F7F7F7F
    not_ab_file = 0x3F3F3F3F3F3F3F3F

    attacks = 0
    attacks |= knight << 10 & not_gh_file  # (+1, +2)
    attacks |= knight << 6 & not_ab_file  # (+1, -2)
    attacks |= knight << 17 & not_h_file  # (+2, +1)
    attacks |= knight << 15 & not_a_file  # (+2, -1)
    attacks |= knight >> 6 & not_gh_file  # (+1, -2)
    attacks |= knight >> 10 & not_ab_file  # (+1, +2)
    attacks |= knight >> 15 & not_h_file  # (+2, -1)
    attacks |= knight >> 17 & not_a_file  # (+2, +1)

    return attacks & 0xFFFFFFFFFFFFFFFF


def king_attacks(king):
    not_a_file = 0xFEFEFEFEFEFEFEFE
    not_h_file = 0x7F7F7F7F7F7F7F7F

    attacks = 0
    attacks |= (king << 9) & not_a_file  # left
    attacks |= (king << 7) & not_h_file  # right
    attacks |= king << 8  # up
    attacks |= (king << 1) & not_a_file  # left
    attacks |= (king >> 1) & not_h_file  # right
    attacks |= (king >> 7) & not_a_file  # left
    attacks |= (king >> 9) & not_h_file  # right
    attacks |= king >> 8  # down

    return attacks & 0xFFFFFFFFFFFFFFFF


def pawn_attacks(pawn, color, occupied, enemy, ep_bit):
    not_a_file = 0xFEFEFEFEFEFEFEFE
    not_h_file = 0x7F7F7F7F7F7F7F7F
    rank_2 = 0x000000000000FF00
    rank_7 = 0x00FF000000000000

    attacks = 0
    if color == "w" and (pawn & rank_2 == pawn):
        if pawn << 8 & (enemy | occupied):
            pass
        else:
            attacks |= (pawn << 8) & ~occupied & ~enemy
            attacks |= (pawn << 16) & ~occupied & ~enemy
    elif color == "b" and (pawn & rank_7 == pawn):
        if pawn >> 8 & (enemy | occupied):
            pass
        else:
            attacks |= (pawn >> 8) & ~occupied & ~enemy
            attacks |= (pawn >> 16) & ~occupied & ~enemy
    else:
        if color == "w":
            attacks |= (pawn << 8) & ~occupied & ~enemy
        elif color == "b":
            attacks |= (pawn >> 8) & ~occupied & ~enemy

    if color == "w":
        attacks |= (pawn << 7) & (enemy | ep_bit) & not_h_file
        attacks |= (pawn << 9) & (enemy | ep_bit) & not_a_file
    else:
        attacks |= (pawn >> 7) & (enemy | ep_bit) & not_a_file
        attacks |= (pawn >> 9) & (enemy | ep_bit) & not_h_file

    return attacks & 0xFFFFFFFFFFFFFFFF


def rook_attacks(rook_bb, sq_pos, occupied):
    attacks = 0
    file = sq_pos % 8

    for i in range(sq_pos + 8, 64, 8):
        attacks |= 1 << i
        if (occupied >> i) & 1:
            break

    for i in range(sq_pos - 8, -1, -8):
        attacks |= 1 << i
        if (occupied >> i) & 1:
            break

    for i in range(sq_pos + 1, sq_pos + 8 - file):
        attacks |= 1 << i
        if (occupied >> i) & 1:
            break

    for i in range(sq_pos - 1, sq_pos - file - 1, -1):
        attacks |= 1 << i
        if (occupied >> i) & 1:
            break

    return attacks


def is_valid_move(from_sq, to_sq):
    piece = piece_at(from_sq)
    if piece is None:
        return False

    global en_passant_square
    ep_bit = 0 if en_passant_square is None else (1 << en_passant_square)
    own = colored_pieces(piece[0])  # stores a bitboard of every piece of same color
    enemy_color = "w" if color_at(from_sq) == "b" else "b"
    enemy = colored_pieces(enemy_color)

    if piece[1] == "N":
        targets = knight_attacks(1 << from_sq) & ~own
        return (targets >> to_sq) & 1 == 1

    if piece[1] == "K":
        targets = king_attacks(1 << from_sq) & ~own
        return (targets >> to_sq) & 1 == 1

    if piece[1] == "P":
        pawn_color = color_at(from_sq)
        targets = pawn_attacks(1 << from_sq, pawn_color, own, enemy, ep_bit) & ~own
        return (targets >> to_sq) & 1 == 1

    if piece[1] == "R":
        pawn_color = color_at(from_sq)
        targets = rook_attacks(1 << from_sq, from_sq, occupied()) & ~own
        return (targets >> to_sq) & 1 == 1

    return True


"""
Highlight the attack squares
"""
