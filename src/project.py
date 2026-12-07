import random
import cv2
import pygame
import os
from PIL import Image


class RandomVideoPlayer:
    def __init__(self, paths, size=(1280, 720)):
        self.path = list(paths)
        self.size = size
        self.cap = None
        self._pick_next()

    def _pick_next(self):
        if self.cap:
            self.cap.release()
        if not hasattr(self, "_queue") or not self._queue:
            self._queue = self.path.copy()
            random.shuffle(self._queue)
        path = self._queue.pop()
        self.cap = cv2.VideoCapture(path)

    def get_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            self._pick_next()
            ret, frame = self.cap.read()
            if not ret:
                return None

        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = cv2.resize(frame, self.size)
        return pygame.image.frombuffer(frame.tobytes(), self.size, "RGB")

    def release(self):
        if self.cap:
            self.cap.release()


class LiquidStream:
    def __init__(self, x, y, width, color, speed=6):
        self.x = x
        self.y = y
        self.width = width
        self.height = 0
        self.color = color
        self.speed = speed

    def update(self, max_height):
        if self.height < max_height:
            self.height += self.speed
            self.height = min(self.height, max_height)
        return self.height >= max_height

    def draw(self, surface):
        if self.height <= 0:
            return
        liquid = pygame.Surface((self.width, int(self.height)), pygame.SRCALPHA)
        liquid.fill(self.color)
        surface.blit(liquid, (self.x, self.y))
        


def main():
    pygame.init()
    window_size = (1280, 720)
    screen = pygame.display.set_mode(window_size)
    clock = pygame.time.Clock()

    video_dir = "background_videos"
    files = ["sun.mp4", "rain.mp4", "snow.mp4"]
    paths = [os.path.join(video_dir, f) for f in files]

    video = RandomVideoPlayer(paths, size=window_size)


    interface = pygame.image.load("interface/interface.PNG").convert_alpha()
    interface = pygame.transform.smoothscale(interface, window_size)
    interface_rect = interface.get_rect()
    interface_rect.topleft = (0,0)


    liquid = pygame.image.load("drink/liquid.PNG").convert_alpha()
    liquid = pygame.transform.smoothscale(liquid, window_size)
    liquid_rect = liquid.get_rect()
    liquid_rect.topleft = (0,0)

    cup = pygame.image.load("drink/cup.PNG").convert_alpha()
    cup = pygame.transform.smoothscale(cup, window_size)
    cup_rect = cup.get_rect()
    cup_rect.topleft = (0,0)
    


    button_rects = [
        pygame.Rect(130,150,70,70),
        pygame.Rect(240,150,70,70),
        pygame.Rect(380,150,70,70),
        pygame.Rect(490,150,70,70),
    ]
    button_colors = [
        (235,90,70),
        (244,210,89),
        (88,155,239),
        (255,253,241),
    ]

    liquids = []

    outlet_x = 330
    outlet_y = 346
    liquid_end_y = 523


    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                for i, rect in enumerate(button_rects):
                    if rect.collidepoint(mx, my):
                        liquids.append(LiquidStream(
                            x=outlet_x - 15,
                            y=outlet_y,
                            width=30,
                            color=button_colors[i],
                            speed=6
                        ))
                        break

        surf = video.get_frame()
        if surf:
            screen.blit(surf, (0, 0))

        screen.blit(interface, interface_rect)

        for liq in liquids[:]:
            max_height = liquid_end_y - liq.y
            finished = liq.update(max_height)
            liq.draw(screen)
            if finished:
                liquids.remove(liq) 

        screen.blit(liquid, liquid_rect)
        screen.blit(cup, cup_rect)

        pygame.display.flip()
        clock.tick(30)

    video.release()
    pygame.quit()



if __name__ == "__main__":
    main()