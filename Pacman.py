import pygame
import random
import sys
import os

# Inicialização do Pygame
pygame.init()

# Cores
PRETO = (0, 0, 0)
AZUL = (0, 0, 255)
AMARELO = (255, 255, 0)
BRANCO = (255, 255, 255)
VERMELHO = (255, 0, 0)

# Configurações da tela
LARGURA = 800
ALTURA = 600
TAMANHO_CELULA = 40

# Configurações do jogo
FPS = 10

# Direções
CIMA = (0, -1)
BAIXO = (0, 1)
ESQUERDA = (-1, 0)
DIREITA = (1, 0)

class Labirinto:
    def __init__(self):
        self.largura = LARGURA // TAMANHO_CELULA
        self.altura = ALTURA // TAMANHO_CELULA
        self.grid = self.criar_labirinto()
        
    def criar_labirinto(self):
        # Cria um labirinto simples com paredes nas bordas e alguns obstáculos internos
        grid = []
        for y in range(self.altura):
            linha = []
            for x in range(self.largura):
                # Paredes nas bordas
                if x == 0 or y == 0 or x == self.largura - 1 or y == self.altura - 1:
                    linha.append(1)
                # Alguns obstáculos internos
                elif (x % 3 == 0 and y % 3 == 0) and (x < self.largura - 2 and y < self.altura - 2):
                    linha.append(1)
                else:
                    linha.append(0)
            grid.append(linha)
        return grid
    
    def desenhar(self, tela):
        for y in range(self.altura):
            for x in range(self.largura):
                if self.grid[y][x] == 1:
                    pygame.draw.rect(tela, AZUL, (x * TAMANHO_CELULA, y * TAMANHO_CELULA, TAMANHO_CELULA, TAMANHO_CELULA))

class Pacman:
    def __init__(self, labirinto):
        self.labirinto = labirinto
        self.x = 1
        self.y = 1
        self.direcao = DIREITA
        self.vidas = 3
        self.pontos = 0
        
        # --- Modificações para Sprites ---
        self.frame_atual = 0
        self.tamanho_pacman = TAMANHO_CELULA * 2
        self.sprites = self.carregar_sprites()
        
        # --- Novo: Modo power-up ---
        self.modo_poder = False
        self.tempo_poder = 0
        self.duracao_poder = 10 * FPS  # 10 segundos de power-up
        
    def carregar_sprites(self):
        """
        Carrega todas as imagens de animação do Pacman e as armazena em um dicionário.
        """
        # Encontra o diretório absoluto onde este script (pacman.py) está.
        script_dir = os.path.dirname(__file__) 

        sprites = {}
        # Mapeia as constantes de direção para os nomes dos arquivos
        direcoes_arquivos = {
            DIREITA: 'direita',
            ESQUERDA: 'esquerda', 
            CIMA: 'cima',
            BAIXO: 'baixo'
        }
        
        for direcao_const, prefixo_arquivo in direcoes_arquivos.items():
            lista_imagens = []
            for i in range(1, 5): # Itera de 1 a 4
                # Constrói o nome do arquivo: ex: "direita1.png"
                nome_arquivo = f'{prefixo_arquivo}{i}.png'
                
                # Cria o caminho completo: ex: "C:\...\Pacman\direita1.png"
                caminho = os.path.join(script_dir, nome_arquivo)

                try:
                    # Carrega a imagem
                    imagem = pygame.image.load(caminho).convert_alpha()
                    # Redimensiona a imagem para o tamanho personalizado (MAIOR)
                    imagem_escalada = pygame.transform.scale(imagem, (self.tamanho_pacman, self.tamanho_pacman))
                    lista_imagens.append(imagem_escalada)
                except pygame.error as e:
                    print(f"Erro ao carregar imagem: {caminho}") 
                    print(e)
                    sys.exit() 
            
            sprites[direcao_const] = lista_imagens
            
        return sprites

    def mover(self, direcao):
        novo_x = self.x + direcao[0]
        novo_y = self.y + direcao[1]
        
        # Verifica se o movimento é válido (não colide com parede)
        if 0 <= novo_x < self.labirinto.largura and 0 <= novo_y < self.labirinto.altura:
            if self.labirinto.grid[novo_y][novo_x] == 0:
                self.x = novo_x
                self.y = novo_y
                self.direcao = direcao
                return True
        return False

    def ativar_modo_poder(self):
        """Ativa o modo power-up por um tempo limitado"""
        self.modo_poder = True
        self.tempo_poder = self.duracao_poder

    def atualizar_modo_poder(self):
        """Atualiza o tempo do modo power-up"""
        if self.modo_poder:
            self.tempo_poder -= 1
            if self.tempo_poder <= 0:
                self.modo_poder = False
    
    def desenhar(self, tela):
        # --- Método de desenho totalmente modificado ---
        
        # 1. Seleciona a lista de imagens com base na direção atual
        lista_frames_direcao = self.sprites[self.direcao]
        
        # 2. Seleciona a imagem específica da animação usando o frame atual
        imagem_atual = lista_frames_direcao[self.frame_atual]
        
        # 3. Se estiver em modo power-up, muda a cor para azul
        if self.modo_poder:
            # Cria uma cópia da imagem com cor azul
            imagem_poder = imagem_atual.copy()
            imagem_poder.fill((255, 255, 0), special_flags=pygame.BLEND_RGB_MULT)
            imagem_atual = imagem_poder
        
        # 4. Calcula a posição centralizada em pixels
        # Ajusta a posição para centralizar a imagem maior
        offset = (TAMANHO_CELULA - self.tamanho_pacman) // 2
        pos_x = self.x * TAMANHO_CELULA + offset
        pos_y = self.y * TAMANHO_CELULA + offset
        
        # 5. Desenha a imagem (sprite) na tela
        tela.blit(imagem_atual, (pos_x, pos_y))
        
        # 6. Atualiza o contador de frames para a próxima vez que desenhar
        self.frame_atual = (self.frame_atual + 1) % 4

class Fantasma:
    def __init__(self, labirinto, x, y):
        self.labirinto = labirinto
        self.x = x
        self.y = y
        self.direcao = random.choice([CIMA, BAIXO, ESQUERDA, DIREITA])
        self.tamanho_fabio = TAMANHO_CELULA * 3
        self.imagem_fabio = self.carregar_imagem_fabio()
        self.contador_movimento = 0
        self.velocidade = 3
        self.vulneravel = False  # Novo: se pode ser comido
        
    def carregar_imagem_fabio(self):
        """Carrega e redimensiona a imagem do Fabio"""
        script_dir = os.path.dirname(__file__)
        caminho_fabio = os.path.join(script_dir, 'fabio.png')
        
        try:
            imagem = pygame.image.load(caminho_fabio).convert_alpha()
            # Redimensiona a imagem para 3 vezes o tamanho da célula
            imagem_redimensionada = pygame.transform.scale(imagem, (self.tamanho_fabio, self.tamanho_fabio))
            return imagem_redimensionada
        except pygame.error as e:
            print(f"Erro ao carregar imagem do Fabio: {caminho_fabio}")
            print(e)
            # Fallback caso a imagem não seja encontrada
            superficie = pygame.Surface((self.tamanho_fabio, self.tamanho_fabio), pygame.SRCALPHA)
            pygame.draw.rect(superficie, (255, 0, 0), (0, 0, self.tamanho_fabio, self.tamanho_fabio))
            return superficie

    def tornar_vulneravel(self):
        """Torna o fantasma vulnerável (pode ser comido)"""
        self.vulneravel = True

    def tornar_invulneravel(self):
        """Torna o fantasma invulnerável novamente"""
        self.vulneravel = False
    
    def mover(self):
        # Só move quando o contador atingir a velocidade definida
        self.contador_movimento += 1
        if self.contador_movimento < self.velocidade:
            return
            
        self.contador_movimento = 0  # Reseta o contador
        
        # Movimento aleatório dos fantasmas
        direcoes = [CIMA, BAIXO, ESQUERDA, DIREITA]
        random.shuffle(direcoes)
        
        for direcao in direcoes:
            novo_x = self.x + direcao[0]
            novo_y = self.y + direcao[1]
            
            if 0 <= novo_x < self.labirinto.largura and 0 <= novo_y < self.labirinto.altura:
                if self.labirinto.grid[novo_y][novo_x] == 0:
                    self.x = novo_x
                    self.y = novo_y
                    self.direcao = direcao
                    break
    
    def desenhar(self, tela):
        # Desenha o Fabio na posição correta (centralizado)
        offset = (TAMANHO_CELULA - self.tamanho_fabio) // 2
        pos_x = self.x * TAMANHO_CELULA + offset
        pos_y = self.y * TAMANHO_CELULA + offset
        
        # Se estiver vulnerável, desenha com cor diferente
        if self.vulneravel:
            imagem_vulneravel = self.imagem_fabio.copy()
            imagem_vulneravel.fill((100, 100, 255), special_flags=pygame.BLEND_RGB_MULT)
            tela.blit(imagem_vulneravel, (pos_x, pos_y))
        else:
            tela.blit(self.imagem_fabio, (pos_x, pos_y))

class Comida:
    def __init__(self, labirinto):
        self.labirinto = labirinto
        self.posicoes = self.gerar_comida()
        self.cocos_posicoes = self.gerar_cocos()  # Novos cocos
        self.imagem_banana = self.carregar_imagem_banana()
        self.imagem_coco = self.carregar_imagem_coco()  # Nova imagem do coco
        
    def carregar_imagem_banana(self):
        """Carrega e redimensiona a imagem da banana"""
        script_dir = os.path.dirname(__file__)
        caminho_banana = os.path.join(script_dir, 'banana.png')
        
        try:
            imagem = pygame.image.load(caminho_banana).convert_alpha()
            tamanho_banana = TAMANHO_CELULA // 2
            imagem_redimensionada = pygame.transform.scale(imagem, (tamanho_banana, tamanho_banana))
            return imagem_redimensionada
        except pygame.error as e:
            print(f"Erro ao carregar imagem da banana: {caminho_banana}")
            print(e)
            superficie = pygame.Surface((20, 20), pygame.SRCALPHA)
            pygame.draw.ellipse(superficie, (255, 255, 0), (0, 0, 20, 10))
            pygame.draw.ellipse(superficie, (139, 69, 19), (18, 2, 4, 6))
            return superficie

    def carregar_imagem_coco(self):
        """Carrega e redimensiona a imagem do coco"""
        script_dir = os.path.dirname(__file__)
        caminho_coco = os.path.join(script_dir, 'coco.png')
        
        try:
            imagem = pygame.image.load(caminho_coco).convert_alpha()
            # Coco é maior que a banana
            tamanho_coco = TAMANHO_CELULA
            imagem_redimensionada = pygame.transform.scale(imagem, (tamanho_coco, tamanho_coco))
            return imagem_redimensionada
        except pygame.error as e:
            print(f"Erro ao carregar imagem do coco: {caminho_coco}")
            print(e)
            # Fallback para coco
            superficie = pygame.Surface((TAMANHO_CELULA, TAMANHO_CELULA), pygame.SRCALPHA)
            pygame.draw.circle(superficie, (255, 165, 0), (TAMANHO_CELULA//2, TAMANHO_CELULA//2), TAMANHO_CELULA//2)
            return superficie
    
    def gerar_comida(self):
        posicoes = []
        for y in range(1, self.labirinto.altura - 1):
            for x in range(1, self.labirinto.largura - 1):
                if self.labirinto.grid[y][x] == 0:
                    posicoes.append((x, y))
        return posicoes

    def gerar_cocos(self):
        """Gera posições para os cocos (menos frequentes)"""
        cocos = []
        # Adiciona alguns cocos em posições específicas
        posicoes_potenciais = [(5, 5), (5, 15), (15, 5), (15, 15), (10, 10)]
        for x, y in posicoes_potenciais:
            if (x, y) in self.posicoes:  # Só coloca coco onde tem comida normal
                cocos.append((x, y))
                # Remove a banana dessa posição para não ter sobreposição
                if (x, y) in self.posicoes:
                    self.posicoes.remove((x, y))
        return cocos
    
    def desenhar(self, tela):
        # Desenha as bananas
        for x, y in self.posicoes:
            centro_x = x * TAMANHO_CELULA + TAMANHO_CELULA // 2 - self.imagem_banana.get_width() // 2
            centro_y = y * TAMANHO_CELULA + TAMANHO_CELULA // 2 - self.imagem_banana.get_height() // 2
            tela.blit(self.imagem_banana, (centro_x, centro_y))
        
        # Desenha os cocos
        for x, y in self.cocos_posicoes:
            centro_x = x * TAMANHO_CELULA + TAMANHO_CELULA // 2 - self.imagem_coco.get_width() // 2
            centro_y = y * TAMANHO_CELULA + TAMANHO_CELULA // 2 - self.imagem_coco.get_height() // 2
            tela.blit(self.imagem_coco, (centro_x, centro_y))

class Jogo:
    def __init__(self):
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption("Pacman")
        self.relogio = pygame.time.Clock()
        self.labirinto = Labirinto()
        self.pacman = Pacman(self.labirinto)
        self.fantasmas = [
            Fantasma(self.labirinto, 5, 5),
            Fantasma(self.labirinto, 10, 5),
            Fantasma(self.labirinto, 15, 5),
            Fantasma(self.labirinto, 20, 5)
        ]
        self.comida = Comida(self.labirinto)
        self.fonte = pygame.font.SysFont(None, 36)
        self.fonte_grande = pygame.font.SysFont(None, 72)  # Nova fonte para mensagem grande
        self.jogo_ativo = True
        self.mensagem_bananudo = False  # Nova: controla se mostra a mensagem
        self.tempo_mensagem = 0  # Nova: tempo que a mensagem fica na tela
        
    def processar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_UP:
                    self.pacman.mover(CIMA)
                elif evento.key == pygame.K_DOWN:
                    self.pacman.mover(BAIXO)
                elif evento.key == pygame.K_LEFT:
                    self.pacman.mover(ESQUERDA)
                elif evento.key == pygame.K_RIGHT:
                    self.pacman.mover(DIREITA)
                elif evento.key == pygame.K_r and not self.jogo_ativo:
                    self.reiniciar_jogo()
        
        return True
    
    def atualizar(self):
        if not self.jogo_ativo:
            return
            
        # Atualiza modo power-up do Pacman
        self.pacman.atualizar_modo_poder()
        
        # Atualiza tempo da mensagem (NOVO)
        if self.mensagem_bananudo:
            self.tempo_mensagem -= 1
            if self.tempo_mensagem <= 0:
                self.mensagem_bananudo = False
            
        # Movimenta os fantasmas
        for fantasma in self.fantasmas:
            fantasma.mover()
            
        # Verifica colisão com fantasmas
        for fantasma in self.fantasmas:
            if self.pacman.x == fantasma.x and self.pacman.y == fantasma.y:
                if self.pacman.modo_poder and fantasma.vulneravel:
                    # Pacman come o fantasma
                    fantasma.x = 10  # Reposiciona o fantasma
                    fantasma.y = 10
                    fantasma.tornar_invulneravel()
                    self.pacman.pontos += 100  # Pontos extras por comer fantasma
                elif not self.pacman.modo_poder:
                    # Fantasma pega o Pacman
                    self.pacman.vidas -= 1
                    if self.pacman.vidas <= 0:
                        self.jogo_ativo = False
                    else:
                        # Reposiciona o Pacman
                        self.pacman.x = 1
                        self.pacman.y = 1
        
        # Verifica se comeu comida normal
        if (self.pacman.x, self.pacman.y) in self.comida.posicoes:
            self.comida.posicoes.remove((self.pacman.x, self.pacman.y))
            self.pacman.pontos += 10
            
        # Verifica se comeu coco (NOVO)
        if (self.pacman.x, self.pacman.y) in self.comida.cocos_posicoes:
            self.comida.cocos_posicoes.remove((self.pacman.x, self.pacman.y))
            self.pacman.pontos += 50  # Mais pontos pelo coco
            self.pacman.ativar_modo_poder()
            # Torna todos os fantasmas vulneráveis
            for fantasma in self.fantasmas:
                fantasma.tornar_vulneravel()
            # MOSTRA MENSAGEM BANANUDO (NOVO)
            self.mensagem_bananudo = True
            self.tempo_mensagem = 3 * FPS  # 3 segundos
            
        # Verifica se ganhou o jogo
        if len(self.comida.posicoes) == 0 and len(self.comida.cocos_posicoes) == 0:
            self.jogo_ativo = False
    
    def desenhar(self):
        self.tela.fill(PRETO)
        
        # Desenha elementos do jogo
        self.labirinto.desenhar(self.tela)
        self.comida.desenhar(self.tela)
        self.pacman.desenhar(self.tela)
        for fantasma in self.fantasmas:
            fantasma.desenhar(self.tela)
        
        # Desenha informações do jogo
        texto_pontos = self.fonte.render(f"Pontos: {self.pacman.pontos}", True, BRANCO)
        texto_vidas = self.fonte.render(f"Vidas: {self.pacman.vidas}", True, BRANCO)
        self.tela.blit(texto_pontos, (10, 10))
        self.tela.blit(texto_vidas, (LARGURA - 120, 10))
        
        # Desenha mensagem BANANUDO (NOVO)
        if self.mensagem_bananudo:
            texto_bananudo = self.fonte_grande.render("VOCÊ ESTÁ BANANUDO!", True, AMARELO)
            texto_rect = texto_bananudo.get_rect(center=(LARGURA // 2, ALTURA // 4))
            # Adiciona contorno preto para melhor visibilidade
            contorno = self.fonte_grande.render("VOCÊ ESTÁ BANANUDO!", True, PRETO)
            for offset in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
                self.tela.blit(contorno, (texto_rect.x + offset[0], texto_rect.y + offset[1]))
            self.tela.blit(texto_bananudo, texto_rect)
        
        # Mensagem de fim de jogo
        if not self.jogo_ativo:
            if self.pacman.vidas <= 0:
                mensagem = "Game Over! Pressione R para reiniciar"
            else:
                mensagem = "Você venceu! Pressione R para reiniciar"
                
            texto_fim = self.fonte.render(mensagem, True, BRANCO)
            texto_rect = texto_fim.get_rect(center=(LARGURA // 2, ALTURA // 2))
            self.tela.blit(texto_fim, texto_rect)
        
        pygame.display.flip()
    
    def reiniciar_jogo(self):
        self.labirinto = Labirinto()
        self.pacman = Pacman(self.labirinto)
        self.fantasmas = [
            Fantasma(self.labirinto, 5, 5),
            Fantasma(self.labirinto, 10, 5),
            Fantasma(self.labirinto, 15, 5),
            Fantasma(self.labirinto, 20, 5)
        ]
        self.comida = Comida(self.labirinto)
        self.jogo_ativo = True
        self.mensagem_bananudo = False  # Reseta a mensagem
    
    def executar(self):
        executando = True
        while executando:
            executando = self.processar_eventos()
            self.atualizar()
            self.desenhar()
            self.relogio.tick(FPS)
        
        pygame.quit()
        sys.exit()

# Executa o jogo
if __name__ == "__main__":
    jogo = Jogo()
    jogo.executar()