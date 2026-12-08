import random
import cv2
import pygame
import os
from PIL import Image


class LiquidColor:
    RED = (235,90,70)
    YELLOW = (244,210,89)
    BLUE = (88,155,239)
    WHITE = (255,253,241)

    COMBO_MAP = {
        frozenset([RED, RED]): (235,90,70),
        frozenset([YELLOW, YELLOW]): (244,210,89),
        frozenset([BLUE, BLUE]): (88,155,239),
        frozenset([WHITE, WHITE]): (255,253,241),
        frozenset([RED, YELLOW]): (255,141,24),
        frozenset([RED, BLUE]): (151,99,217),
        frozenset([RED, WHITE]): (255,181,170),
        frozenset([YELLOW, BLUE]): (195,200,68),
        frozenset([YELLOW, WHITE]): (255,241,172),
        frozenset([BLUE, WHITE]): (187,213,241),
    }

def tint_white_surface(surface, color):
    tinted = surface.copy()
    tinted.fill(color + (255,), special_flags=pygame.BLEND_RGBA_MULT)
    return tinted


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

class CoinAdd:
    def __init__(self, price=15):
        self.coins = 0
        self.price = price
        self.crafted = set()

    def craft(self):
        self.coins += self.price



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

    current_liquid = liquid

    cup = pygame.image.load("drink/cup.PNG").convert_alpha()
    cup = pygame.transform.smoothscale(cup, window_size)
    cup_rect = cup.get_rect()
    cup_rect.topleft = (0,0)


    unlock_drink_files = [
        "unlock_drinks/1.png","unlock_drinks/2.png","unlock_drinks/3.png",
        "unlock_drinks/4.png","unlock_drinks/5.png","unlock_drinks/6.png",
        "unlock_drinks/7.png","unlock_drinks/8.png","unlock_drinks/9.png",
        "unlock_drinks/10.png",
    ]
    unlock_drink_imgs = []
    for f in unlock_drink_files:
        img = pygame.image.load(f).convert_alpha()
        img = pygame.transform.smoothscale(img, window_size)
        rect = img.get_rect()
        unlock_drink_imgs.append((img, rect))

    unlock_visible = [True] * len(unlock_drink_imgs)

    COMBO_TO_UNLOCK = {
        frozenset([LiquidColor.RED, LiquidColor.RED]): 0,
        frozenset([LiquidColor.RED, LiquidColor.YELLOW]): 1,
        frozenset([LiquidColor.RED, LiquidColor.BLUE]): 2,
        frozenset([LiquidColor.RED, LiquidColor.WHITE]): 3,
        frozenset([LiquidColor.YELLOW, LiquidColor.YELLOW]): 4,
        frozenset([LiquidColor.YELLOW, LiquidColor.BLUE]): 5,
        frozenset([LiquidColor.YELLOW, LiquidColor.WHITE]): 6,
        frozenset([LiquidColor.BLUE, LiquidColor.BLUE]): 7,
        frozenset([LiquidColor.BLUE, LiquidColor.WHITE]): 8,
        frozenset([LiquidColor.WHITE, LiquidColor.WHITE]): 9,
    }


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

    selected_colors = []
    reset_timer = 0
    RESET_DELAY = 2000

    coin = CoinAdd(price=15)
    font = pygame.font.SysFont("arial", 40, bold=True)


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

                        selected_colors.append(button_colors[i])
                        if len(selected_colors) > 2:
                            selected_colors = selected_colors[-2:]

                        if len(selected_colors) == 2:
                            key = frozenset(selected_colors)
                            target = LiquidColor.COMBO_MAP.get(key)
                            if target:
                                current_liquid = tint_white_surface(liquid, target)
                                reset_timer = pygame.time.get_ticks() + RESET_DELAY

                                coin.craft()

                                unlock_idx = COMBO_TO_UNLOCK.get(key)
                                if unlock_idx is not None and 0 <= unlock_idx < len(unlock_visible):
                                    unlock_visible[unlock_idx] = False

                        break

        if reset_timer and pygame.time.get_ticks() >= reset_timer:
            current_liquid = liquid
            selected_colors.clear()
            reset_timer = 0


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

        screen.blit(current_liquid, liquid_rect)
        screen.blit(cup, cup_rect)
        for i, (img, rect) in enumerate(unlock_drink_imgs):
            if unlock_visible[i]:
                screen.blit(img, rect)

        coin_text = font.render(f"${coin.coins}", True, (60,59,56))
        coin_rect = coin_text.get_rect()
        coin_rect.topright = (window_size[0] - 100, 28)
        screen.blit(coin_text, coin_rect)

        pygame.display.flip()
        clock.tick(30)

    video.release()
    pygame.quit()



if __name__ == "__main__":
    main()