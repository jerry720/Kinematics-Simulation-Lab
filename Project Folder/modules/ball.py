from .object import Object
from pymunk import Vec2d
import pymunk
import pygame


class Ball(Object):
    def __init__(self, space, surface, mass, radius, location:tuple):
        inertia = pymunk.moment_for_circle(mass, 0, radius)
        super().__init__(space, surface, moment=inertia)
        self.active = True
        self.radius = radius
        self.draw_radius = radius # radius taken into account zooming
        self.body.position = location
        self.shape = pymunk.Circle(self.body, self.radius)
        self.air_resistance = False
        self.body.mass = mass
        self.shape.friction = 0
        self.shape.elasticity = 0
        self.space.add(self.body, self.shape)

    def apply_air_resistance(self, drag_coefficient, dt):
        if self.air_resistance:
            # write_to_file(os.getcwd()+'/air_resistance/velocity_time.csv', (elapsed_time, ball.body.velocity.x, ball.body.velocity.y))

            # print(f"Velocity: {ball.body.velocity}")
            velocity = self.body.velocity # get current velocity
            speed = velocity.length # get velocity magnitude
            # work out drag force magnitude: F = k * v^2
            drag_force_magnitude = - drag_coefficient * speed
            # work out how much velocity should change by
            drag_velocity_change = drag_force_magnitude / self.body.mass * (dt)

            if speed > 0: # no drag when speed is 0 | use of MAX prevents ball from going backwards
                new_velocity = velocity.normalized() * max(0, speed + drag_velocity_change)
                self.body.velocity = new_velocity
    
    def draw(self, position): # position (word to screen converted) agrument required
        pygame.draw.circle(self.surface, pygame.Color('lightblue'), (position[0], position[1]), self.draw_radius)

    def delete(self):
        self.space.remove(self.body, self.shape)

    def __repr__(self):
        return f'{self.__class__.__name__}({self.space}, {self.surface}, {self.shape.mass}, {self.radius}, {self.get_position()})'
