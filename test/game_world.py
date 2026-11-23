world = [[], [], []]  # 0: 배경, 1: 오브젝트, 2: UI

def add_oject(o, depth=1):
    world[depth].append(o)

def add_objects(ol, depth=1):
    world[depth] += ol

def remove_object(o):
    for layer in world:
        if o in layer:
            layer.remove(o)
            remove_collision_object(o)
            return

def update():
    for layer in world:
        for o in layer[:]:
            o.update()

def render():
    for layer in world:
        for o in layer[:]:
            o.draw()




def clear():
    for layer in world:
        layer.clear()
    collision_pairs.clear()  # [추가] 게임 종료/초기화 시 충돌 쌍도 함께 정리

def collide(a, b):
    left_a, bottom_a, right_a, top_a = a.get_bb()
    left_b, bottom_b, right_b, top_b = b.get_bb()

    if left_a > right_b: return False
    if right_a < left_b: return False
    if top_a < bottom_b: return False
    if bottom_a > top_b: return False

    return True

collision_pairs = {}

def add_collision_pairs(group, a, b):
    if group not in collision_pairs: # 처음 등록되는 충돌 그룹이면, 충돌 그룹을 생성
        collision_pairs[group] = [[], []] # a 와 b를 담을 리스트 2개를 생성
    if a:
        collision_pairs[group][0].append(a)
    if b :
        collision_pairs[group][1].append(b)

"""
{"0" :[[a], [b]]}
"""

def handle_collision():
    for group, pairs in collision_pairs.items():
        # [변경] 충돌 처리 중 객체가 제거되어도 안전하게 순회하도록 리스트 복사본 사용
        for a in pairs[0][:]:
            if a not in pairs[0]:
                continue
            for b in pairs[1][:]:
                if b not in pairs[1]:
                    continue
                if collide(a, b):
                    a.handle_collision(group, b)
                    b.handle_collision(group, a)
                    if a not in pairs[0]:
                        break


            
def remove_collision_object(o):
    for pairs in collision_pairs.values():
        if o in pairs[0]:
            pairs[0].remove(o)
        if o in pairs[1]:
            pairs[1].remove(o)