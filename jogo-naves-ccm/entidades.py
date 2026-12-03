import pygame
import random
from config import *
from assets import *

class Jogador(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = SPRITE_JOGADOR
        self.rect = self.image.get_rect(midbottom=(LARGURA // 2, ALTURA - 30))
        self.velocidade = 6
        self.vidas = 3
        self.cooldown_tiro = 0
        self.tiro_duplo = False

    def update(self):
        teclas = pygame.key.get_pressed()
        if (teclas[pygame.K_LEFT] or teclas[pygame.K_a]) and self.rect.left > 10:
            self.rect.x -= self.velocidade
        if (teclas[pygame.K_RIGHT] or teclas[pygame.K_d]) and self.rect.right < LARGURA - 10:
            self.rect.x += self.velocidade
        if (teclas[pygame.K_UP] or teclas[pygame.K_w]) and self.rect.top > ALTURA // 2:
            self.rect.y -= self.velocidade
        if (teclas[pygame.K_DOWN] or teclas[pygame.K_s]) and self.rect.bottom < ALTURA - 10:
            self.rect.y += self.velocidade

        if self.cooldown_tiro > 0:
            self.cooldown_tiro -= 1

    def atirar(self, grupo_tiros):
        if self.cooldown_tiro == 0:
            SOM_TIRO.play()
            if self.tiro_duplo:
                grupo_tiros.add(Tiro(self.rect.left + 8, self.rect.top, -10, CIANO))
                grupo_tiros.add(Tiro(self.rect.right - 8, self.rect.top, -10, CIANO))
            else:
                grupo_tiros.add(Tiro(self.rect.centerx, self.rect.top, -10, AMARELO))
            self.cooldown_tiro = 15

class Tiro(pygame.sprite.Sprite):
    def __init__(self, x, y, vel_y, cor):
        super().__init__()
        self.image = pygame.Surface((4, 14))
        self.image.fill(cor)
        self.rect = self.image.get_rect(center=(x, y))
        self.vel_y = vel_y

    def update(self):
        self.rect.y += self.vel_y
        if self.rect.bottom < 0 or self.rect.top > ALTURA:
            self.kill()

class Inimigo(pygame.sprite.Sprite):
    def __init__(self, x, y, tipo=1):
        super().__init__()
        self.tipo = tipo
        self.image = SPRITE_INIMIGO_1 if tipo == 1 else SPRITE_INIMIGO_2
        self.rect = self.image.get_rect(topleft=(x, y))
        self.hp = tipo
        self.direcao = 1

    def update(self, velocidade_x):
        self.rect.x += velocidade_x * self.direcao

class Boss(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = SPRITE_BOSS
        self.rect = self.image.get_rect(midtop=(LARGURA // 2, 60))
        self.hp_max = 40
        self.hp = self.hp_max
        self.vel_x = 3
        self.cooldown = 0

    def update(self, grupo_tiros_inimigos):
        self.rect.x += self.vel_x
        if self.rect.right >= LARGURA - 20 or self.rect.left <= 20:
            self.vel_x *= -1

        self.cooldown += 1
        if self.cooldown >= 45:
            self.cooldown = 0
            grupo_tiros_inimigos.add(Tiro(self.rect.centerx, self.rect.bottom, 6, VERMELHO))
            grupo_tiros_inimigos.add(Tiro(self.rect.left + 20, self.rect.bottom, 5, LARANJA))
            grupo_tiros_inimigos.add(Tiro(self.rect.right - 20, self.rect.bottom, 5, LARANJA))

class Particula(pygame.sprite.Sprite):
    def __init__(self, x, y, cor):
        super().__init__()
        self.image = pygame.Surface((4, 4))
        self.image.fill(cor)
        self.rect = self.image.get_rect(center=(x, y))
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-4, 4)
        self.vida = 20

    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        self.vida -= 1
        if self.vida <= 0:
            self.kill()