import pygame
from utils import lerp

LenDash = 30
LenGap = 15

class RoadWithLanes:
    def __init__(self, x, width, lanes, top, bottom):
        self.x = x
        self.width = width
        self.lanes = lanes
        self.left = x - (width / 2)
        self.right = x + (width / 2)
        
        # Absolute World Coordinates for this Chunk
        self.top = top
        self.bottom = bottom

        topleft = {'x': self.left, 'y': self.top}
        bottomleft = {'x': self.left, 'y': self.bottom}
        topright = {'x': self.right, 'y': self.top}
        bottomright = {'x': self.right, 'y': self.bottom}

        self.borders = [[topleft, bottomleft], [topright, bottomright]]

    def draw(self, screen, camera_x, camera_y):
        # Draw road background for this chunk
        road_rect = pygame.Rect(self.left - camera_x, self.top - camera_y, self.width, self.bottom - self.top)
        pygame.draw.rect(screen, "gray", road_rect)

        for i in range(self.lanes + 1):
            lane_x = lerp(self.left, self.right, i / self.lanes) - camera_x
            if i == 0 or i == self.lanes:
                # Solid outer lines
                pygame.draw.line(screen, 'white', (lane_x, self.top - camera_y), (lane_x, self.bottom - camera_y), 5)
                continue
            
            # Draw Dashed inner lines
            self.drawDashedLines(screen, self.top, self.bottom, lane_x, camera_y)
            
    def drawDashedLines(self, screen, start, end, draw_x, camera_y):
        totalpackage = LenDash + LenGap
        currentTop = start
        while currentTop < end:
            start_pos = currentTop - camera_y
            end_pos = currentTop + LenDash - camera_y
            # Optimization: Only draw the dash if it is visible on the screen
            if start_pos < screen.get_height() and end_pos > 0:
                pygame.draw.line(screen, 'white', (draw_x, start_pos), (draw_x, end_pos), 5)
            currentTop += totalpackage
    
    def getLaneCenter(self, laneIndex):
        linewidth = self.width / self.lanes
        return self.left + linewidth / 2 + laneIndex * linewidth


    def GetLaneX(self,Li):
        
        lanewidth = self.width / self.lanes
        return self.left + (lanewidth * Li)