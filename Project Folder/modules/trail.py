from collections import deque
from .object import Object
import numpy
import pygame


class Trail(Object):
    def __init__(self, space, surface, ball_obj, trail_length, trail_quality):
        super().__init__(space, surface)
        self.trail_length = trail_length
        self.trail_quality = trail_quality
        # defining constants
        self.BALL_ALPHA = 255 # setting ball to max brightness, alpha means the opacity
        self.BALL_RADIUS = ball_obj.radius

        # this queue stores the past positions of the ball 
        self.position_queue = deque()
        self.opacities = list(map(int, numpy.linspace(10, 0.5*self.BALL_ALPHA, self.trail_length).tolist()))
        self.count = 0
        self.ball_obj = ball_obj
        self.colour = (0, 0, 255) # must be in RGB format
        
    def draw(self, win_height, layer):
        # draw a trail, which is made up of more balls of different opacities
        for coordinate, opacity in zip(self.position_queue, self.opacities):
            colour_with_alpha = tuple(list(self.colour)+[opacity]) # adding opacity to RGB colour value
            pygame.draw.circle(layer, colour_with_alpha, 
                               self.flip_y(tuple(coordinate), win_height), self.BALL_RADIUS)

    def update(self):
        # adding ball coordinates to the queue
        if self.count > self.trail_quality:
            self.count = 0 # reset the count
            self.position_queue.append(self.ball_obj.get_position())
        if len(self.position_queue) > self.trail_length:
            self.position_queue.popleft()   
        self.count += 1 

    def flip_y(self, coord, win_height):
        return (int(coord[0]), int(win_height-coord[1]))