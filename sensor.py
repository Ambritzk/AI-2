import math
from utils import lerp, getIntersection
import pygame

class Sensor:
    def __init__(self, car):
        self.car = car
        self.raycount = 15
        self.rayLength = 300
        self.raySpread = math.radians(90)

        self.rays = []
        self.readings = []
    
    def Update(self, borders, traffic):
        self.CastRays()
        self.readings = []
        for ray in self.rays:
            self.readings.append(self.getReading(ray, borders, traffic))

    def getReading(self, ray, borders, traffic):
        touches = []
        for i in range(len(borders)):
            touch = getIntersection(ray[0], ray[1], borders[i][0], borders[i][1])
            if touch:
                touches.append(touch)

        for i in range(len(traffic)):
            poly = traffic[i].polygon
            for j in range(len(poly)):
                value = getIntersection(ray[0], ray[1], poly[j], poly[(j + 1) % len(poly)])
                if value:
                    touches.append(value)
                    
        if len(touches) == 0:
            return None
        else:
            offsets = [x.get('offset') for x in touches]
            minoffset = min(offsets)
            return [tch for tch in touches if tch['offset'] == minoffset]
             
    def CastRays(self):
        self.rays = []
        for i in range(self.raycount):
            rayAngle = lerp(self.raySpread / 2, -self.raySpread / 2, i / (self.raycount - 1) if self.raycount != 1 else 0.5) + math.radians(self.car.angle)

            start = {'x': self.car.x, 'y': self.car.y}
            end = {
                'x': self.car.x - math.sin(rayAngle) * self.rayLength,
                'y': self.car.y - math.cos(rayAngle) * self.rayLength   
            }
            self.rays.append([start, end])
    
    def Draw(self, screen, camera_x, camera_y):
        for i in range(self.raycount):
            tail = self.rays[i][1]
            if i < len(self.readings) and self.readings[i] is not None:
                tail = self.readings[i][0]

            # Shift the drawing coordinates by the camera's position
            start_pos = (self.rays[i][0]['x'] - camera_x, self.rays[i][0]['y'] - camera_y)
            end_pos = (tail['x'] - camera_x, tail['y'] - camera_y)
            ray_end = (self.rays[i][1]['x'] - camera_x, self.rays[i][1]['y'] - camera_y)

            pygame.draw.line(screen, "black", ray_end, end_pos, 3)
            pygame.draw.line(screen, "yellow", start_pos, end_pos, 3)
