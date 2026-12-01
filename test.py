import board

START = dict(board.bitboards)

# Set to False if you haven't written promotion yet
TEST_PROMOTION = True


def sq(name):  # "c4" -> 26
    return (int(name[1]) - 1) * 8 + (ord(name[0]) - ord("a"))


def bits(*names):  # bits("a1", "c4") -> bitboard with those squares set
    result = 0
    for n in names:
        result |= 1 << sq(n)
    return result


def show(bb):  # bitboard -> text grid (rank 8 on top, a-file on the left)
    s = format(bb, "064b")
    return "\n".join(s[i : i + 8][::-1] for i in range(0, 64, 8))


def reset():  # starting position
    board.bitboards.update(START)
    board.white_to_move = True
    board.en_passant_square = None


def setup(**pieces):  # empty board, then place pieces: setup(wN=["h1"])
    for name in board.bitboards:
        board.bitboards[name] = 0
    for name, squares in pieces.items():
        board.bitboards[name] = bits(*squares)
    board.white_to_move = True
    board.en_passant_square = None


passed = 0
failed = 0


def check(label, got, expected):
    global passed, failed
    if got == expected:
        passed += 1
        return
    failed += 1
    print("FAIL:", label)
    if isinstance(expected, int) and not isinstance(expected, bool):
        print("got:\n" + show(got))
        print("expected:\n" + show(expected))
    else:
        print("   got:", got, "  expected:", expected)
    print()


def valid(a, b):
    return board.is_valid_move(sq(a), sq(b))


# ================= position basics =================
reset()
check("piece_at a2", board.piece_at(8), "wP")
check("piece_at e1", board.piece_at(4), "wK")
check("piece_at d1", board.piece_at(3), "wQ")
check("piece_at e8", board.piece_at(60), "bK")
check("piece_at d8", board.piece_at(59), "bQ")
check("piece_at d4 (empty)", board.piece_at(27), None)
check("color_at e1", board.color_at(4), "w")
check("color_at e8", board.color_at(60), "b")
check("color_at d4 (empty)", board.color_at(27), None)
check("white pieces at start", board.colored_pieces("w"), 0xFFFF)
check("black pieces at start", board.colored_pieces("b"), 0xFFFF000000000000)

# ================= knight_attacks =================
check(
    "knight d4",
    board.knight_attacks(bits("d4")),
    bits("b3", "b5", "c2", "c6", "e2", "e6", "f3", "f5"),
)
check("knight a1", board.knight_attacks(bits("a1")), bits("b3", "c2"))
check("knight h1", board.knight_attacks(bits("h1")), bits("f2", "g3"))
check("knight a8", board.knight_attacks(bits("a8")), bits("b6", "c7"))
check("knight h8", board.knight_attacks(bits("h8")), bits("f7", "g6"))
check("knight a4", board.knight_attacks(bits("a4")), bits("b2", "b6", "c3", "c5"))
check("knight h4", board.knight_attacks(bits("h4")), bits("g2", "g6", "f3", "f5"))
check(
    "knight b4",
    board.knight_attacks(bits("b4")),
    bits("a2", "a6", "c2", "c6", "d3", "d5"),
)
check(
    "knight g4",
    board.knight_attacks(bits("g4")),
    bits("e3", "e5", "f2", "f6", "h2", "h6"),
)
check(
    "two knights b1+g1",
    board.knight_attacks(bits("b1", "g1")),
    bits("a3", "c3", "d2", "e2", "f3", "h3"),
)

# ================= king_attacks =================
check(
    "king d4",
    board.king_attacks(bits("d4")),
    bits("c3", "d3", "e3", "c4", "e4", "c5", "d5", "e5"),
)
check("king a1", board.king_attacks(bits("a1")), bits("a2", "b1", "b2"))
check("king h1", board.king_attacks(bits("h1")), bits("g1", "g2", "h2"))
check("king a8", board.king_attacks(bits("a8")), bits("a7", "b7", "b8"))
check("king h8", board.king_attacks(bits("h8")), bits("g8", "g7", "h7"))
check("king a4", board.king_attacks(bits("a4")), bits("a3", "a5", "b3", "b4", "b5"))
check("king h4", board.king_attacks(bits("h4")), bits("g3", "g4", "g5", "h3", "h5"))
check("king d1", board.king_attacks(bits("d1")), bits("c1", "e1", "c2", "d2", "e2"))
check("king d8", board.king_attacks(bits("d8")), bits("c8", "e8", "c7", "d7", "e7"))


# ================= pawn_attacks =================
# blockers = any pieces in the way, enemies = enemy pieces, ep = en passant square name
def pawn_targets(start, color, blockers=(), enemies=(), ep=None):
    enemy = bits(*enemies)
    occupied = bits(*blockers) | enemy | bits(start)
    ep_bit = 0 if ep is None else bits(ep)
    return board.pawn_attacks(bits(start), color, occupied, enemy, ep_bit)


# --- white pushes ---
check("white e2, empty board", pawn_targets("e2", "w"), bits("e3", "e4"))
check("white e2, blocked on e3", pawn_targets("e2", "w", blockers=["e3"]), 0)
check("white e2, blocked on e4", pawn_targets("e2", "w", blockers=["e4"]), bits("e3"))
check("white e2, enemy straight ahead", pawn_targets("e2", "w", enemies=["e3"]), 0)
check("white e3 (no double step)", pawn_targets("e3", "w"), bits("e4"))
check(
    "white e4, enemies behind",
    pawn_targets("e4", "w", enemies=["d3", "f3"]),
    bits("e5"),
)

# --- white captures ---
check(
    "white e2, enemies on d3+f3",
    pawn_targets("e2", "w", enemies=["d3", "f3"]),
    bits("e3", "e4", "d3", "f3"),
)
check("white a4 takes b5", pawn_targets("a4", "w", enemies=["b5"]), bits("a5", "b5"))
check("white h4 takes g5", pawn_targets("h4", "w", enemies=["g5"]), bits("h5", "g5"))
check("white g4 takes h5", pawn_targets("g4", "w", enemies=["h5"]), bits("g5", "h5"))
check("white b4 takes a5", pawn_targets("b4", "w", enemies=["a5"]), bits("b5", "a5"))

# --- white wraparound (must NOT capture) ---
check(
    "white a4, enemy on h4 (wrap)", pawn_targets("a4", "w", enemies=["h4"]), bits("a5")
)
check(
    "white h4, enemy on a6 (wrap)", pawn_targets("h4", "w", enemies=["a6"]), bits("h5")
)

# --- black pushes ---
check("black e7, empty board", pawn_targets("e7", "b"), bits("e6", "e5"))
check("black e7, blocked on e6", pawn_targets("e7", "b", blockers=["e6"]), 0)
check("black e7, blocked on e5", pawn_targets("e7", "b", blockers=["e5"]), bits("e6"))
check("black e5 (no double step)", pawn_targets("e5", "b"), bits("e4"))

# --- black captures ---
check(
    "black e7, enemies on d6+f6",
    pawn_targets("e7", "b", enemies=["d6", "f6"]),
    bits("e6", "e5", "d6", "f6"),
)
check("black a5 takes b4", pawn_targets("a5", "b", enemies=["b4"]), bits("a4", "b4"))
check("black g5 takes h4", pawn_targets("g5", "b", enemies=["h4"]), bits("g4", "h4"))
check("black b5 takes a4", pawn_targets("b5", "b", enemies=["a4"]), bits("b4", "a4"))

# --- black wraparound (must NOT capture) ---
check(
    "black a5, enemy on h3 (wrap)", pawn_targets("a5", "b", enemies=["h3"]), bits("a4")
)
check(
    "black h5, enemy on a5 (wrap)", pawn_targets("h5", "b", enemies=["a5"]), bits("h4")
)

# --- en passant target squares ---
check("white e5, ep on d6", pawn_targets("e5", "w", ep="d6"), bits("e6", "d6"))
check("white e5, ep on f6", pawn_targets("e5", "w", ep="f6"), bits("e6", "f6"))
check("black d4, ep on e3", pawn_targets("d4", "b", ep="e3"), bits("d3", "e3"))
check("black d4, ep on c3", pawn_targets("d4", "b", ep="c3"), bits("d3", "c3"))
check("white e5, ep far away (a6)", pawn_targets("e5", "w", ep="a6"), bits("e6"))
check("ep square does not block a push", pawn_targets("d5", "w", ep="d6"), bits("d6"))

# ================= is_valid_move: starting position =================
reset()
check("b1->c3", valid("b1", "c3"), True)
check("b1->a3", valid("b1", "a3"), True)
check("b1->d2 (own pawn)", valid("b1", "d2"), False)
check("g1->f3", valid("g1", "f3"), True)
check("g1->h3", valid("g1", "h3"), True)
check("g1->g3", valid("g1", "g3"), False)
check("e1->e2 (own pawn)", valid("e1", "e2"), False)
check("e2->e3", valid("e2", "e3"), True)
check("e2->e4", valid("e2", "e4"), True)
check("e2->e5", valid("e2", "e5"), False)
check("e2->d3 (empty, no capture)", valid("e2", "d3"), False)
check("a2->a4", valid("a2", "a4"), True)
check("e7->e6", valid("e7", "e6"), True)
check("e7->e5", valid("e7", "e5"), True)
check("e7->e4", valid("e7", "e4"), False)
check("g8->f6", valid("g8", "f6"), True)
check("empty square d4", valid("d4", "d5"), False)

# ================= is_valid_move: custom positions =================
setup(wN=["h1"])
check("knight h1->g3", valid("h1", "g3"), True)
check("knight h1->f2", valid("h1", "f2"), True)
check("knight h1->b3 (wrap)", valid("h1", "b3"), False)
check("knight h1->h3", valid("h1", "h3"), False)

setup(wN=["b1"], wP=["d2"], bP=["c3"])
check("knight captures on c3", valid("b1", "c3"), True)
check("knight blocked by own d2", valid("b1", "d2"), False)

setup(wK=["h4"])
check("king h4->g5", valid("h4", "g5"), True)
check("king h4->h5", valid("h4", "h5"), True)
check("king h4->a5 (wrap)", valid("h4", "a5"), False)
check("king h4->h6", valid("h4", "h6"), False)

setup(wK=["e1"], wP=["e2"], bP=["d2"])
check("king captures d2", valid("e1", "d2"), True)
check("king blocked by own e2", valid("e1", "e2"), False)
check("king e1->f1", valid("e1", "f1"), True)
check("king e1->e3", valid("e1", "e3"), False)

setup(wP=["e4"], bP=["d5", "e5"])
check("pawn captures d5", valid("e4", "d5"), True)
check("pawn blocked by e5", valid("e4", "e5"), False)
check("pawn e4->f5 (empty)", valid("e4", "f5"), False)

setup(wP=["e2"], wN=["e3"])
check("pawn blocked by own knight", valid("e2", "e3"), False)
check("pawn can't double-step through own knight", valid("e2", "e4"), False)

# ---- en passant through is_valid_move ----
setup(wP=["e4"], bP=["d4"])
board.en_passant_square = sq("e3")
check("ep: black d4->e3 valid", valid("d4", "e3"), True)
board.en_passant_square = None
check("no ep without the flag", valid("d4", "e3"), False)

setup(wP=["e5"], bP=["d5"])
board.en_passant_square = sq("d6")
check("ep: white e5->d6 valid", valid("e5", "d6"), True)
check("ep: white e5->f6 not valid (no piece there)", valid("e5", "f6"), False)

# ================= move_piece =================
reset()
board.move_piece(sq("e2"), sq("e4"))
check("move: e4 has wP", board.piece_at(sq("e4")), "wP")
check("move: e2 is empty", board.piece_at(sq("e2")), None)
check("move: turn passes to black", board.white_to_move, False)

setup(wN=["c3"], bP=["d5"])
board.move_piece(sq("c3"), sq("d5"))
check("capture: d5 has wN", board.piece_at(sq("d5")), "wN")
check("capture: c3 is empty", board.piece_at(sq("c3")), None)
check("capture: bP bitboard is empty", board.bitboards["bP"], 0)

# ---- en passant flag: setting and expiry ----
reset()
board.move_piece(sq("e2"), sq("e4"))
check("flag set to e3 after e2-e4", board.en_passant_square, sq("e3"))
board.move_piece(sq("g8"), sq("f6"))
check("flag cleared after another move", board.en_passant_square, None)

reset()
board.move_piece(sq("e7"), sq("e5"))
check("flag set to e6 after e7-e5", board.en_passant_square, sq("e6"))

reset()
board.move_piece(sq("e2"), sq("e3"))
check("single push sets no flag", board.en_passant_square, None)

setup(wR=["a1"])
board.move_piece(sq("a1"), sq("a3"))
check("rook moving 2 squares sets no flag", board.en_passant_square, None)

reset()
board.move_piece(sq("e2"), sq("e4"))
board.move_piece(sq("a7"), sq("a6"))
board.move_piece(sq("e4"), sq("e5"))
check("flag stays None after more moves", board.en_passant_square, None)

# ---- en passant captures ----
setup(wP=["e4"], bP=["d4"])
board.en_passant_square = sq("e3")
board.move_piece(sq("d4"), sq("e3"))
check("ep black: bP now on e3", board.piece_at(sq("e3")), "bP")
check("ep black: wP on e4 is gone", board.piece_at(sq("e4")), None)
check("ep black: d4 is empty", board.piece_at(sq("d4")), None)
check("ep black: wP bitboard is empty", board.bitboards["wP"], 0)

setup(wP=["e5"], bP=["d5"])
board.en_passant_square = sq("d6")
board.move_piece(sq("e5"), sq("d6"))
check("ep white: wP now on d6", board.piece_at(sq("d6")), "wP")
check("ep white: bP on d5 is gone", board.piece_at(sq("d5")), None)
check("ep white: e5 is empty", board.piece_at(sq("e5")), None)
check("ep white: bP bitboard is empty", board.bitboards["bP"], 0)

# an unrelated pawn must survive an en passant capture
setup(wP=["e5", "h2"], bP=["d5", "h7"])
board.en_passant_square = sq("d6")
board.move_piece(sq("e5"), sq("d6"))
check("ep: other black pawn survives", board.piece_at(sq("h7")), "bP")
check("ep: other white pawn survives", board.piece_at(sq("h2")), "wP")

# a normal pawn move while a flag exists is NOT an ep capture
setup(wP=["e5", "a2"], bP=["d5"])
board.en_passant_square = sq("d6")
board.move_piece(sq("a2"), sq("a3"))
check("normal move leaves d5 pawn alone", board.piece_at(sq("d5")), "bP")
check("normal move clears the old flag", board.en_passant_square, None)

# ================= promotion =================
if TEST_PROMOTION:
    setup(wP=["e7"])
    board.move_piece(sq("e7"), sq("e8"))
    check("promotion: e8 has wQ", board.piece_at(sq("e8")), "wQ")
    check("promotion: no pawn left", board.bitboards["wP"], 0)

    setup(wP=["e7"], bR=["d8"])
    board.move_piece(sq("e7"), sq("d8"))
    check("capture-promotion: d8 has wQ", board.piece_at(sq("d8")), "wQ")
    check("capture-promotion: rook is gone", board.bitboards["bR"], 0)

    setup(bP=["a2"])
    board.move_piece(sq("a2"), sq("a1"))
    check("black promotion: a1 has bQ", board.piece_at(sq("a1")), "bQ")
    check("black promotion: no pawn left", board.bitboards["bP"], 0)

    setup(wP=["e6"])
    board.move_piece(sq("e6"), sq("e7"))
    check("no promotion on rank 7", board.piece_at(sq("e7")), "wP")

reset()
print(f"{passed} passed, {failed} failed")
