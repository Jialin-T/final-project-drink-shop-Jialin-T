import random
import vlc
import cv2
import pygame
import os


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

pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()

video_dir = "background_videos"
files = ["sun.mp4", "rain.mp4", "snow.mp4"]
paths = [os.path.join(video_dir, f) for f in files]

video = RandomVideoPlayer(paths, size=(1280, 720))

running = True
while running:
    for q in pygame.event.get():
        if q.type == pygame.QUIT:
            running = False

    surf = video.get_frame()
    if surf:
        screen.blit(surf, (0, 0))

    
    pygame.display.flip()
    clock.tick(30)

video.release()
pygame.quit()


