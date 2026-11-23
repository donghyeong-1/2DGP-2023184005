from pico2d import *
import game_world
import game_framework
from boy import Boy
from grass import Grass
from ball import Ball
from zombie import Zombie
import random

boy = None


def handle_events():


    event_list = get_events()
    for event in event_list:
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.quit()
        else:
            boy.handle_event(event)


def init():
    global boy

    boy = Boy()
    grass = Grass()
    zombie = Zombie()  # [추가] 좀비 1마리 생성
    global balls 
    balls = [Ball(random.randint(100, 1500), 60, 0) for _ in range(30)]
 
    # 생성된객체들을 game_world에 등록
    game_world.add_oject(boy)
    game_world.add_oject(grass, 0)
    game_world.add_oject(zombie, 1)  # [추가] 좀비를 게임 월드에 등록
    game_world.add_objects(balls, 1)

    # 생성된 객체들의 충돌 관게를 등록 
    game_world.add_collision_pairs("boy:ball", boy, None)
    game_world.add_collision_pairs("boy:zombie", boy, zombie)  # [추가] 소년과 좀비 충돌 그룹 등록
    game_world.add_collision_pairs("zombie:ball", zombie, None)  # [추가] 좀비와 발사된 공 충돌 그룹 등록 (공은 발사 시 등록)

    for ball in balls:
        game_world.add_collision_pairs("boy:ball", None, ball)


def pause():
    boy.pause()


def resume():
    pass


def finish():
    global boy
    game_world.clear()
    boy = None


def update():
    game_world.update()
    game_world.handle_collision()

def render():
    clear_canvas()
    game_world.render()
    update_canvas()









