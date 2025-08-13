import pygame
from pygame.locals import *
import sys
import numpy as np
import cv2
import time





# Configuración de la pantalla
ALTO, ANCHO = 700, 1000
VENTANA = pygame.display.set_mode([ANCHO, ALTO])

# Variables de juego
GRAVEDAD = 0.5
FUERZA_SALTO = 10
SUELO_Y = 600  # Coordenada Y del suelo
VELOCIDAD_MOVIMIENTO = 5  # Velocidad de movimiento horizontal del cubo

# Variables para el mapa
MAPA_ACTUAL = 1

# Función para dibujar una carita en la superficie
def dibujar_carita(superficie):
    pygame.draw.circle(superficie, (255, 255, 255), (25, 25), 20)  # Cara blanca
    pygame.draw.circle(superficie, (0, 0, 0), (15, 15), 5)  # Ojo izquierdo
    pygame.draw.circle(superficie, (0, 0, 0), (35, 15), 5)  # Ojo derecho
    pygame.draw.arc(superficie, (0, 0, 0), (15, 20, 20, 10), 0, 3.14, 2)  # Boca

# Clase para el cubo
class Cubo(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((50, 50))
        self.image.fill((250, 250, 250))  # Color naranja
        dibujar_carita(self.image)  # Agregar la carita al cubo
        self.rect = self.image.get_rect(topleft=(x, y))
        self.velocidad_x = 0
        self.velocidad_salto = 0
        self.en_suelo = False
        self.saltos_restantes = 2  # Número de saltos permitidos (doble salto)

    def actualizar(self):
        global MAPA_ACTUAL  # Asegúrate de declarar la variable global
        self.velocidad_salto += GRAVEDAD
        self.rect.y += self.velocidad_salto

        # Verificar colisión con el suelo
        if MAPA_ACTUAL == 1 and self.rect.bottom > SUELO_Y:
            self.rect.bottom = SUELO_Y
            self.velocidad_salto = 0
            self.en_suelo = True
            self.saltos_restantes = 2  # Restablecer saltos al tocar el suelo

        self.rect.x += self.velocidad_x

        # Rebote en los bordes
        if self.rect.left < 0:  # Pared izquierda
            self.rect.left = 0
        elif self.rect.right > ANCHO:  # Pared derecha
            self.rect.right = ANCHO

        # Si el cubo cae fuera de la pantalla en el mapa 2, regresa al mapa 1
        if MAPA_ACTUAL == 2 and self.rect.bottom > ALTO:
            MAPA_ACTUAL = 1
            cargar_mapa(MAPA_ACTUAL)
            self.rect.topleft = (self.rect.x,100)  # Reiniciar la posición del cubo
        if MAPA_ACTUAL == 3 and self.rect.bottom > ALTO:
            MAPA_ACTUAL = 2
            cargar_mapa(MAPA_ACTUAL)
            self.rect.topleft = (self.rect.x,100) 
        print(f"Posición X: {self.rect.x}, Posición Y: {self.rect.y}, Velocidad Salto: {self.velocidad_salto}, En Suelo: {self.en_suelo}")

    def saltar(self):
        if self.en_suelo or self.saltos_restantes > 0:
            self.velocidad_salto = -FUERZA_SALTO
            self.en_suelo = False
            self.saltos_restantes -= 1  # Reducir el número de saltos restantes

    def mover_derecha(self):
        self.velocidad_x = VELOCIDAD_MOVIMIENTO

    def mover_izquierda(self):
        self.velocidad_x = -VELOCIDAD_MOVIMIENTO

    def detener(self):
        self.velocidad_x = 0

# Clase para las plataformas
class Plataforma(pygame.sprite.Sprite):
    def __init__(self, x, y, ancho, alto, velocidad=0, color=(0, 255, 255, 128)):  # Celeste transparente
        super().__init__()
        self.image = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        self.image.fill(color)  # Color de la plataforma
        self.rect = self.image.get_rect(topleft=(x, y))
        self.velocidad = velocidad
        self.direccion = 1  # 1 para moverse a la derecha, -1 para moverse a la izquierda

    def actualizar(self):
        if self.velocidad != 0:
            self.rect.x += self.velocidad * self.direccion

            # Rebote en los bordes
            if self.rect.left < 0:  # Pared izquierda
                self.rect.left = 0
                self.direccion = 1
            elif self.rect.right > ANCHO:  # Pared derecha
                self.rect.right = ANCHO
                self.direccion = -1

# Clase para la puerta
class Puerta(pygame.sprite.Sprite):
    def __init__(self, x, y, ancho, alto, color=(173, 216, 230)):  # Color por defecto azul claro
        super().__init__()
        self.image = pygame.Surface((ancho, alto))
        self.image.fill(color)  # Color de la puerta
        self.rect = self.image.get_rect(topleft=(x, y))

    def transportar(self, cubo):
        return self.rect.colliderect(cubo.rect)

# Crear plataformas para el mapa 1
# def __init__(self, x, y, ancho, alto, velocidad=0, color=(0, 255, 255, 128)):  # Celeste transparente
   
def crear_plataformas_mapa_1():
    plataformas = pygame.sprite.Group()
      
    plataformas.add(Plataforma(350, 350,250, 20, 2))  # Plataforma móvil
    plataformas.add(Plataforma(700, 200, 200, 20, 2))  # Plataforma móvil
    plataformas.add(Plataforma(600, 500, 200, 20, 2))  # Plataforma móvil
    plataformas.add(Plataforma(0, 0, ANCHO, 20))  # Plataforma inmóvil en la parte superior
    return plataformas

# Crear plataformas para el mapa 2
def crear_plataformas_mapa_2():
    plataformas = pygame.sprite.Group()
    plataformas.add(Plataforma(5, 600, 300, 20, 1))
    plataformas.add(Plataforma(450, 450,  150, 20,2, color=(255, 0, 0)))  # Plataforma roja
    plataformas.add(Plataforma(800, 300, 130, 20,2, color=(255, 0, 0)))  # Plataforma roja
    
    plataformas.add(Plataforma(0, 0, ANCHO, 20))  # Plataforma inmóvil en la parte superior
    plataformas.add(Plataforma(650, 180, 100, 20,2, color=(255, 0, 0)))  
    
    return plataformas
def crear_plataformas_mapa_3():
    plataformas = pygame.sprite.Group()
    plataformas.add(Plataforma(5, 600, 300, 20, 1))  # Plataforma móvil
    plataformas.add(Plataforma(300, 460, 400, 20,1))  # Plataforma móvil
    plataformas.add(Plataforma(400, 340, 430, 20,1))  # Plataforma móvil
    plataformas.add(Plataforma(500, 230, 430, 20, 1))
    plataformas.add(Plataforma(700, 100, 430, 20, 1))
    plataformas.add(Plataforma(0, 0, ANCHO, 20))  # Plataforma inmóvil en la parte superior
    return plataformas
def crear_plataformas_mapa_4():
    plataformas = pygame.sprite.Group()
    plataformas.add(Plataforma(5, 1000, 300, 20, 1))  # Plataforma móvil
  
    return plataformas


# Función para cargar el mapa según el valor de MAPA_ACTUAL
def cargar_mapa(mapa):
    global plataformas
    global background
    global MAPA_ACTUAL  # Declarar MAPA_ACTUAL como global
    MAPA_ACTUAL = mapa  # Asegúrate de actualizar MAPA_ACTUAL aquí
    if mapa == 1:
        plataformas = crear_plataformas_mapa_1()
        background = pygame.image.load("C:/Users/santi/juego1/codigos/imagenes/background.jpg").convert()
    elif mapa == 2:
        plataformas = crear_plataformas_mapa_2()
        background = pygame.image.load("C:/Users/santi/juego1/codigos/imagenes/background2.jpg").convert()
    elif mapa == 3:
        plataformas = crear_plataformas_mapa_3()
        background = pygame.image.load("C:/Users/santi/juego1/codigos/imagenes/background3.jpg").convert()
    elif mapa == 4:
        plataformas = crear_plataformas_mapa_4()
        
    background = pygame.transform.smoothscale(background, (ANCHO, ALTO))

# Inicialización de Pygame
pygame.init()
clock = pygame.time.Clock()

# Crear el cubo y cargar el primer mapa
cubo = Cubo(10, 550)
cargar_mapa(1)
#crear sonido screamer
pygame.mixer.init()
sound = pygame.mixer.Sound("C:/Users/santi/juego1/codigos/sonidos/Gritos-de-terror-mujer-_efectos-de-sonido_.ogg")

#crear video background4



# Ruta del video
video_path = 'C:/Users/santi/juego1/codigos/videos/background44.mp4'

# Cargar el video
cap = cv2.VideoCapture(video_path)
# Verificar si el video se abrió correctamente
if not cap.isOpened():
    print("Error al abrir el video")
    exit()

# Obtener la tasa de frames por segundo (FPS) del video
fps = cap.get(cv2.CAP_PROP_FPS)

# Calcular el número de frames que representan 1 segundo
frames_a_saltar = int(fps * 0.80)  # 1 segundo

# Mover el cursor al frame adecuado
cap.set(cv2.CAP_PROP_POS_FRAMES, frames_a_saltar)



# Crear la puerta con color azul claro
puerta = Puerta(ANCHO // 2 - 25, 20, 50, 20, color=(173, 216, 230))  # Color azul claro

# Crear la plataforma móvil para el mapa 2
plataforma_movil = Plataforma(100, 100, 150, 20, color=(255, 0, 0))  # Plataforma roja
plataforma_movil.velocidad = 2

# Bucle principal del juego
while True:
    for evento in pygame.event.get():
        if evento.type == QUIT:
            pygame.quit()
            sys.exit()
            # Liberar los recursos
            cap.release()
            cv2.destroyAllWindows()
        if evento.type == KEYDOWN:
            if evento.key == K_UP:
                cubo.saltar()
            if evento.key == K_RIGHT:
                cubo.mover_derecha()
            if evento.key == K_LEFT:
                cubo.mover_izquierda()
        if evento.type == KEYUP:
            if evento.key == K_RIGHT or evento.key == K_LEFT:
                cubo.detener()

    # Actualizar el cubo
    cubo.actualizar()

    # Actualizar las plataformas
    for plataforma in plataformas:
        plataforma.actualizar()

    # Actualizar la plataforma móvil en el mapa 2
    if MAPA_ACTUAL == 2:
        plataforma_movil.actualizar()

    # Comprobar colisiones con plataformas
    colisiones = pygame.sprite.spritecollide(cubo, plataformas, False)
    if colisiones:
        for plataforma in colisiones:
            if cubo.velocidad_salto > 0:  # Caída
                cubo.rect.bottom = plataforma.rect.top
                cubo.velocidad_salto = 0
                cubo.en_suelo = True
                cubo.saltos_restantes = 2  
            elif cubo.velocidad_salto < 0:  # Salto
                cubo.rect.top = plataforma.rect.bottom
                cubo.velocidad_salto = 0
                cubo.en_suelo = False  # Asegurarse de que el cubo no esté en el suelo

    # Comprobar colisiones con la puerta
    if puerta.transportar(cubo):
        if MAPA_ACTUAL == 1:
            MAPA_ACTUAL = 2
            cargar_mapa(MAPA_ACTUAL)
            cubo.rect.topleft = (10, 550)  # Reiniciar la posición del cubo
        elif MAPA_ACTUAL == 2:
            MAPA_ACTUAL = 3
            cargar_mapa(MAPA_ACTUAL)
            cubo.rect.topleft = (10, 550)  # Reiniciar la posición del cubo
        elif MAPA_ACTUAL == 3:
            MAPA_ACTUAL = 4
            cubo.rect.topleft = (10, 1000)
            cargar_mapa(MAPA_ACTUAL)
            # Reproducir el video frame por frame
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    print("Fin del video")
                    break

                # Mostrar el frame
                frame_redimensionado = cv2.resize(frame, (ANCHO, ALTO))
                sound.play()
                cv2.imshow('Video', frame_redimensionado)
                # Salir del bucle al presionar la tecla 'q'
                if cv2.waitKey(25) & 0xFF == ord('q'):
                    break
            while True:
                background = pygame.image.load("C:/Users/santi/juego1/codigos/imagenes/background4.jpg")
                sound.play()
            
            

            
            
        
        
        
    # Limpiar la pantalla y dibujar el fondo
    VENTANA.blit(background, (0, 0))

    # Dibujar las plataformas y la puerta
    plataformas.draw(VENTANA)
    if MAPA_ACTUAL!=4:
        VENTANA.blit(puerta.image, puerta.rect.topleft)

    # Dibujar el cubo
    VENTANA.blit(cubo.image, cubo.rect.topleft)

    # Actualizar la pantalla
    pygame.display.flip()
    clock.tick(60)
