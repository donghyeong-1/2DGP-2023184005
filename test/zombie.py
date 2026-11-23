import random

from pico2d import load_image, draw_rectangle, clamp

import game_framework
import game_world

# 좀비 달리기 속력: km/h -> 픽셀/초
PIXEL_PER_METER = (10.0 / 0.3)  # 10 pixel 30 cm
RUN_SPEED_KMPH = 10.0  # Km / Hour
RUN_SPEED_MPM = (RUN_SPEED_KMPH * 1000.0 / 60.0)
RUN_SPEED_MPS = (RUN_SPEED_MPM / 60.0)
RUN_SPEED_PPS = (RUN_SPEED_MPS * PIXEL_PER_METER)

# 좀비 애니메이션 속도: 0.5초에 10프레임
TIME_PER_ACTION = 0.5
ACTION_PER_TIME = 1.0 / TIME_PER_ACTION
FRAMES_PER_ACTION = 10

MIN_X, MAX_X = 800, 1600  # 좀비가 오가는 구간


class Zombie:
    images = None

    def load_images(self):
        if Zombie.images is None:
            Zombie.images = {
                'Walk': [load_image(f'./zombie/Walk ({i}).png') for i in range(1, 11)]
            }

    def __init__(self):
        self.load_images()
        self.x, self.y = random.randint(MIN_X, MAX_X), 150
        self.frame = random.randint(0, 9)
        self.dir = random.choice([-1, 1])
        self.hp = 2      # [추가] 좀비 체력 (1번 맞으면 절반 크기, 2번 맞으면 사라짐)
        self.size = 200  # [추가] 좀비 크기 (초기 200x200 -> 1회 피격 시 100x100)

    def update(self):
        dt = game_framework.frame_time
        self.frame = (self.frame + FRAMES_PER_ACTION * ACTION_PER_TIME * dt) % FRAMES_PER_ACTION
        self.x += self.dir * RUN_SPEED_PPS * dt
        if self.x > MAX_X:
            self.dir = -1
        elif self.x < MIN_X:
            self.dir = 1
        self.x = clamp(MIN_X, self.x, MAX_X)

    def draw(self):
        image = Zombie.images['Walk'][int(self.frame)]
        # [변경] 고정 크기(200, 200) 대신 현재 크기(self.size)로 그리도록 수정
        if self.dir < 0:
            image.composite_draw(0, 'h', self.x, self.y, self.size, self.size)
        else:
            image.draw(self.x, self.y, self.size, self.size)
        draw_rectangle(*self.get_bb())

    def get_bb(self):
        # [변경] 고정 반지름(100) 대신 현재 크기(self.size)에 맞춰 충돌 박스 계산
        half = self.size // 2
        return self.x - half, self.y - half, self.x + half, self.y + half

    # [추가] 충돌 처리: 공에 맞으면 1회차 크기 절반 + 바닥 위치 보정, 2회차 삭제
    def handle_collision(self, group, other):
        if group == "zombie:ball":
            self.hp -= 1
            if self.hp == 1:
                self.size //= 2         # 몸 크기 절반 (200 -> 100)
                self.y -= self.size // 2  # 바닥 높이(y=50) 유지하도록 중심 y 보정 (150 -> 100)
            elif self.hp <= 0:
                game_world.remove_object(self)
        elif group == "boy:zombie":
            pass
