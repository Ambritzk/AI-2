import pygame
import car
import road
import pickle
import os
import sys


def restart_script():
    python = sys.executable
    os.execl(python, python, *sys.argv)

class BestCar:
    def __init__(self, brain, distance):
        self.brain = brain
        self.distance = distance

pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()
running = True

ROAD_WIDTH = 300
LANE_COUNT = 3
CHUNK_SIZE = 1000
STAGNATION_TIMEOUT = 25.0

center_x = screen.get_width() / 2

dummy_lane = road.RoadWithLanes(center_x, ROAD_WIDTH, LANE_COUNT, 0, 0)

shadows = [car.Car(dummy_lane.getLaneCenter(1), 500, 30, 50, "AI") for i in range(50)]
mc = shadows[0]

traffic = [
    car.Car(dummy_lane.getLaneCenter(1), mc.y - 100, 30, 50, "DUMMY", mc, 6),
    car.Car(dummy_lane.getLaneCenter(0), mc.y - 300, 30, 50, "DUMMY", mc, 6),
    car.Car(dummy_lane.getLaneCenter(2), mc.y - 300, 30, 50, "DUMMY", mc, 6),
]

t = [car.Car(dummy_lane.getLaneCenter(0), mc.y - 600, 30, 50, "DUMMY", mc, 6),
    car.Car(dummy_lane.getLaneCenter(2), mc.y + 600, 30, 50, "DUMMY", mc, 6),
    car.Car(dummy_lane.getLaneCenter(2), mc.y - 900, 30, 50, "DUMMY", mc, 6),
    car.Car(dummy_lane.getLaneCenter(1), mc.y + 900, 30, 50, "DUMMY", mc, 6)]

chunk_cache = {}
last_chunk_index = None
active_borders = []

def get_active_borders(chunk_index):
    global last_chunk_index, active_borders
    if chunk_index == last_chunk_index:
        return active_borders

    borders = []
    for dy in [-1, 0, 1]:
        idx = chunk_index + dy
        if idx not in chunk_cache:
            top = idx * CHUNK_SIZE
            chunk_cache[idx] = road.RoadWithLanes(center_x, ROAD_WIDTH, LANE_COUNT, top, top + CHUNK_SIZE)
        borders.extend(chunk_cache[idx].borders)

    for key in list(chunk_cache):
        if abs(key - chunk_index) > 3:
            del chunk_cache[key]

    last_chunk_index = chunk_index
    active_borders = borders
    return active_borders

def save(flag = False):
    prev_car = None
    try:
        with open("brainsave.pkl", "rb") as f:
            prev_car = pickle.load(f)
    except FileNotFoundError:
        pass
    except EOFError:
        pass

    if flag == False:
        if prev_car is not None and mc.distance <= prev_car.distance:
            print(f"No improvement ({mc.distance:.0f} <= {prev_car.distance:.0f}), skipping save")
            return

        print(f"New record! Saving distance: {mc.distance:.0f}")
    with open("brainsave.pkl", "wb") as f:
        pickle.dump(BestCar(mc.brain, mc.distance), f)

def getBrain():
    from network import NeuralNetwork
    newbrain = None
    try:
        with open("brainsave.pkl", "rb") as f:
            newbrain = pickle.load(f).brain
    except FileNotFoundError:
        pass
    except EOFError:
        pass
    except pickle.PickleError:
        pass

    if newbrain is not None:
        shadows[0].brain = NeuralNetwork.copy(newbrain)
        for i in range(1, len(shadows)):
            shadows[i].brain = NeuralNetwork.copy(newbrain)
            NeuralNetwork.mutate(shadows[i].brain, 0.2)

getBrain()

stagnation_timer = 0
best_y_seen = shadows[0].y
generation = 0

font = pygame.font.SysFont(None, 28)

while running:
    dt = clock.tick(60) / 1000

    keys = pygame.key.get_pressed()

    if keys[pygame.K_r]:
        restart_script()
    if keys[pygame.K_s]:
        save(True)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    camera_x = mc.x - (screen.get_width() / 2)
    camera_y = mc.y - (screen.get_height() / 2)

    screen.fill("purple")

    current_chunk_index = int(mc.y // CHUNK_SIZE)
    active_borders = get_active_borders(current_chunk_index)

    for dy in [-1, 0, 1]:
        chunk_cache[current_chunk_index + dy].draw(screen, camera_x, camera_y)

    minimum = min(shadows, key=car.Car.Gety)
    if mc.y > minimum.y:
        mc = minimum
        for traff in traffic:
            traff.RefTomc = mc

    for traff in traffic:
        traff.Update(active_borders, [], dt)
    for shadow in shadows:
        shadow.Update(active_borders, traffic, dt)

    mc.Update(active_borders, traffic, dt)

    current_best_y = min(shadows, key=car.Car.Gety).y
    if current_best_y < best_y_seen:
        best_y_seen = current_best_y
        stagnation_timer = 0
    else:
        stagnation_timer += dt

    all_dead = all(s.damaged for s in shadows)
    if all_dead or stagnation_timer >= STAGNATION_TIMEOUT:
        generation += 1
        print(f"Generation {generation} done | Best distance: {abs(mc.y - 500):.0f}")
        #save()
        #restart_script()

    for traff in traffic:
        traff.Draw(screen, camera_x, camera_y)

    screen.set_alpha(128)
    for shadow in shadows:
        shadow.Draw(screen, camera_x, camera_y)

    screen.set_alpha(255)
    mc.Draw(screen, camera_x, camera_y)

    # HUD
    alive = sum(1 for s in shadows if not s.damaged)
    hud = [
        f"Generation : {generation}",
        f"Alive      : {alive} / {len(shadows)}",
        f"Distance   : {abs(mc.y - 500):.0f}",
        f"Stagnation : {stagnation_timer:.1f}s / {STAGNATION_TIMEOUT}s",
        f"[S] Save   [R] Restart",
    ]
    for i, line in enumerate(hud):
        surf = font.render(line, True, (255, 255, 255))
        screen.blit(surf, (10, 10 + i * 24))

    pygame.display.flip()

pygame.quit()