from pymunk import Vec2d
import pymunk


class Object:
    def __init__(self, space, surface, **kwargs):
        self.space = space
        self.surface = surface
        self.body = pymunk.Body(**kwargs)
        self.body.acceleration = 0
        self.body.accelerate = self.accelerate # extra method
    
    def get_position(self):
        return tuple(map(int, self.body.position))
    
    def accelerate(self, dt):
        velocity_unit = self.body.velocity.normalized()
        self.body.velocity += dt * self.body.acceleration * velocity_unit