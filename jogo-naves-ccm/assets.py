import pygame
import math
import array
from config import *

# Inicializa o mixer de áudio antes de gerar os sons
pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)

def gerar_som(freq_inicial, freq_final, duracao):
    sample_rate = 22050
    n_samples = int(sample_rate * duracao)
    buf = array.array('h')
    for i in range(n_samples):
        t = i / sample_rate
        progresso = i / n_samples
        freq = freq_inicial + (freq_final - freq_inicial) * progresso
        val = 8000 if math.sin(2 * math.pi * freq * t) > 0 else -8000
        val = int(val * (1 - progresso))
        buf.append(val)
    return pygame.mixer.Sound(buffer=buf)

# Efeitos Sonoros
SOM_TIRO = gerar_som(800, 200, 0.12)
SOM_EXPLOSAO = gerar_som(180, 40, 0.25)
SOM_DANO = gerar_som(120, 50, 0.4)
SOM_POWERUP = gerar_som(400, 1000, 0.2)

def criar_sprite(matriz, mapa_cores, escala=4):
    altura = len(matriz)
    largura = len(matriz[0])
    surf = pygame.Surface((largura * escala, altura * escala), pygame.SRCALPHA)
    for y, linha in enumerate(matriz):
        for x, char in enumerate(linha):
            if char in mapa_cores:
                pygame.draw.rect(surf, mapa_cores[char], (x * escala, y * escala, escala, escala))
    return surf

# Matrizes Pixel Art
MATRIZ_NAVE = [
    ".....CC.....",
    "....CCCC....",
    "....CBBC....",
    "...CCCCCC...",
    "..CCWWWWCC..",
    ".CCCWWWWCCC.",
    "CCCCWWWWCCCC",
    "CC.CCCCCC.CC",
    "C..CC..CC..C",
    "...LL..LL..."
]

MATRIZ_INIMIGO = [
    "..VV....VV..",
    "...VV..VV...",
    "..VVVVVVVV..",
    ".VVAAVVAAVV.",
    "VVVVVVVVVVVV",
    "V.VVVVVVVV.V",
    "V.V......V.V",
    "...VV..VV..."
]

MATRIZ_BOSS = [
    "....RRRRRRRR....",
    "..RRRRRRRRRRRR..",
    ".RRRRLLLLLLRRRR.",
    "RRRRLLAALLAALLRR",
    "RRRRLLLLLLLLLLRR",
    "RRRRRRRRRRRRRRRR",
    ".RR.RR.RR.RR.RR.",
    ".R..R..RR..R..R."
]

# Sprites Prontas
SPRITE_JOGADOR = criar_sprite(MATRIZ_NAVE, {'C': CIANO, 'B': BRANCO, 'W': AZUL_NAVE, 'L': LARANJA}, escala=4)
SPRITE_INIMIGO_1 = criar_sprite(MATRIZ_INIMIGO, {'V': VERDE, 'A': AMARELO}, escala=3)
SPRITE_INIMIGO_2 = criar_sprite(MATRIZ_INIMIGO, {'V': ROXO, 'A': VERMELHO}, escala=3)
SPRITE_BOSS = criar_sprite(MATRIZ_BOSS, {'R': VERMELHO, 'L': LARANJA, 'A': AMARELO}, escala=8)