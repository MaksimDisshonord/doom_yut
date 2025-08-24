import pygame as pg
from collections import deque
from sprite_object import *
import os

class Weapon(AnimatedSprite):
    def __init__(self, game, path='resources/sprites/weapon/shotgun', scale=0.4, animation_time=90):
        self.game = game
        
        # 1. Проверка существования пути
        if not os.path.exists(path):
            raise FileNotFoundError(f"Weapon directory not found: {path}")
        
        # 2. Загрузка изображений
        try:
            # Получаем и сортируем все PNG файлы
            files = sorted([
                os.path.join(path, f) 
                for f in os.listdir(path) 
                if f.lower().endswith('.png')
            ])
            
            if not files:
                raise FileNotFoundError(f"No PNG images found in {path}")
            
            # 3. Инициализация родительского класса с первым изображением
            super().__init__(
                game=game,
                path=files[0],
                scale=scale,
                animation_time=animation_time
            )
            
            # 4. Загрузка всех кадров анимации
            self.images = deque()
            for file in files:
                try:
                    img = pg.image.load(file).convert_alpha()
                    scaled_width = int(img.get_width() * scale)
                    scaled_height = int(img.get_height() * scale)
                    img = pg.transform.smoothscale(img, (scaled_width, scaled_height))
                    self.images.append(img)
                except Exception as e:
                    print(f"Error loading image {file}: {e}")
                    continue
            
            if not self.images:
                raise ValueError("No valid weapon images loaded")
                
            # 5. Настройка позиции оружия
            self.image = self.images[0]
            self.weapon_pos = (
                HALF_WIDTH - self.images[0].get_width() // 2,
                HEIGHT - self.images[0].get_height()
            )
            
            # 6. Параметры анимации
            self.reloading = False
            self.num_images = len(self.images)
            self.frame_counter = 0
            self.damage = 50
            
        except Exception as e:
            print(f"Fatal weapon initialization error: {e}")
            self._create_fallback_weapon(scale)

    def _create_fallback_weapon(self, scale):
        """Создает оружие-заглушку при ошибках загрузки"""
        print("Creating fallback weapon")
        width, height = int(200 * scale), int(200 * scale)
        dummy_img = pg.Surface((width, height), pg.SRCALPHA)
        pg.draw.rect(dummy_img, (255, 0, 0, 128), (0, 0, width, height))
        
        self.images = deque([dummy_img])
        self.image = dummy_img
        self.weapon_pos = (
            HALF_WIDTH - width // 2,
            HEIGHT - height
        )
        self.reloading = False
        self.num_images = 1
        self.frame_counter = 0
        self.damage = 25

    def animate_shot(self):
        if not self.reloading:
            return
            
        self.game.player.shot = False
        
        if self.animation_trigger:
            self.images.rotate(-1)
            self.image = self.images[0]
            self.frame_counter += 1
            
            if self.frame_counter >= self.num_images:
                self.reloading = False
                self.frame_counter = 0

    def draw(self):
        if not self.images:
            return
            
        try:
            self.game.screen.blit(self.images[0], self.weapon_pos)
        except Exception as e:
            print(f"Error drawing weapon: {e}")

    def update(self):
        try:
            self.check_animation_time()
            self.animate_shot()
        except Exception as e:
            print(f"Error updating weapon: {e}")