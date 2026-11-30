import random
import math

import py_trees
from pico2d import load_image, load_font, draw_rectangle, get_canvas_width, get_canvas_height, clamp

import game_framework
import game_world
import common

# 좀비 달리기 속력: km/h -> 픽셀/초
PIXEL_PER_METER = (10.0 / 0.3)  # 10 pixel 30 cm
RUN_SPEED_KMPH = 10.0  # Km / Hour
RUN_SPEED_MPM = (RUN_SPEED_KMPH * 1000.0 / 60.0)
RUN_SPEED_MPS = (RUN_SPEED_MPM / 60.0)
RUN_SPEED_PPS = (RUN_SPEED_MPS * PIXEL_PER_METER)

# 소년 추적 반경: 5m (약 166.7 픽셀)
CHASE_DISTANCE_PX = 5.0 * PIXEL_PER_METER

# 좀비 애니메이션 속도: 0.5초에 10프레임
TIME_PER_ACTION = 0.5
ACTION_PER_TIME = 1.0 / TIME_PER_ACTION
FRAMES_PER_ACTION = 10

ANIMATION_NAMES = ['Walk', 'Idle']


class SetTargetLocation(py_trees.behaviour.Behaviour):
    def __init__(self, name, zombie):
        super().__init__(name)
        self.zombie = zombie
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key='target', access=py_trees.common.Access.READ)

    def update(self):
        self.zombie.tx, self.zombie.ty = self.blackboard.target
        return py_trees.common.Status.SUCCESS


class SetRandomLocation(py_trees.behaviour.Behaviour):
    def __init__(self, name, zombie):
        super().__init__(name)
        self.zombie = zombie
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key='target', access=py_trees.common.Access.WRITE)

    def update(self):
        x = random.randint(100, get_canvas_width() - 100)
        y = random.randint(100, get_canvas_height() - 100)
        self.blackboard.target = (x, y)
        self.zombie.tx, self.zombie.ty = x, y
        return py_trees.common.Status.SUCCESS


class MoveTo(py_trees.behaviour.Behaviour):
    def __init__(self, name, zombie, arrive_distance=10.0):
        super().__init__(name)
        self.zombie = zombie
        self.arrive_distance = arrive_distance

    def update(self):
        z = self.zombie
        dx, dy = z.tx - z.x, z.ty - z.y
        distance = math.hypot(dx, dy)
        if distance < self.arrive_distance:
            z.state = 'Idle'
            return py_trees.common.Status.SUCCESS
        z.state = 'Walk'
        z.dir = math.atan2(dy, dx)
        step = min(distance, RUN_SPEED_PPS * game_framework.frame_time)
        z.x += step * math.cos(z.dir)
        z.y += step * math.sin(z.dir)
        return py_trees.common.Status.RUNNING


class IsBoyNearby(py_trees.behaviour.Behaviour):
    def __init__(self, name, zombie, distance=CHASE_DISTANCE_PX):
        super().__init__(name)
        self.zombie = zombie
        self.distance = distance

    def update(self):
        boy = common.boy
        if boy is not None and math.hypot(boy.x - self.zombie.x, boy.y - self.zombie.y) < self.distance:
            return py_trees.common.Status.SUCCESS
        return py_trees.common.Status.FAILURE


class MoveToBoy(MoveTo):
    def __init__(self, name, zombie):
        super().__init__(name, zombie)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key='target', access=py_trees.common.Access.WRITE)

    def update(self):
        boy = common.boy
        self.zombie.tx, self.zombie.ty = boy.x, boy.y
        self.blackboard.target = (int(boy.x), int(boy.y))
        return super().update()


class DoesBoyHaveMoreBalls(py_trees.behaviour.Behaviour):
    def __init__(self, name, zombie):
        super().__init__(name)
        self.zombie = zombie

    def update(self):
        boy = common.boy
        if boy is not None and boy.ball_count > self.zombie.ball_count:
            return py_trees.common.Status.SUCCESS
        return py_trees.common.Status.FAILURE


class FleeFromBoy(py_trees.behaviour.Behaviour):
    def __init__(self, name, zombie):
        super().__init__(name)
        self.zombie = zombie
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key='target', access=py_trees.common.Access.WRITE)

    def update(self):
        z = self.zombie
        boy = common.boy
        dx, dy = z.x - boy.x, z.y - boy.y
        if dx != 0 or dy != 0:
            z.dir = math.atan2(dy, dx)
        z.state = 'Walk'
        step = RUN_SPEED_PPS * game_framework.frame_time
        z.x = clamp(50, z.x + step * math.cos(z.dir), get_canvas_width() - 50)
        z.y = clamp(50, z.y + step * math.sin(z.dir), get_canvas_height() - 50)
        tx = clamp(50, z.x + math.cos(z.dir) * 100, get_canvas_width() - 50)
        ty = clamp(50, z.y + math.sin(z.dir) * 100, get_canvas_height() - 50)
        z.tx, z.ty = tx, ty
        self.blackboard.target = (int(tx), int(ty))
        return py_trees.common.Status.RUNNING


class SetPatrolLocation(py_trees.behaviour.Behaviour):
    def __init__(self, name, zombie):
        super().__init__(name)
        self.zombie = zombie
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key='target', access=py_trees.common.Access.WRITE)

    def update(self):
        z = self.zombie
        px, py = z.patrol_locations[z.loc_no]
        if math.hypot(px - z.x, py - z.y) < 10.0:
            z.loc_no = (z.loc_no + 1) % len(z.patrol_locations)
        x, y = z.patrol_locations[z.loc_no]
        self.blackboard.target = (x, y)
        z.tx, z.ty = x, y
        return py_trees.common.Status.SUCCESS


class Zombie:
    images = None
    font = None
    marker_image = None

    def load_images(self):
        if Zombie.images is None:
            Zombie.images = {
                name: [load_image(f'./zombie/{name} ({i}).png') for i in range(1, 11)]
                for name in ANIMATION_NAMES
            }
            Zombie.font = load_font('ENCR10B.TTF', 40)
            Zombie.marker_image = load_image('hand_arrow.png')

    def __init__(self, x=None, y=None):
        self.load_images()
        self.x = x if x is not None else random.randint(100, get_canvas_width() - 100)
        self.y = y if y is not None else random.randint(100, get_canvas_height() - 100)
        self.dir = 0.0  # 이동 방향 (라디안)
        self.speed = 0.0
        self.frame = random.randint(0, 9)
        self.state = 'Idle'
        self.ball_count = 0  # 주운 공의 개수

        self.tx, self.ty = None, None  # 목표 위치

        self.patrol_locations = [
            (43, 274), (1118, 274), (1050, 494), (575, 804), (235, 991),
            (575, 804), (1050, 494), (1118, 274),
        ]
        self.loc_no = 0

        self.blackboard = py_trees.blackboard.Client(name='Zombie')
        self.blackboard.register_key(key='target', access=py_trees.common.Access.WRITE)
        self.blackboard.target = (1000, 1000)
        print(py_trees.display.unicode_blackboard())

        self.build_chase_flee_or_patrol_tree()

    def build_behavior_tree(self):
        set_random = SetRandomLocation('Set Random Location', self)
        move_to = MoveTo('Move To', self)
        root = py_trees.composites.Sequence('Wander', memory=True,
                                            children=[set_random, move_to])
        self.bt = py_trees.trees.BehaviourTree(root)
        self.bt_snapshot = ''

    def build_chase_tree(self):
        is_boy_nearby = IsBoyNearby('Is Boy Nearby', self)
        move_to_boy = MoveToBoy('Move To Boy', self)
        root = py_trees.composites.Sequence('Chase', memory=False,
                                            children=[is_boy_nearby, move_to_boy])
        self.bt = py_trees.trees.BehaviourTree(root)
        self.bt_snapshot = ''

    def build_chase_or_wander_tree(self):
        chase = py_trees.composites.Sequence('Chase', memory=False, children=[
            IsBoyNearby('Is Boy Nearby', self),
            MoveToBoy('Move To Boy', self),
        ])
        wander = py_trees.composites.Sequence('Wander', memory=True, children=[
            SetRandomLocation('Set Random Location', self),
            MoveTo('Move To', self),
        ])
        root = py_trees.composites.Selector('Chase or Wander', memory=False,
                                            children=[chase, wander])
        self.bt = py_trees.trees.BehaviourTree(root)
        self.bt_snapshot = ''

    def build_patrol_tree(self):
        set_patrol = SetPatrolLocation('Set Patrol Location', self)
        move_to = MoveTo('Move To', self)
        root = py_trees.composites.Sequence('Patrol', memory=True,
                                            children=[set_patrol, move_to])
        self.bt = py_trees.trees.BehaviourTree(root)
        self.bt_snapshot = ''

    def build_chase_flee_or_patrol_tree(self):
        flee = py_trees.composites.Sequence('Flee', memory=False, children=[
            DoesBoyHaveMoreBalls('Does Boy Have More Balls', self),
            FleeFromBoy('Flee From Boy', self),
        ])
        chase_or_flee = py_trees.composites.Selector('Flee or Chase', memory=False, children=[
            flee,
            MoveToBoy('Move To Boy', self),
        ])
        react_to_boy = py_trees.composites.Sequence('React To Boy', memory=False, children=[
            IsBoyNearby('Is Boy Nearby', self),
            chase_or_flee,
        ])
        patrol = py_trees.composites.Sequence('Patrol', memory=True, children=[
            SetPatrolLocation('Set Patrol Location', self),
            MoveTo('Move To', self),
        ])
        root = py_trees.composites.Selector('Flee, Chase or Patrol', memory=False,
                                            children=[react_to_boy, patrol])
        self.bt = py_trees.trees.BehaviourTree(root)
        self.bt_snapshot = ''

    def update(self):
        dt = game_framework.frame_time
        self.frame = (self.frame + FRAMES_PER_ACTION * ACTION_PER_TIME * dt) % FRAMES_PER_ACTION
        self.bt.tick()
        if self.bt.root.status != py_trees.common.Status.RUNNING:
            self.state = 'Idle'
        snapshot = py_trees.display.unicode_tree(self.bt.root, show_status=True)
        if snapshot != self.bt_snapshot:
            print(snapshot)
            self.bt_snapshot = snapshot

    def draw(self):
        image = Zombie.images[self.state][int(self.frame)]
        if math.cos(self.dir) < 0:  # 왼쪽을 향하고 있으면 좌우 반전
            image.composite_draw(0, 'h', self.x, self.y, 100, 100)
        else:
            image.draw(self.x, self.y, 100, 100)
        Zombie.font.draw(self.x - 10, self.y + 60, f'{self.ball_count}', (0, 0, 255))
        bx, by = self.blackboard.target
        Zombie.marker_image.draw(bx + 25, by - 25)  # 목표 위치 표시
        draw_rectangle(*self.get_bb())

    # 바운딩 박스: (left, bottom, right, top)
    def get_bb(self):
        return self.x - 50, self.y - 50, self.x + 50, self.y + 50

    def handle_collision(self, group, other):
        if group == 'zombie:ball':
            self.ball_count += 1
