# Auteur : Hamza
"""Boucle principale et états du jeu."""

from enum import Enum, auto

import pygame
import math 

from blackout import config

from blackout.ai.states import ChaseState, PatrolState  # état où le monstre court après le joueur (Noham)
from blackout.engine.sprites import Sprite, image_fusible, image_monstre, render_sprites
from blackout.entities.monster import Monster  # classe du monstre : position, vitesse, état, chemin (Noham)
from blackout.entities.player import Player #classe du joueur
from blackout.engine.raycaster import render_walls

from blackout.ui.menus import draw_menu 
from blackout.ui.hud import draw_hud
from blackout.ui.minimap import draw_minimap #fonction qui dessine la carte 
from blackout.world.level import Level 

DEFEAT_DISTANCE = 0.5
NB_ETAGES = 3 
NB_FUSIBLES = 3 


class GameState(Enum):
    MENU = auto()
    PLAYING = auto()
    VICTORY = auto()
    DEFEAT = auto()


class Game:
    """Crée la fenêtre et fait tourner le jeu."""

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(config.TITLE)
        self.window = pygame.display.set_mode((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
        self.frame = pygame.Surface((config.RENDER_WIDTH, config.RENDER_HEIGHT))
        self.clock = pygame.time.Clock()
        self.state = GameState.PLAYING
        self.running = True
        self.image_monstre = image_monstre()
        self.image_fusible = image_fusible()
        
        self.start_level(1); 
    

    def start_level(self, numero: int) -> None: 
        self.numero = numero 
        self.level = Level.create(numero)
        self.maze = self.level.maze
        self.fuses = 0

        start_x, start_y = self.level.start 
        self.player = Player(start_x + 0.5, start_y + 0.5)

        monster_x, monster_y = self.level.monster_start 
        self.monster = Monster(monster_x + 0.5, monster_y + 0.5, PatrolState())



    def run(self) -> None:
        """Répète entrées, logique et affichage jusqu'à la fermeture."""
        while self.running:
            dt = self.clock.tick(config.FPS) / 1000
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()

    def handle_events(self) -> None:
        """Traite la fermeture de la fenêtre et la touche Échap."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: 
                    self.running = False
                elif event.key == pygame.K_RETURN and self.state in (GameState.VICTORY, GameState.DEFEAT):
                    self.start_level(1) 
                    self.state = GameState.PLAYING




    def update(self, dt: float) -> None:
        """Avance la logique du jeu de dt secondes."""

        if self.state != GameState.PLAYING: 
            return 

        keys = pygame.key.get_pressed() # on recupere les touches du clavier


        if keys[pygame.K_z] or keys[pygame.K_UP]: #si Z ou flecheHAUT enfoncée
            self.player.move(config.PLAYER_SPEED * dt, self.maze)  # avancer avec vitesse x temps ecoulé ( dt ) 

        if keys[pygame.K_s] or keys[pygame.K_DOWN]: #si S ou fleche du bas enfoncée 
            self.player.move(-config.PLAYER_SPEED * dt, self.maze) # on recule donc distance negative 

        if keys[pygame.K_q] or keys[pygame.K_LEFT]: # si q ou fleche gauche enfoncé 
            self.player.turn(-config.PLAYER_TURN_SPEED * dt)  #tourner vers la gauche 

        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:    #si d ou fleche droite enfoncée
            self.player.turn(config.PLAYER_TURN_SPEED * dt)   # tourner vers la droite

        # le monstre bouge après le joueur, pour viser sa position de cette image (Noham)
        self.monster.update(self.player, self.maze, dt)

        #case actuelle du joueur
        case = (int(self.player.x), int(self.player.y))

        # ramasser un fusible
        if case in self.level.items:
            del self.level.items[case]
            self.fuses += 1

        # sortie : possible seulement avec les 3 fusibles
        if self.fuses == NB_FUSIBLES and case == tuple(self.level.exit):
            if self.numero >= NB_ETAGES:
                self.state = GameState.VICTORY
            else:
                self.start_level(self.numero + 1)
            return

        # défaite si le monstre est à moins de 0,5 case du joueur
        distance = math.hypot(self.monster.x - self.player.x, self.monster.y - self.player.y)
        if distance < DEFEAT_DISTANCE:
            self.state = GameState.DEFEAT


    def draw(self) -> None:
        """Dessine l'image basse résolution, puis l'agrandit dans la fenêtre."""
        self.frame.fill((0, 0, 0))

        if self.state == GameState.VICTORY: 
            draw_menu(self.frame, "VICTOIRE", ["Appuie sur Entrée pour rejouer"])
        elif self.state == GameState.DEFEAT: 
            draw_menu(self.frame, "DEFAITE", ["Appuie sur Entrée pour rejouer"])
        else: 
            depth = render_walls(self.frame, self.maze, self.player)
            sprites = [Sprite(x + 0.5, y + 0.5, self.image_fusible, 0.3) for (x, y) in self.level.items]
            sprites.append(Sprite(self.monster.x, self.monster.y, self.image_monstre, 0.9))
            render_sprites(self.frame, sprites, self.player, depth)
            draw_minimap(self.frame, self.maze, self.player, self.monster)
            draw_hud(self.frame, self.fuses, NB_FUSIBLES, self.numero)

        pygame.transform.scale(self.frame, self.window.get_size(), self.window)
        pygame.display.flip()
