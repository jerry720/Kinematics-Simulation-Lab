from pymunk import Vec2d
import math
import pygame

class Arrow:
    def __init__(self, colour, initial_velocity:Vec2d, win_height):
        self.win_height = win_height # height of the master window
        self.scale_factor = 1.3
        self.colour = colour
        self.length = 60 # dynamic
        self.width = 30 # constant
        self.zoom = 1
        assert isinstance(self.colour, (tuple, pygame.Color)), 'Colour must be compatible with Pygame.'
        self.create_arrow(initial_velocity)

    def flip_y(self, coords):
        return (round(coords[0]), round(self.win_height-coords[1]))

    def create_arrow(self, velocity:Vec2d):
        # the size of the arrow is directly proportional to the velocity
        magnitude = velocity.length
        self.length = round(magnitude * self.scale_factor)
        
        self.arrow = pygame.Surface((self.length, self.width+1))
        self.arrow.fill((255, 255, 255))
        # drawing arrow head
        pygame.draw.line(self.arrow, self.colour, 
                        (self.length-round(self.width/2), 0), 
                        (self.length, round(self.width/2)), width=4)
        pygame.draw.line(self.arrow, self.colour, 
                        (self.length-round(self.width/2), self.width), 
                        (self.length, round(self.width/2)), width=4)
        # drawing arrow body
        pygame.draw.line(self.arrow, self.colour, 
                        (0, round(self.width/4)), 
                        (self.length-round(self.width/4), round(self.width/4)), width=2)
        pygame.draw.line(self.arrow, self.colour, 
                        (0, round(self.width/4*3)), 
                        (self.length-round(self.width/4), round(self.width/4*3)), width=2)
        # make surface transparent
        self.arrow.set_colorkey((255, 255, 255))
    
    def draw(self, canvas, position:tuple, velocity:Vec2d):
        self.create_arrow(velocity)
        # stretch arrow along x and y axis
        scaled = pygame.transform.scale(self.arrow, (self.length*self.zoom, self.width*self.zoom))
        # deal with arrow orientation
        angle = math.degrees(math.atan2(velocity.y, velocity.x))
        # arrow_pos = Vec2d(*position) + (2/3) * self.length * velocity.normalized()
        rotated = pygame.transform.rotate(scaled, angle)
        new_rect = rotated.get_rect(center=position)
        canvas.blit(rotated, new_rect)
