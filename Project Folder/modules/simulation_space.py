from .arrow import Arrow
from .ball import Ball
from .boundary import Boundary
from .data_writer import DataWriter
from pymunk import Vec2d
import random
import os
import pymunk
import pygame
from .trail import Trail

points_list = []


# objects created should use pymunk (normal) coordinates as a standard
class SimulationSpace:
    '''To instantiate, declare an instance and assign to variable.
    Call .initialize_window() and .run() methods.'''
    def __init__(self, width, height, root):
        pygame.init()
        pygame.font.init()
        self.root = root
        self.FPS = 25
        self.GRAVITY = (0, 0)
        self.drag_coefficient = 0.5
        self.elapsed_time = 0
        self.time_scale = 1.0
        self.WIDTH = width
        self.HEIGHT = height
        self.show_arrow = True
        self.COLLTYPE_DEFAULT = 0
        self.COLLTYPE_WALL = 1

        # for pan and zoom
        self.PAN_SPEED = 4
        self.LIGHT_GREY = (200, 200, 200)
        self.BLACK = (0, 0, 0)
        self.MAX_ZOOM = 5
        # load the pan and zoom tool image
        self.pan_and_zoom_img = pygame.image.load(fr'{os.path.dirname(__file__)}/images/pan_and_zoom.png')
        self.tool_position = (self.WIDTH-150, 15) # tool will always be at top right corner
        # create rectangular buttons for pan and zoom tool (statically programmed)
        self.left_button = pygame.Rect((self.tool_position[0]+12, self.tool_position[1]+45), (18, 20))
        self.right_button = pygame.Rect((self.tool_position[0]+68, self.tool_position[1]+45), (18, 20))
        self.up_button = pygame.Rect((self.tool_position[0]+40, self.tool_position[1]+14), (20, 18))
        self.down_button = pygame.Rect((self.tool_position[0]+40, self.tool_position[1]+80), (20, 18))
        self.zoom_in_button = pygame.Rect((self.tool_position[0]+100, self.tool_position[1]+28), (20, 20))
        self.zoom_out_button = pygame.Rect((self.tool_position[0]+100, self.tool_position[1]+63), (20, 20))
        # initial world and view settings
        self.offset_x, self.offset_y = 0.0, 0.0
        self.scale_x, self.scale_y = 1.0, 1.0
        self.start_pan_x, self.start_pan_y = 0.0, 0.0

        self.running = False
        self.run_physics = False
        self.clock = pygame.time.Clock()
        self.space = pymunk.Space()
        self.space.gravity = self.GRAVITY
        # this variable is a flag for stopping the motion of a particular ball
        self.ball_activated, self.previous_velocity = True, None

        self.handler_1 = self.space.add_collision_handler(self.COLLTYPE_DEFAULT, self.COLLTYPE_DEFAULT)
        self.handler_1.pre_solve = collision_ball_pre_solve
        self.handler_2 = self.space.add_collision_handler(self.COLLTYPE_DEFAULT, self.COLLTYPE_WALL)
        self.handler_2.pre_solve = collision_wall_pre_solve

    def initialize_window(self):
        self.display = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        # defining boundaries
        self.borders = []
        corner_coords = ((0, 0), (self.WIDTH, 0), (self.WIDTH, self.HEIGHT), (0, self.HEIGHT), (0, 0))
        for i in range(len(corner_coords)-1):
            border = Boundary(self.space, self.display, 3, corner_coords[i], corner_coords[i+1])
            self.borders.append(border)
            border.shape.collision_type = self.COLLTYPE_WALL
            border.shape.elasticity = 1

        # instantiating balls
        self.objects = {}
        mass_1, radius_1 = 4, 30
        mass_2, radius_2 = 2, 20
        location_1 = (random.randint(50, self.WIDTH-50), random.randint(50, self.HEIGHT-50))
        location_2 = (random.randint(50, self.WIDTH-50), random.randint(50, self.HEIGHT-50))
        self.objects[1] = Ball(self.space, self.display, mass_1, radius_1, location_1)
        self.objects[2] = Ball(self.space, self.display, mass_2, radius_2, location_2)
        self.objects[1].body.velocity = (40+random.random()*30, 40+random.random()*30) # velocity between 20 and 50
        self.objects[1].body.acceleration = 0
        self.objects[1].shape.e = 1
        self.objects[2].shape.e = 1
        self.objects[1].shape.collision_type = self.COLLTYPE_DEFAULT
        self.objects[2].shape.collision_type = self.COLLTYPE_DEFAULT

        for obj in self.objects.values(): # attach a velocity arrow to each object
            obj.body.arrow = Arrow((255, 0, 0), Vec2d(*obj.body.velocity), self.HEIGHT)

        # forcing a collision on start-up
        self.objects[2].body.velocity = Vec2d(self.objects[1].body.velocity[0]+(self.objects[1].body.position[0]-self.objects[2].body.position[0])/2, 
                            self.objects[1].body.velocity[1]+(self.objects[1].body.position[1]-self.objects[2].body.position[1])/2)
        # instantiating file write object
        self.writer = DataWriter('data', ['time', 'displacement_x', 'displacement_y'], self.FPS, 10)

        # special surface that can handle different opacities - for trail
        self.layer = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        self.trail = Trail(self.display, self.layer, self.objects[1], 50, 4)
        self.trail.colour = (173, 216, 230)

    def run(self):
        global points_list
        panning = False
        self.running = True
        dragging = False
        delta = (0, 0)
        while self.running: # event loop
            self.display.fill((255, 255, 255)) # clearing the display
            self.draw_grid()
            mouse_pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.start_pause() # toggle running state
                    elif event.key == pygame.K_LEFT:
                        self.slow_down()
                    elif event.key == pygame.K_RIGHT:
                        self.speed_up()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if (event.button == 1):  # Left mouse button
                        # check if user has clicked on a circle object
                        obj_position = self.objects[1].body.position
                        obj_position = obj_position.x-self.offset_x, obj_position.y+self.offset_y
                        # pygame.draw.circle(self.display, (255, 0, 0), self.flip_y(obj_position), 10)
                        converted_mouse_pos = self.flip_y(mouse_pos)
                        if ((converted_mouse_pos[0]-obj_position[0])**2 + (converted_mouse_pos[1]-obj_position[1])**2)**0.5 < self.objects[1].draw_radius:
                            print('Object 1 has been pressed.')
                            dragging = True
                            delta = (mouse_pos[0]-obj_position[0]-self.offset_x, self.HEIGHT-mouse_pos[1]-obj_position[1]+self.offset_y)
                        # check if user has clicked a pan button
                        elif self.left_button.collidepoint(*mouse_pos):
                            pan_direction, pan_type = 'left', 'button'
                            panning = True
                        elif self.right_button.collidepoint(*mouse_pos):
                            pan_direction, pan_type = 'right', 'button'
                            panning = True
                        elif self.up_button.collidepoint(*mouse_pos):
                            pan_direction, pan_type = 'up', 'button'
                            panning = True
                        elif self.down_button.collidepoint(*mouse_pos):
                            pan_direction, pan_type = 'down', 'button'
                            panning = True
                        elif self.zoom_in_button.collidepoint(*mouse_pos):
                            # zoom centered around the middle of screen
                            world_x, world_y = self.screen_to_world(self.WIDTH//2, self.HEIGHT//2)
                            self.scale_x *= 1.1
                            self.scale_y *= 1.1
                            new_world_x, new_world_y = self.screen_to_world(self.WIDTH//2, self.HEIGHT//2)
                            # change the radius of the objects
                            for obj in self.objects.values():
                                obj.draw_radius *= 1.1
                                obj.body.arrow.zoom *= 1.1
                            self.offset_x += world_x - new_world_x
                            self.offset_y += world_y - new_world_y
                        elif self.zoom_out_button.collidepoint(*mouse_pos):
                            world_x, world_y = self.screen_to_world(self.WIDTH//2, self.HEIGHT//2)
                            self.scale_x *= 0.9
                            self.scale_y *= 0.9
                            new_world_x, new_world_y = self.screen_to_world(self.WIDTH//2, self.HEIGHT//2)
                            # change the radius of the objects
                            for obj in self.objects.values():
                                obj.draw_radius *= 0.9
                                obj.body.arrow.zoom *= 0.9
                            self.offset_x += world_x - new_world_x
                            self.offset_y += world_y - new_world_y
                        else: # panning by left mouse click
                            pan_type = 'left-click'
                            panning = True
                            start_pan_x, start_pan_y = mouse_pos # used to keep track of previous mouse clicks
                elif event.type == pygame.MOUSEBUTTONUP:
                    panning = False
                    if (event.button == 1 and dragging):
                        self.objects[1].body.position = [mouse_pos[0]-delta[0], self.HEIGHT-mouse_pos[1]-delta[1]]
                        delta = (0, 0)
                        dragging = False

                elif event.type == pygame.MOUSEMOTION:
                    if panning and pan_type == 'left-click':
                        mouse_x, mouse_y = mouse_pos
                        delta_x = (mouse_x - start_pan_x) / self.scale_x
                        delta_y = (mouse_y - start_pan_y) / self.scale_y
                        self.offset_x -= delta_x
                        self.offset_y -= delta_y
                        start_pan_x, start_pan_y = mouse_x, mouse_y
                # zooming
                elif event.type == pygame.MOUSEWHEEL:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    world_mouse_x, world_mouse_y = self.screen_to_world(mouse_x, mouse_y)
                    if event.y > 0 and self.scale_x < (self.MAX_ZOOM):  # scroll up to zoom in
                        self.scale_x *= 1.1
                        self.scale_y *= 1.1
                        # change the radius of the objects
                        for obj in self.objects.values():
                            obj.draw_radius *= 1.1
                            obj.body.arrow.zoom *= 1.1
                    elif event.y < 0 and self.scale_x > (1/self.MAX_ZOOM): # scroll down to zoom out
                        self.scale_x *= 0.9
                        self.scale_y *= 0.9
                        for obj in self.objects.values():
                            obj.draw_radius *= 0.9
                            obj.body.arrow.zoom *= 0.9
                    new_world_mouse_x, new_world_mouse_y = self.screen_to_world(mouse_x, mouse_y)
                    # change the offset so that the zoom is centered at the mouse position
                    self.offset_x += world_mouse_x - new_world_mouse_x
                    self.offset_y += world_mouse_y - new_world_mouse_y

            if panning and pan_type == 'button':
                if pan_direction == 'left':
                    self.offset_x += -self.PAN_SPEED
                elif pan_direction == 'right':
                    self.offset_x += self.PAN_SPEED
                elif pan_direction == 'up':
                    self.offset_y += -self.PAN_SPEED
                elif pan_direction == 'down':
                    self.offset_y += self.PAN_SPEED

            # drawing the pan and zoom tool
            self.display.blit(self.pan_and_zoom_img, self.tool_position)

            # drawing objects in simulation space
            for border in self.borders:
                border.draw(self.world_to_screen(*self.flip_y(border.location_1)), 
                            self.world_to_screen(*self.flip_y(border.location_2)))
            for key in self.objects:
                obj = self.objects.get(key)
                if dragging and key == 1:
                    obj.body.position = (mouse_pos[0]-delta[0], self.HEIGHT-mouse_pos[1]-delta[1])
                obj.draw(self.world_to_screen(*self.flip_y(obj.get_position())))
                if self.show_arrow:
                    obj.body.arrow.draw(self.display, self.world_to_screen(*self.flip_y(obj.get_position())), obj.body.velocity)
            if points_list: # drawing LOC, common tangents and normals
                for line in points_list: # line is a 2D dataset containing 2 points
                    pygame.draw.aaline(self.display, (150, 150, 150), self.world_to_screen(*self.flip_y(line[0])), self.world_to_screen(*self.flip_y(line[1])))

            if self.run_physics:
                time_difference = 1/self.clock.get_fps()
                self.space.step(time_difference*self.time_scale)
                # applying acceleration and air-resistance to each object
                for obj in self.objects.values():
                    obj.accelerate(time_difference)
                    if not dragging:
                        obj.apply_air_resistance(self.drag_coefficient, time_difference)
                self.elapsed_time += time_difference*self.time_scale
                # write data to csv file
                self.writer.step(
                    self.elapsed_time, 
                    self.objects[1].body.position.x, 
                    self.objects[1].body.position.y)

            self.display_info(self)
            self.display.blit(self.layer, (0, 0)) # BLock-Image-Tranfer the surface
            # self.trail.update()
            # self.trail.draw(self.HEIGHT, self.layer)
            self.update_tkinter(self.root)
            pygame.display.update()
            self.clock.tick(self.FPS)
    pygame.quit()

    def flip_y(self, point): # converting pymunk coords to pygame standard for display
        return (point[0], self.HEIGHT-point[1])

    def world_to_screen(self, world_x, world_y):
        screen_x = int((world_x - self.offset_x) * self.scale_x)
        screen_y = int((world_y - self.offset_y) * self.scale_y)
        return screen_x, screen_y

    def screen_to_world(self, screen_x, screen_y):
        world_x = screen_x / self.scale_x + self.offset_x
        world_y = screen_y / self.scale_y + self.offset_y
        return world_x, world_y
    
    def start_pause(self):
        self.run_physics = not self.run_physics

    def change_ball_state(self, body_obj:pymunk.Body):
        if self.ball_activated:
            self.previous_velocity = body_obj.velocity
            body_obj.velocity = (0, 0)
            self.space.gravity = (0, 0)
        else:
            body_obj.velocity = self.previous_velocity
            self.space.gravity = self.GRAVITY
        self.ball_activated = not self.ball_activated

    def slow_down(self):
        if self.time_scale > 0.5:
            self.time_scale -= 0.1
    
    def speed_up(self):
        if self.time_scale < 1.5:
            self.time_scale += 0.1

    # drawing the lines that make up the coordinate axes
    def draw_grid(self):
        # drawing a grid with square side-length 1/10th of width
        square_length = round(self.WIDTH / 10)  # square length
        for i in range(11):        
            start, end = self.world_to_screen(i*square_length, 0), self.world_to_screen(i*square_length, self.HEIGHT)
            if (start[0] < 0) or (start[0] > self.WIDTH):
                continue
            pygame.draw.line(self.display, self.LIGHT_GREY, start, end) # drawing vertical lines
        for j in range(round(self.HEIGHT/square_length) + 1):
            start, end = self.world_to_screen(0, j*square_length), self.world_to_screen(self.WIDTH, j*square_length)
            if (start)[1] < 0 or (start[1] > self.HEIGHT):
                continue
            pygame.draw.line(self.display, self.LIGHT_GREY, start, end) # drawing horizontal lines

    @classmethod
    def display_info(cls, game_instance):
        font = pygame.font.Font(None, 18)
        txt_colour = (0, 0, 0)
        text = f'''
                FPS: {str(round(game_instance.clock.get_fps()))}
                Press <SPACE> to start/pause: Currently {'running' if game_instance.run_physics else 'paused'}
                Time-Step: {round(game_instance.time_scale, 2)}x
                '''
        text_surfaces = cls.render_text(game_instance, text, font, txt_colour)
        y = 5
        for text_surface in text_surfaces:
            game_instance.display.blit(text_surface, (5, y))
            y += 10

    @classmethod
    def render_text(cls, game_instance, text, font, colour:tuple):
        surfaces = []
        for line in text.split('\n'):
            text_surface = font.render(line, True, colour)
            surfaces.append(text_surface)
        return surfaces
    
    def update_tkinter(self, master):
        pass # empty method to be replaced
    
    def close(self):
        self.running = False
    


def collision_ball_pre_solve(arbiter, space, data):
    global location, points_list
    shape_1, shape_2 = arbiter.shapes
    body_1, body_2 = shape_1.body, shape_2.body
    pos_1, pos_2 = body_1.position, body_2.position
    try:
        # getting unit vectors parallel and perpendicular line of centers
        loc_unit_vector = Vec2d(pos_2.x-pos_1.x, pos_2.y-pos_1.y).normalized()
        tangent_unit_vector = Vec2d(pos_1.y-pos_2.y, pos_2.x-pos_1.x).normalized()
    except ZeroDivisionError: pass

    # seperate balls to ensure no overlap
    vector_difference = pos_2 - pos_1
    dist_centers = vector_difference.length
    pen_depth = shape_1.radius + shape_2.radius - dist_centers
    if pen_depth > 0: # overlapping
        # seperate along line of centers
        movement_vector = (pen_depth * loc_unit_vector) / 2
        body_1.position = pos_1 - movement_vector
        body_2.position = pos_2 + movement_vector

    # the dot product gives the projection of one vector onto another
    # resolving the collision: a.b = |a||b|cos(theta)
    e = shape_1.e # getting the restitution coefficient
    m1, m2 = body_1.mass, body_2.mass
    u1_parallel = (body_1.velocity.dot(loc_unit_vector))*loc_unit_vector # for the first ball
    u2_parallel = (body_2.velocity.dot(loc_unit_vector))*loc_unit_vector # for the second ball
    # perpendicular components are not affected by the impulse
    u1_perpendicular = body_1.velocity - u1_parallel
    u2_perpendicular = body_2.velocity - u2_parallel
    
    # calculating parallel components of both objects using momentum and restitution
    v1_parallel = (m1*u1_parallel+m2*u2_parallel-m2*e*(u1_parallel-u2_parallel)) / (m1+m2)
    v2_parallel = e * (u1_parallel - u2_parallel) + v1_parallel

    # combining vectors
    v1_resultant = v1_parallel + u1_perpendicular
    v2_resultant = v2_parallel + u2_perpendicular
    body_1.velocity = v1_resultant
    body_2.velocity = v2_resultant

    points_list = []
    contact_point = arbiter.contact_point_set.points[0].point_a # drawing visualization lines
    location = contact_point
    # calculate the two endpoints of the common tangent
    points_list.append((
        contact_point + max(shape_1.radius, shape_2.radius)*tangent_unit_vector*4/3, 
        contact_point - max(shape_1.radius, shape_2.radius)*tangent_unit_vector*4/3
    ))
    # calculate the two endpoints of the common tangent
    points_list.append((
        contact_point + max(shape_1.radius, shape_2.radius)*loc_unit_vector*5/2, 
        contact_point - max(shape_1.radius, shape_2.radius)*loc_unit_vector*5/2
    ))
    return False # preventing physics engine from solving this collision


def collision_wall_pre_solve(arbiter, space, data):
    shape_1, shape_2 = arbiter.shapes
    body_1 = shape_1.body
    try: # shape_2 is the line segment
        normal_unit_vector = Vec2d(shape_2.a.y-shape_2.b.y, shape_2.b.x-shape_2.a.x).normalized()
    except ZeroDivisionError: pass

    # seperate balls to ensure no overlap
    # obtaining a contact point
    vector_1 = body_1.position - shape_2.a # vector from first point on line to center of circle
    vector_2 = shape_2.b - shape_2.a # vector representation of the line segment
    contact_point = shape_2.a + (vector_1.dot(vector_2) / vector_2.length) * vector_2.normalized()
    vector_difference = body_1.position - contact_point
    pen_depth = shape_1.radius - vector_difference.length
    if pen_depth > 0: # circle and line overlapping
        body_1.position += pen_depth * normal_unit_vector

    # resolving collision
    e = shape_1.e
    velocity = body_1.velocity
    u_parallel = (velocity.dot(normal_unit_vector))*normal_unit_vector
    v_perpendicular = velocity-u_parallel
    v_parallel = e * -u_parallel
    v_resultant = v_parallel + v_perpendicular
    body_1.velocity = v_resultant
    return False



if __name__ == '__main__':
    # should be created last because this class contains the loop
    sim = SimulationSpace(600, 600, None)
    sim.initialize_window()
    sim.run()



            



