import pygame
import board

# pygame setup
pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

screen_w, screen_h = pygame.display.get_surface().get_size()

square_size = 100
board_size = square_size * 8

offset_x = (screen_w - board_size) // 2
offset_y = (screen_h - board_size) // 2

# Load the Images
piece_images = {}
for name, bitboard in board.bitboards.items():
    img = pygame.image.load(f"pieces/{name}.png").convert_alpha()
    piece_images[name] = pygame.transform.smoothscale(img, (square_size, square_size))


def highlight_color(sq):
    file = sq % 8
    row = 7 - sq // 8
    if (file + row) % 2 == 0:
        return (246, 247, 130)
    return (186, 203, 67)


def square_at_pixel(mx, my):
    for sq in range(64):
        file = sq % 8
        row = 7 - sq // 8

        square_corner_x = offset_x + file * square_size
        square_corner_y = offset_y + row * square_size

        if (square_corner_x <= mx < square_corner_x + square_size) and (
            square_corner_y <= my < square_corner_y + square_size
        ):
            return sq
    return None


def draw_board(selected_square, hover_sq):
    # fill the screen with a color to wipe away anything from last frame
    screen.fill((48, 46, 43))

    for row in range(8):
        for col in range(8):
            if (row + col) % 2 == 0:
                color = (235, 236, 208)
            else:
                color = (115, 149, 82)
            pygame.draw.rect(
                screen,
                color,
                (
                    offset_x + col * square_size,
                    offset_y + row * square_size,
                    square_size,
                    square_size,
                ),
            )
    if selected_square is not None:
        file = selected_square % 8
        row = 7 - selected_square // 8

        square_corner_x = offset_x + file * square_size
        square_corner_y = offset_y + row * square_size

        pygame.draw.rect(
            screen,
            highlight_color(selected_square),
            (
                square_corner_x,
                square_corner_y,
                square_size,
                square_size,
            ),
        )

    if hover_sq is not None and board.piece_at(hover_sq) is not None:
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
        file = hover_sq % 8
        row = 7 - hover_sq // 8

        square_corner_x = offset_x + file * square_size
        square_corner_y = offset_y + row * square_size

        pygame.draw.rect(
            screen,
            (255, 255, 255),
            (square_corner_x, square_corner_y, square_size, square_size),
            3,
        )


def draw_pieces():
    for name, bitboard in board.bitboards.items():
        for sq in range(64):
            if (bitboard >> sq) & 1:
                file = sq % 8
                row = 7 - sq // 8
                square_corner_x = offset_x + file * square_size
                square_corner_y = offset_y + row * square_size
                screen.blit(
                    piece_images[name],
                    (square_corner_x, square_corner_y),
                )


def draw_attack_squares(selected_square):
    if selected_square is None:
        return
    border_width = square_size // 10

    for sq in range(64):
        if (
            board.is_valid_move(selected_square, sq)
            and board.color_at(selected_square) == board.turn_color()
        ):
            file = sq % 8
            row = 7 - sq // 8
            square_center_x = offset_x + file * square_size + (square_size // 2)
            square_center_y = offset_y + row * square_size + (square_size // 2)

            if (file + row) % 2 == 1:
                color = (104, 134, 74)
            else:
                color = (212, 213, 188)

            if board.piece_at(sq) is None:
                pygame.draw.circle(
                    screen,
                    color,
                    (square_center_x, square_center_y),
                    square_size // 6,
                )
            else:
                pygame.draw.circle(
                    screen,
                    color,
                    (square_center_x, square_center_y),
                    square_size // 2,
                    width=border_width,
                )
