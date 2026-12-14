import pygame
from rendering.hud import HudRenderer

pygame.init()
HUD_HEIGHT = 58
WIDTH = 14 * 32  # 448 px
HEIGHT = 14 * 32 + HUD_HEIGHT  # 506 px com barra de 58px
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Teste HUD 448px")

hud = HudRenderer(height=HUD_HEIGHT, font_size=17)
clock = pygame.time.Clock()

# Cenário de teste com valores altos para validar que não há sobreposição
score = 999999
highscore = 999999
lives = 5
level_num = 12
total_levels = 12
time_left = 99

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((0, 0, 0))
    hud.draw(
        surface=screen,
        score=score,
        highscore=highscore,
        lives=lives,
        level_num=level_num,
        total_levels=total_levels,
        time_left=time_left,
        life_icon=None,
    )

    pygame.display.flip()
    clock.tick(30)

pygame.quit()

