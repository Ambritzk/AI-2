import pygame
import math
import utils
from network import NeuralNetwork
from sensor import Sensor

class Car:
    def __init__(self, x, y, width, height, controlType, referenceToTheMainCar=None, maxspeed=7):
        self.x = x
        self.y = y
        self.width = width
        self.height = height


        self.left = False
        self.right = False
        self.forward = False
        self.reverse = False

        self.speed = 0
        # Scaled up because we are now multiplying by Delta Time (dt)
        self.acceleration = 0.2
        self.maxspeed = maxspeed
        self.friction = 0.05
        self.angle = 0
        self.distance = 0

        self.useBrain = (controlType == "AI")

        if controlType != 'DUMMY':
            self.sensor = Sensor(self)
            self.brain = NeuralNetwork([self.sensor.raycount, 10, 4])

        self.damaged = False
        self.controlType = controlType
        if self.controlType == "DUMMY":
            self.forward = True

        self.RefTomc = referenceToTheMainCar 


    @staticmethod
    def Gety(car):
        return car.y
    def Update(self, borders, traffic, dt):
        if self.controlType == 'KEYS':
            self.HandleInput()
        
        if not self.damaged:
            self.Move(dt)
            if self.controlType == 'DUMMY':
                self.DummyControls()
            self.polygon = self.CreatePolygon()
            self.damaged = self.assessDamage(borders, traffic) 

        if self.controlType != 'DUMMY':
            self.sensor.Update(borders, traffic)
            offsets = [1 - reading[0]['offset'] if reading is not None else 0 for reading in self.sensor.readings]
            
            outputs = NeuralNetwork.feedForward(offsets, self.brain)

            if self.useBrain:
                self.forward = outputs[0]
                self.left = outputs[1]
                self.right = outputs[2]
                self.reverse = outputs[3]

    def Draw(self, screen, camera_x, camera_y, drawSensor = True):
        color = "black" if self.controlType in ['KEYS', 'AI'] else "red"
        if self.damaged:
            color = "white"
            
        # Draw the car relative to the camera
        pairs = [(p.get('x') - camera_x, p.get('y') - camera_y) for p in self.polygon]
        pygame.draw.polygon(screen, color, pairs)
        
        if self.controlType in ['KEYS', 'AI'] and drawSensor == True:
            self.sensor.Draw(screen, camera_x, camera_y)

    def CreatePolygon(self):
        points = []
        rad = math.hypot(self.width, self.height) / 2
        alpha = math.atan2(self.width, self.height)
        ang = math.radians(self.angle)
        
        points.append({'x': self.x - math.sin(ang - alpha) * rad, 'y': self.y - math.cos(ang - alpha) * rad})
        points.append({'x': self.x - math.sin(ang + alpha) * rad, 'y': self.y - math.cos(ang + alpha) * rad})
        points.append({'x': self.x - math.sin(math.pi + ang - alpha) * rad, 'y': self.y - math.cos(math.pi + ang - alpha) * rad})
        points.append({'x': self.x - math.sin(math.pi + ang + alpha) * rad, 'y': self.y - math.cos(math.pi + ang + alpha) * rad})
        
        return points
    
    def HandleInput(self):
        keys = pygame.key.get_pressed()
        self.forward = keys[pygame.K_UP] or keys[pygame.K_w]
        self.reverse = keys[pygame.K_DOWN] or keys[pygame.K_s]
        self.left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        self.right = keys[pygame.K_RIGHT] or keys[pygame.K_d]

    def Move(self, dt):
        if self.forward:
            self.speed += self.acceleration
        if self.reverse:
            self.speed -= self.acceleration
        
        if self.speed > self.maxspeed:
            self.speed = self.maxspeed
        if self.speed < -self.maxspeed / 2:
            self.speed = -self.maxspeed / 2
        
        if self.speed > 0:
            self.speed -= self.friction 
        elif self.speed < 0:
            self.speed += self.friction
        
        if abs(self.speed) < self.friction:
            self.speed = 0

        # Turn speed (degrees per second)
        ang_speed = 2
        if self.left:
            self.angle += ang_speed if not self.reverse else -ang_speed
        if self.right:
            self.angle -= ang_speed if not self.reverse else -ang_speed

        # True coordinate movement
        rad = math.radians(self.angle)
        self.x -= math.sin(rad) * self.speed 
        changey = math.cos(rad) * self.speed
        self.y -= changey
        self.distance += changey




    def assessDamage(self, borders, traffic):
        for i in range(len(borders)):
            if utils.polysIntersect(self.polygon, borders[i]):
                print('Hit border')
                return True
        for i in range(len(traffic)):
            if utils.polysIntersect(self.polygon, traffic[i].polygon):
                return True
        return False
    
    def DummyControls(self):
        mc = self.RefTomc
        # Teleport traffic if it gets too far behind or ahead
        distance = self.y - mc.y
        if distance > 1000:       # Too far behind
            self.y = mc.y - 1200  # Respawn ahead
        elif distance < -1500:    # Too far ahead
            self.y = mc.y + 800   # Respawn behind
