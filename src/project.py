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

class DrinkColor:
    from PIL import Image
    def colors(red, yellow, blue, orange, purple, green):
        red = Image('RGBA', color=(235, 42, 12))
        yellow = Image('RGBA', color=(250,231,30))
        blue = Image('RGBA', color=(30,141,250))
        orange = Image('RGBA', color=(252,177,20))
        purple = Image('RGBA', color=(145,30,247))
        green = Image('RGBA', color=(139,235,49))

    def color_pick(self):
        with Image.open('') as img:
            drink_img = img
            first_drink_img = Image.new(self.colors)
            second_drink_img = Image.new(self.colors)

            first_out_img = Image.blend(drink_img, first_drink_img)
        


def main():
    pygame.init()
    window_size = (1280, 720)
    screen = pygame.display.set_mode(window_size)
    clock = pygame.time.Clock()

    video_dir = "background_videos"
    files = ["sun.mp4", "rain.mp4", "snow.mp4"]
    paths = [os.path.join(video_dir, f) for f in files]

    video = RandomVideoPlayer(paths, size=(window_size))

    interface = pygame.image.load("interface/interface.PNG").convert_alpha()
    interface = pygame.transform.smoothscale(interface, window_size)
    interface_rect = interface.get_rect()
    interface_rect.topleft = (0,0)


    running = True
    while running:
        for q in pygame.event.get():
            if q.type == pygame.QUIT:
                running = False

        surf = video.get_frame()
        if surf:
            screen.blit(surf, (0, 0))

        screen.blit(interface, interface_rect)

        
        pygame.display.flip()
        clock.tick(30)

    video.release()
    pygame.quit()



if __name__ == "__main__":
    main()