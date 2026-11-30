from pico2d import *
import game_world
import game_framework
import common

font = None
save_message_time = 0.0


def handle_events():
    global save_message_time
    event_list = get_events()
    for event in event_list:
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_s:
            game_world.save()
            save_message_time = 2.0
            print('Game Saved!')
        else:
            common.boy.handle_event(event)


def init():
    global font, save_message_time
    font = load_font('ENCR10B.TTF', 40)
    save_message_time = 0.0


def pause():
    common.boy.pause()


def resume():
    pass


def finish():
    global font, save_message_time
    game_world.clear()
    common.boy = None
    font = None
    save_message_time = 0.0


def update():
    global save_message_time
    game_world.update()
    game_world.handle_collisions()  # 모든 객체를 움직인 다음 충돌을 검사한다.
    if save_message_time > 0.0:
        save_message_time = max(0.0, save_message_time - game_framework.frame_time)


def render():
    clear_canvas()
    game_world.render()
    if save_message_time > 0.0 and font is not None:
        font.draw(get_canvas_width() // 2 - 120, get_canvas_height() - 80,
                  'GAME SAVED!', (255, 255, 0))
    update_canvas()
