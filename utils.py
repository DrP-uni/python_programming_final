import pygame
import os

IMAGE_CACHE = {}

def get_card_image(path, size):
    """Loads, scales, and caches images to improve performance."""
    cache_key = (path, size)
    if cache_key not in IMAGE_CACHE:
        if os.path.exists(path):
            img = pygame.image.load(path).convert_alpha()
            IMAGE_CACHE[cache_key] = pygame.transform.smoothscale(img, size)
        else:
            #placeholder for missing image
            placeholder = pygame.Surface(size)
            placeholder.fill((40, 40, 40))
            IMAGE_CACHE[cache_key] = placeholder
    return IMAGE_CACHE[cache_key]

def get_dist(p1, p2):
    """Calculates distance between two points (gem and HUD clicks)."""
    return ((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)**0.5