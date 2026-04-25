import pygame
import car
import road
import json
import pickle
import os
import sys


def restart_script():
    python = sys.executable
    os.execl(python,python,*sys.argv)
class BestCar:
    def __init__(self,brain,distance):
        self.brain = brain
        self.distance = distance

pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()
running = True

# Environment settings
ROAD_WIDTH = 300
LANE_COUNT = 3
CHUNK_SIZE = 1000  # How long each road piece is


distance = 0
# Initial center X for the road
center_x = screen.get_width() / 2

# We create a dummy lane object just to grab lane centers easily
dummy_lane = road.RoadWithLanes(center_x, ROAD_WIDTH, LANE_COUNT, 0, 0)

# Set up Main Car (Set to 'KEYS' so you can test driving around!)
#mc = car.Car(dummy_lane.getLaneCenter(1), 500, 30, 50, "KEYS") REMOVE IF NOT NEEDED

# Set up Traffic


shadows = [car.Car(dummy_lane.getLaneCenter(1), 500, 30, 50, "AI") for i in range(25)]
mc = shadows[0]

traffic = [
    car.Car(dummy_lane.getLaneCenter(1), mc.y - 300, 30, 50, "DUMMY", mc, 6),
    car.Car(dummy_lane.getLaneCenter(0), mc.y - 600, 30, 50, "DUMMY", mc, 6),
    car.Car(dummy_lane.getLaneCenter(2), mc.y + 600, 30, 50, "DUMMY", mc, 6)
]

def save():
    prev_car : BestCar = None
    try:        
        with open("brainsave.pkl","rb") as f:
            prev_car = pickle.load(f)
    except FileNotFoundError:
        pass
    except EOFError:
        print("no data")

    if prev_car is not None:
        if prev_car.distance > mc.distance:
            return
    
    

    with open("brainsave.pkl","wb") as f:
        pickle.dump(BestCar(mc.brain,mc.distance),f)


def getBrain():
    newbrain = None
    try:
        with open("brainsave.pkl","rb") as f:
           newbrain = pickle.load(f).brain
    except FileNotFoundError:
        pass
    except EOFError:
        pass
    except pickle.PickleError:
        pass

    
    if newbrain is not None:
        for i in range(len(shadows)):
            shadows[i].brain = newbrain
        
            if i != 0:
                shadows[i].brain.mutate(newbrain,0.1)



while running:
    # dt is delta time in seconds. It decouples physics from frame rate.
    dt = clock.tick(60) / 1000


    keys = pygame.key.get_pressed()
    
    if keys[pygame.K_r]:
        restart_script()
    if keys[pygame.K_s]:
        save()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 1. Update Camera Offset (Center the camera on the main )
    camera_x = mc.x - (screen.get_width() / 2)
    camera_y = mc.y - (screen.get_height() / 2)

    # Clear screen
    screen.fill("purple")



    # 2. Procedurally Generate Road Chunks
    # Determine which chunk the car is currently in
    current_chunk_index = int(mc.y // CHUNK_SIZE)
    
    active_borders = []
    
    # Render current chunk, the one ahead, and the one behind
    for dy in [-1, 0, 1]:
        chunk_y = current_chunk_index + dy
        chunk_top = chunk_y * CHUNK_SIZE
        chunk_bottom = chunk_top + CHUNK_SIZE
        
        # Instantiate a road chunk for this exact world position
        chunk = road.RoadWithLanes(center_x, ROAD_WIDTH, LANE_COUNT, chunk_top, chunk_bottom)
        chunk.draw(screen, camera_x, camera_y)
        
        # Add its borders to the collision list
        active_borders.extend(chunk.borders)

    # 3. Update Entities

    minimum = min(shadows,key=car.Car.Gety)
    if mc.y > minimum.y:
        mc = minimum
        for traff in traffic:
            traff.RefTomc = mc
    for traff in traffic:
        traff.Update(active_borders, [], dt) # Traffic ignores other traffic for performance
    for shadow in shadows:
        shadow.Update(active_borders,traffic,dt)

    mc.Update(active_borders, traffic, dt)

    # 4. Draw Entities (using camera offset)
    for traff in traffic:
        traff.Draw(screen, camera_x, camera_y)
    
    screen.set_alpha(128)
    for shadow in shadows:
        shadow.Draw(screen,camera_x,camera_y)
    
    screen.set_alpha(255)
    mc.Draw(screen, camera_x, camera_y)

    pygame.display.flip()

pygame.quit()