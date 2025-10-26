from .object import Object
import pymunk
import pygame


class Boundary(Object): # a static body
    body_thickness = 0.1 # this is the thickness of the simulation body

    # each object will take the space and surface parameters and granted full control
    def __init__(self, space, surface, thickness, location_1:tuple, location_2:tuple):
        super().__init__(space, surface)
        self.thickness = thickness
        self.location_1 = location_1
        self.location_2 = location_2
        self.body = pymunk.Body(body_type=pymunk.Body.STATIC)
        self.shape = pymunk.Segment(self.body, location_1, location_2, Boundary.body_thickness)
        self.shape.elasticity = 1
        self.space.add(self.body, self.shape)

    def draw(self, location_1, location_2):
        pygame.draw.line(self.surface, (0, 0, 255), 
                        location_1, location_2, self.thickness)