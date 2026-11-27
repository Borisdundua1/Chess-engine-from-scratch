import pygame
import board
import render

clock = pygame.time.Clock()
dt = 0

# Source - https://stackoverflow.com/a/20842987
# Posted by Bartlomiej Lewandowski, modified by community. See post 'Timeline' for change history
# Retrieved 2026-11-23, License - CC BY-SA 4.0
pygame.font.init()
my_font = pygame.font.SysFont("Comic Sans MS", 60)
text_surface = my_font.render("Promote: Press Q / R / B / N", False, (255, 255, 255))

selected_square = None
moving_piece = None
pending_promotion = None

PROMOTION_KEYS = {  # NEW
    pygame.K_q: "Q",
    pygame.K_r: "R",
    pygame.K_b: "B",
    pygame.K_n: "N",
}


running = True
while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

        if pending_promotion is not None:
            if event.type == pygame.KEYDOWN and event.key in PROMOTION_KEYS:
                from_sq, to_sq = pending_promotion
                board.move_piece(from_sq, to_sq, PROMOTION_KEYS[event.key])
                pending_promotion = None
                selected_square = None
                moving_piece = None
            continue

        # Handle square selection and clicks
        if event.type == pygame.MOUSEBUTTONDOWN:
            sq = render.square_at_pixel(*event.pos)

            if sq is None:  # if it is clicked outside of the board
                selected_square = None
                moving_piece = None
                continue

            clicked_piece = board.piece_at(
                sq
            )  # stores the string of the selected piece

            if sq == selected_square:
                selected_square = None
                moving_piece = None
            elif (
                moving_piece is None
            ):  # even if it is not moving piece it gets highlighted
                selected_square = sq if clicked_piece is not None else None

                side_to_move = "w" if board.white_to_move else "b"
                if clicked_piece is not None and board.color_at(sq) == side_to_move:
                    moving_piece = sq

            elif clicked_piece is not None and board.color_at(sq) == board.color_at(
                moving_piece
            ):
                selected_square = sq
                moving_piece = sq
            else:
                if board.is_valid_move(moving_piece, sq):
                    if board.is_promotion_move(moving_piece, sq):
                        pending_promotion = (moving_piece, sq)
                        print("Promote: press Q / R / B / N")
                    else:
                        board.move_piece(moving_piece, sq)
                        selected_square = None
                        moving_piece = None
                else:
                    selected_square = None
                    moving_piece = None

    # store the square which is being hovered on by the mouse. hover_sq = None if mouse is off board
    hover_sq = render.square_at_pixel(*pygame.mouse.get_pos())

    # Draw the board
    render.draw_board(selected_square, hover_sq)

    # highlight the square we can attack with a selected piece
    render.draw_attack_squares(selected_square)

    # Draw the pieces
    render.draw_pieces()

    # if we need to promote, ,display text
    if pending_promotion is not None:
        render.screen.blit(
            text_surface, (render.offset_x, render.offset_y + render.board_size + 10)
        )

    # flip() the display to put your work on screen
    pygame.display.flip()

    # limits FPS to 60
    # dt is delta time in seconds, used for framerate-
    # independent physics.
    dt = clock.tick(60) / 1000

pygame.quit()
