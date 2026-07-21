import pygame
from pygame.sprite import Sprite

class Bomb(Sprite):
    def __init__(self, ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        
        self.color = (255, 100, 0)
        self.radius = 160
        
        self.rect = pygame.Rect(0, 0, 20, 20)
        self.rect.centerx = ai_game.ship.rect.centerx
        self.rect.bottom = ai_game.ship.rect.top
        
        self.y = float(self.rect.y)
        self.x = float(self.rect.x)
        
        self.exploded = False
        self.explosion_timer = 0

    def update(self):
        if not self.exploded:
            self.y -= self.settings.bomb_speed
            self.rect.y = self.y
            
            if self.rect.bottom <= 0:
                self.exploded = True
                self.explosion_timer = pygame.time.get_ticks()
        else:
            if pygame.time.get_ticks() - self.explosion_timer > 200:
                self.kill()

    def draw_bomb(self):
        if not self.exploded:
            pygame.draw.circle(self.screen, self.color, 
                (int(self.rect.centerx), int(self.rect.centery)), 10)
            pygame.draw.circle(self.screen, (255, 200, 100), 
                (int(self.rect.centerx), int(self.rect.centery)), 5)
        else:
            explosion_radius = 80
            pygame.draw.circle(self.screen, (255, 0, 0), 
                (int(self.rect.centerx), int(self.rect.centery)), explosion_radius, 3)
            pygame.draw.circle(self.screen, (255, 100, 0), 
                (int(self.rect.centerx), int(self.rect.centery)), int(explosion_radius * 0.7), 3)
            pygame.draw.circle(self.screen, (255, 200, 0), 
                (int(self.rect.centerx), int(self.rect.centery)), int(explosion_radius * 0.4), 3)