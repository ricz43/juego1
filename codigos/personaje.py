import pygame

class Cubo(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((50, 50))  # Tamaño del cubo
        self.image.fill((0, 0, 255))  # Color azul para el cubo
        self.rect = self.image.get_rect(topleft=(x, y))
        self.velocidad_x = 0
        self.velocidad_salto = 0
        self.en_suelo = False

    def dibujar(self, superficie):
        superficie.blit(self.image, self.rect.topleft)
