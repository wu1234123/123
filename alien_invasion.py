import sys
from time import sleep
import pygame
from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from ship import Ship
from bullet import  Bullet
from laser import Laser
from bomb import Bomb
from alien import Alien
from button import Button


class AlienInvasion:

    def __init__(self):
        pygame.init()
        self.clock=pygame.time.Clock()

        self.settings=Settings()

        self.screen = pygame.display.set_mode((0,0),pygame.FULLSCREEN)
        self.settings.screen_width = self.screen.get_width()
        self.settings.screen_height = self.screen.get_height()
        self.settings.laser_height = self.settings.screen_height

        pygame.display.set_caption("Alien Invasion")
        
        pygame.mixer.init()
        self._load_sounds()

        self.stats=GameStats(self)
        self.sb = Scoreboard(self)
        self.ship=Ship(self)

        self.bullets=pygame.sprite.Group()
        self.lasers=pygame.sprite.Group()
        self.bombs=pygame.sprite.Group()
        self.aliens=pygame.sprite.Group()

        self._create_fleet()

        self.bg_color = (230,230,230)
        self.game_active=False
        self.ship_flying=False
        self.play_button=Button(self,"play")


    def _load_sounds(self):
        try:
            self.explosion_sound = pygame.mixer.Sound('sounds/boom.mp3')
            self.explosion_sound.set_volume(0.3)
        except (pygame.error, FileNotFoundError):
            self.explosion_sound = None
        
        try:
            self.ship_fly_sound = pygame.mixer.Sound('sounds/shiprun.mp3')
            self.ship_fly_sound.set_volume(0.8)
        except (pygame.error, FileNotFoundError):
            self.ship_fly_sound = None
        
        try:
            self.laser_sound = pygame.mixer.Sound('sounds/shipx.mp3')
            self.laser_sound.set_volume(0.5)
        except (pygame.error, FileNotFoundError):
            self.laser_sound = None

    def _update_bullets(self):
        self.bullets.update()

        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        self._check_bullet_alien_collisions()
        
    def _update_lasers(self):
        self.lasers.update()
        
        for laser in self.lasers.copy():
            if laser.rect.bottom <= 0:
                self.lasers.remove(laser)
        
        self._check_laser_alien_collisions()

    def _check_bullet_alien_collisions(self):
        collisions=pygame.sprite.groupcollide(self.aliens,self.bullets,True,True)

        if collisions:
            if self.explosion_sound:
                self.explosion_sound.play()
            for aliens_hit in collisions.values():
                self.stats.score += len(aliens_hit)*self.settings.alien_points
            self.sb.prep_score()
            self.sb.check_high_score()

        if not self.aliens:
            self._start_ship_flying()
    
    def _check_laser_alien_collisions(self):
        hits = pygame.sprite.groupcollide(self.aliens, self.lasers, True, False)
        
        if hits:
            if self.explosion_sound:
                self.explosion_sound.play()
            for aliens_hit in hits.values():
                self.stats.score += len(aliens_hit)*self.settings.alien_points
            self.sb.prep_score()
            self.sb.check_high_score()
            
            if not self.aliens:
                self._start_ship_flying()

    def _update_bombs(self):
        self.bombs.update()
        
        for bomb in self.bombs.copy():
            if bomb.rect.bottom <= 0:
                self.bombs.remove(bomb)
            elif bomb.exploded:
                pygame.time.delay(100)
                self.bombs.remove(bomb)
        
        self._check_bomb_alien_collisions()

    def _check_bomb_alien_collisions(self):
        for bomb in self.bombs:
            if not bomb.exploded:
                if pygame.sprite.spritecollideany(bomb, self.aliens):
                    bomb.exploded = True
                    bomb.explosion_timer = pygame.time.get_ticks()
            
            if bomb.exploded:
                bomb_center = (bomb.rect.centerx, bomb.rect.centery)
                hit_aliens = []
                
                for alien in self.aliens:
                    alien_center = (alien.rect.centerx, alien.rect.centery)
                    distance = ((bomb_center[0] - alien_center[0]) ** 2 + 
                               (bomb_center[1] - alien_center[1]) ** 2) ** 0.5
                    
                    if distance <= bomb.radius:
                        hit_aliens.append(alien)
                
                if hit_aliens:
                    if self.explosion_sound:
                        self.explosion_sound.play()
                    for alien in hit_aliens:
                        self.aliens.remove(alien)
                        self.stats.score += self.settings.alien_points
                    self.sb.prep_score()
                    self.sb.check_high_score()
                    
                    if not self.aliens:
                        self._start_ship_flying()


    def run_game(self):

        while True:
            self._check_events()
            if self.game_active:
                if self.ship_flying:
                    self._update_ship_flying()
                else:
                    self.ship.update()
                    self._update_bullets()
                    self._update_lasers()
                    self._update_bombs()
                    self._update_aliens()
            self._update_screen()
            self.clock.tick(60)



    def _check_events(self):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    self._check_keydown_events(event)
                elif event.type == pygame.KEYUP:
                    self._check_keyup_events(event)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    self._check_play_button(mouse_pos)
    def _check_keydown_events(self, event):
        if self.ship_flying:
            return
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
        elif event.key == pygame.K_x:
            self._fire_laser()
        elif event.key == pygame.K_z:
            self._fire_bomb()


    def _check_keyup_events(self, event):
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False

    def _fire_bullet(self):
        if len(self.bullets)<self.settings.bullets_allowed:
            new_bullet=Bullet(self)
            self.bullets.add(new_bullet)
    
    def _fire_laser(self):
        if len(self.lasers) < self.settings.lasers_allowed:
            new_laser = Laser(self)
            self.lasers.add(new_laser)
            if self.laser_sound:
                self.laser_sound.play()
    
    def _fire_bomb(self):
        if len(self.bombs) < self.settings.bombs_allowed:
            new_bomb = Bomb(self)
            self.bombs.add(new_bomb)
    
    def _start_ship_flying(self):
        self.ship_flying = True
        self.bullets.empty()
        self.lasers.empty()
        if self.ship_fly_sound:
            self.ship_fly_sound.play()
    
    def _update_ship_flying(self):
        self.ship.y -= 15
        self.ship.rect.y = self.ship.y
        
        if self.ship.rect.bottom < 0:
            self.ship_flying = False
            self.ship.moving_right = False
            self.ship.moving_left = False
            self.stats.level += 1
            self.sb.prep_level()
            self._create_fleet()
            self.settings.increase_speed()
            self.ship.center_ship()
            if self.ship_fly_sound:
                self.ship_fly_sound.stop()

    def _update_screen(self):
            self.screen.fill(self.settings.bg_color)
            for bullet in self.bullets.sprites():
                bullet.draw_bullet()
            for laser in self.lasers.sprites():
                laser.draw_laser()
            for bomb in self.bombs.sprites():
                bomb.draw_bomb()
            self.ship.blitme()
            self.aliens.draw(self.screen)
            self.sb.show_score()
            if not self.game_active:
                self.play_button.draw_button()
            pygame.display.flip()

    def _create_fleet(self):
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size

        current_x, current_y = alien_width,alien_height
        while current_y < (self.settings.screen_height-3*alien_height):
            while current_x<(self.settings.screen_width-2*alien_width):
                self._create_alien(current_x,current_y)
                current_x += alien_width*2

            current_x=alien_width
            current_y+=alien_height*2

    def _create_alien(self, x_position,y_position):
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)

    def _update_aliens(self):
        self._check_fleet_edges()
        self.aliens.update()
        if pygame.sprite.spritecollideany(self.ship,self.aliens):
            self._ship_hit()

        self._check_aliens_bottom()

    def _check_fleet_edges(self):
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        for alien in self.aliens.sprites():
            alien.rect.y+=self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _ship_hit(self):
       if self.stats.ships_left>0:
           self.stats.ships_left -= 1
           self.sb.prep_ships()
           self.bullets.empty()
           self.aliens.empty()

           self._create_fleet()
           self.ship.center_ship()
           sleep(0.5)
       else:
           self.game_active=False
           pygame.mouse.set_visible(True)




    def _check_aliens_bottom(self):
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                self._ship_hit()
                break

    def _check_play_button(self,mouse_pos):
        if self.play_button.rect.collidepoint(mouse_pos):
            button_clicked=self.play_button.rect.collidepoint(mouse_pos)
            if button_clicked and not self.game_active:
                self.settings.initialize_dynamic_settings()
                self.stats.reset_stats()
                self.sb.prep_score()
                self.sb.prep_level()
                self.sb.prep_ships()
                self.game_active = True

                self.bullets.empty()
                self.aliens.empty()

                self._create_fleet()
                self.ship.center_ship()

                pygame.mouse.set_visible(False)



if __name__ == '__main__':
    ai=AlienInvasion()
    ai.run_game()