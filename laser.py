import pygame
from pygame.sprite import Sprite

class Laser(Sprite):
    def __init__(self, ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.image = None
        
        try:
            self.image = pygame.image.load('images/shipx.png').convert_alpha()
            self.image = pygame.transform.scale(self.image, 
                (self.settings.laser_width, self.settings.laser_height))
            self.rect = self.image.get_rect()
        except pygame.error:
            self.color = self.settings.laser_color
            self.rect = pygame.Rect(0, 0, self.settings.laser_width, self.settings.laser_height)
        
        self.rect.centerx = ai_game.ship.rect.centerx
        self.rect.top = ai_game.ship.rect.top
        
        self.y = float(self.rect.y)

    def update(self):
        self.y -= self.settings.laser_speed
        self.rect.y = self.y

    def draw_laser(self):
        if self.image:
            self.screen.blit(self.image, self.rect)
        else:
            pygame.draw.rect(self.screen, self.color, self.rect)