import pygame
import random
from config import *
from assets import *
from entidades import Jogador, Inimigo, Boss, Tiro, Particula

pygame.init()
TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption(TITULO)

def main():
    clock = pygame.time.Clock()
    fonte = pygame.font.SysFont("Courier", 20, bold=True)
    fonte_grande = pygame.font.SysFont("Courier", 36, bold=True)

    estrelas = [[random.randint(0, LARGURA), random.randint(0, ALTURA), random.randint(1, 3)] for _ in range(60)]

    def iniciar_jogo():
        jogador = Jogador()
        grupo_jogador = pygame.sprite.GroupSingle(jogador)
        inimigos = pygame.sprite.Group()
        tiros_jogador = pygame.sprite.Group()
        tiros_inimigos = pygame.sprite.Group()
        particulas = pygame.sprite.Group()
        boss_grupo = pygame.sprite.GroupSingle()
        return jogador, grupo_jogador, inimigos, tiros_jogador, tiros_inimigos, particulas, boss_grupo

    def criar_onda(fase, inimigos, boss_grupo):
        inimigos.empty()
        if fase < 3:
            for linha in range(3 + fase):
                for col in range(8):
                    tipo = 2 if (fase == 2 and linha < 2) else 1
                    inimigos.add(Inimigo(60 + col * 60, 70 + linha * 45, tipo))
        else:
            boss_grupo.add(Boss())

    jogador, grupo_jogador, inimigos, tiros_jogador, tiros_inimigos, particulas, boss_grupo = iniciar_jogo()
    fase = 1
    pontuacao = 0
    vel_inimigos = 2
    estado = "INICIO"
    criar_onda(fase, inimigos, boss_grupo)

    rodando = True
    while rodando:
        clock.tick(FPS)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            if evento.type == pygame.KEYDOWN:
                if estado in ["INICIO", "GAMEOVER", "VITORIA"] and evento.key == pygame.K_RETURN:
                    jogador, grupo_jogador, inimigos, tiros_jogador, tiros_inimigos, particulas, boss_grupo = iniciar_jogo()
                    fase = 1
                    pontuacao = 0
                    vel_inimigos = 2
                    criar_onda(fase, inimigos, boss_grupo)
                    estado = "JOGANDO"

        # Fundo Estrelado
        TELA.fill(PRETO)
        for estrela in estrelas:
            estrela[1] += estrela[2]
            if estrela[1] > ALTURA:
                estrela[1] = 0
                estrela[0] = random.randint(0, LARGURA)
            pygame.draw.rect(TELA, BRANCO, (estrela[0], estrela[1], estrela[2], estrela[2]))

        if estado == "INICIO":
            titulo = fonte_grande.render("DEFENSOR ESTELAR", True, AMARELO)
            sub = fonte.render("Desafio Python - CCM Elias Abrahão", True, CIANO)
            inst1 = fonte.render("Setas ou WASD: Mover | Espaço: Atirar", True, BRANCO)
            inst2 = fonte.render("Pressione ENTER para iniciar", True, VERDE)
            TELA.blit(titulo, titulo.get_rect(center=(LARGURA // 2, 250)))
            TELA.blit(sub, sub.get_rect(center=(LARGURA // 2, 300)))
            TELA.blit(inst1, inst1.get_rect(center=(LARGURA // 2, 380)))
            TELA.blit(inst2, inst2.get_rect(center=(LARGURA // 2, 440)))

        elif estado == "JOGANDO":
            teclas = pygame.key.get_pressed()
            if teclas[pygame.K_SPACE]:
                jogador.atirar(tiros_jogador)

            grupo_jogador.update()
            tiros_jogador.update()
            tiros_inimigos.update()
            particulas.update()

            bater_borda = False
            for inimigo in inimigos:
                inimigo.update(vel_inimigos)
                if inimigo.rect.right >= LARGURA - 10 or inimigo.rect.left <= 10:
                    bater_borda = True
                if random.random() < 0.002 * fase:
                    tiros_inimigos.add(Tiro(inimigo.rect.centerx, inimigo.rect.bottom, 5, VERMELHO))

            if bater_borda:
                for inimigo in inimigos:
                    inimigo.direcao *= -1
                    inimigo.rect.y += 15
                    if inimigo.rect.bottom >= jogador.rect.top:
                        estado = "GAMEOVER"

            if boss_grupo.sprite:
                boss_grupo.sprite.update(tiros_inimigos)

            # Colisões Tiros x Inimigos
            colisoes = pygame.sprite.groupcollide(inimigos, tiros_jogador, False, True)
            for inimigo, tiros in colisoes.items():
                inimigo.hp -= len(tiros)
                if inimigo.hp <= 0:
                    SOM_EXPLOSAO.play()
                    pontuacao += 100 * inimigo.tipo
                    for _ in range(12):
                        particulas.add(Particula(inimigo.rect.centerx, inimigo.rect.centery, VERDE))
                    inimigo.kill()

            # Colisões Tiros x Boss
            if boss_grupo.sprite:
                hits_boss = pygame.sprite.spritecollide(boss_grupo.sprite, tiros_jogador, True)
                for _ in hits_boss:
                    boss_grupo.sprite.hp -= 1
                    pontuacao += 50
                    particulas.add(Particula(boss_grupo.sprite.rect.centerx, boss_grupo.sprite.rect.bottom, LARANJA))
                    if boss_grupo.sprite.hp <= 0:
                        SOM_EXPLOSAO.play()
                        pontuacao += 2000
                        boss_grupo.empty()
                        estado = "VITORIA"

            # Colisões Tiros Inimigos x Jogador
            if pygame.sprite.spritecollide(jogador, tiros_inimigos, True):
                SOM_DANO.play()
                jogador.vidas -= 1
                jogador.tiro_duplo = False
                for _ in range(15):
                    particulas.add(Particula(jogador.rect.centerx, jogador.rect.centery, VERMELHO))
                if jogador.vidas <= 0:
                    estado = "GAMEOVER"

            # Próxima Fase
            if len(inimigos) == 0 and not boss_grupo.sprite and estado == "JOGANDO":
                fase += 1
                SOM_POWERUP.play()
                jogador.tiro_duplo = True
                vel_inimigos += 0.8
                criar_onda(fase, inimigos, boss_grupo)

            grupo_jogador.draw(TELA)
            inimigos.draw(TELA)
            boss_grupo.draw(TELA)
            tiros_jogador.draw(TELA)
            tiros_inimigos.draw(TELA)
            particulas.draw(TELA)

            # Barra de Vida do Boss
            if boss_grupo.sprite:
                b = boss_grupo.sprite
                pygame.draw.rect(TELA, VERMELHO, (150, 40, 300, 12))
                largura_hp = int(300 * (b.hp / b.hp_max))
                pygame.draw.rect(TELA, VERDE, (150, 40, largura_hp, 12))

            hud = fonte.render(f"PONTOS: {pontuacao}  |  VIDAS: {jogador.vidas}  |  FASE: {fase}", True, BRANCO)
            TELA.blit(hud, (15, 10))

        elif estado == "GAMEOVER":
            txt = fonte_grande.render("FIM DE JOGO!", True, VERMELHO)
            pts = fonte.render(f"Pontuação Final: {pontuacao}", True, AMARELO)
            ret = fonte.render("Pressione ENTER para jogar novamente", True, BRANCO)
            TELA.blit(txt, txt.get_rect(center=(LARGURA // 2, 300)))
            TELA.blit(pts, pts.get_rect(center=(LARGURA // 2, 360)))
            TELA.blit(ret, ret.get_rect(center=(LARGURA // 2, 420)))

        elif estado == "VITORIA":
            txt = fonte_grande.render("MISSÃO CUMPRIDA!", True, VERDE)
            pts = fonte.render(f"Você derrotou o Chefão! Pontos: {pontuacao}", True, AMARELO)
            ret = fonte.render("Pressione ENTER para jogar novamente", True, BRANCO)
            TELA.blit(txt, txt.get_rect(center=(LARGURA // 2, 300)))
            TELA.blit(pts, pts.get_rect(center=(LARGURA // 2, 360)))
            TELA.blit(ret, ret.get_rect(center=(LARGURA // 2, 420)))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()