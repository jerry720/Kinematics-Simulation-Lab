from modules import SimulationSpace, points_list, collision_ball_pre_solve, collision_wall_pre_solve
from modules import User, AccountManager
from modules import ToggledFrame
from modules import Collection
from modules import Arrow
from modules import Ball
from PIL import ImageTk, Image
from pymunk import Vec2d
import warnings
from tkinter import ttk
import tkinter as tk
import pygame
import requests
import random
import os
from tkinter import messagebox

warnings.filterwarnings("ignore")
BASE = "http://127.0.0.1:5000/"


def initialize(instance, master, logged_in=False): # instance is an instance of the User class
    '''Initializes the simulation window once logged in.
    '''
    global img_label # background image is global since it has to be accessed in the account manager class
    global all_attrs # an iterable holding the current values of the input box
    global drag_coefficient, gravity

    def change_focus(event):
        event.widget.focus_set()

    def update_data_func():
        print('data is being updated')

    def change_state(sim):
        if sim.running:
            sim.start_pause()

    def change_sim_speed(sim, keyword):
        if keyword == 'slow':
            sim.slow_down()
        elif keyword == 'fast':
            sim.speed_up()

    def change_drag(sim, button_obj):
        if button_obj.cget('text') == 'True':
            button_obj.configure(text='False')
            for obj in sim.objects.values():
                obj.air_resistance = False
        else:
            button_obj.configure(text='True')
            for obj in sim.objects.values():
                obj.air_resistance = True
    
    def change_velocity_arrows(sim, button_obj):
        if button_obj.cget('text') == 'True':
            button_obj.configure(text='False')
            sim.show_arrow = False # disable velocity arrow
        else:
            button_obj.configure(text='True')
            sim.show_arrow = True # enable velocity arrows

    def change_gravity(sim, gravity_value:str):
        gravity_value = Vec2d(*tuple(map(lambda _: round(float(_)), 
                                         gravity_value.strip()[1:-1].split(', '))))# converting to a vec2d format
        sim.space.gravity = gravity_value

    def update_environmental_variables(sim):
        value = field_2.get()
        sim.drag_coefficient = float(value.strip())
        value = field_3.get()
        change_gravity(sim, value.strip())

    def get_update_func(sim, text_vars): # sim is an instsance of simulation space
        # get data from simulation space and display in tkinter
        # if lengths don't match, excess values are ignored by zip()
        for obj, input_box in zip(sim.objects.values(), text_vars):
            input_box['Mass'].set(str(obj.body.mass))
            input_box['Radius'].set(str(obj.shape.radius))
            input_box['Restitution'].set(str(obj.shape.e))
            input_box['Position'].set(f'({str(round(obj.body.position.x))}, {str(round(obj.body.position.y))})')
            input_box['Velocity'].set(f'({str(round(obj.body.velocity.x))}, {str(round(obj.body.velocity.y))})')
            input_box['Acceleration'].set(f'{str(round(obj.body.acceleration, 2))}')

    def set_update_func(sim, text_vars):
        '''Change simulation using data in input boxes.
           text_vars: [{'Mass': <tk.Entry>, 'Radius': <tk.Entry>, 'Restitution': <tk.Entry>, etc..}, {etc...}]'''
        # input validation needed in this section
        for obj, input_box in zip(sim.objects.values(), text_vars): # looping over each object
            if not ((input_box['Velocity'].get().strip()[1:-1].split(', ')[0].replace('.', '').isdigit(), 
                    ) and abs(int(input_box['Velocity'].get().strip()[1:-1].split(', ')[0])) < 1000
                    and abs(int(input_box['Velocity'].get().strip()[1:-1].split(', ')[1])) < 1000):
                messagebox.showerror('Invalid Input', 
                                     '''Velocity must <float> type vector form and 
                                     each component must not have a value exceeding 1000.''')
                return # disabling setting velocity for this object

            obj.body.mass = round(float(input_box['Mass'].get()), 2)
            obj.shape.unsafe_set_radius(round(float(input_box['Radius'].get())))
            obj.draw_radius = round(float(input_box['Radius'].get())*sim.scale_x) # physically change the size of the ball
            obj.shape.e = round(float(input_box['Restitution'].get()), 2)
            obj.body.position = Vec2d(*tuple(map(lambda _: round(float(_)), 
                                                 input_box['Position'].get().strip()[1:-1].split(', '))))
            obj.body.velocity = Vec2d(*tuple(map(lambda _: round(float(_)), 
                                                 input_box['Velocity'].get().strip()[1:-1].split(', '))))
            obj.body.acceleration = round(float(input_box['Acceleration'].get()), 2)
        update_environmental_variables(sim)

    def add_object(sim):
        location_1 = (random.randint(50, sim.WIDTH-50), random.randint(50, sim.HEIGHT-50))
        new_ball = Ball(sim.space, sim.display, 3, 20, location_1)
        new_ball.body.velocity = (40+random.random()*30, 40+random.random()*30)
        new_ball.shape.e = 1
        new_ball.shape.collision_type = 0
        new_ball.acceleration = 0
        new_ball.body.arrow = Arrow((255, 0, 0), Vec2d(*new_ball.body.velocity), sim.HEIGHT)
        sim.objects[max(sim.objects.keys())+1] = new_ball


    img_label.destroy()
    instance.root.attributes('-fullscreen', False)
    if logged_in: instance.root.geometry('700x750+5+5')
    else: instance.root.geometry('600x750+5+5')
    instance.root.update()
    instance.control_panel = tk.LabelFrame(master, text='Control Panel')
    instance.control_panel.grid(row=0, column=1)
    # creating start - stop buttons, speed up - slow down buttons
    instance.top_buttons = tk.Frame(instance.control_panel)
    instance.top_buttons.grid(row=0, column=0)
    rel_path = f'{os.path.dirname(__file__)}/modules/images/start_stop.png'
    start_stop_img = ImageTk.PhotoImage(Image.open(rel_path).resize((45, 45)))
    start_stop_btn = tk.Button(instance.top_buttons, borderwidth=1, image=start_stop_img, command=lambda:change_state(instance.sim_window))
    start_stop_btn.grid(row=0, column=1)
    rel_path = f'{os.path.dirname(__file__)}/modules/images/slow_down.png'
    slow_down_img = ImageTk.PhotoImage(Image.open(rel_path).resize((40, 40)))
    slow_down_btn = tk.Button(instance.top_buttons, borderwidth=0, image=slow_down_img, command=lambda:change_sim_speed(instance.sim_window, 'slow'))
    slow_down_btn.grid(row=0, column=0)
    rel_path = f'{os.path.dirname(__file__)}/modules/images/speed_up.png'
    speed_up_img = ImageTk.PhotoImage(Image.open(rel_path).resize((40, 40)))
    speed_up_btn = tk.Button(instance.top_buttons, borderwidth=0, image=speed_up_img, command=lambda:change_sim_speed(instance.sim_window, 'fast'))
    speed_up_btn.grid(row=0, column=2)

    rel_path = f'{os.path.dirname(__file__)}/modules/images/tab_bg_1.png'
    tab_background = ImageTk.PhotoImage(Image.open(rel_path).resize((200, 30)))
    all_attrs = [] # list of dictionaries holding references to entry boxes
    for i in range(2, 4): # create 2 toggled menus
        instance.control = ToggledFrame(instance.control_panel, text=f'Object {i-1}', image=tab_background, width=65)
        instance.control.grid(row=i-1, column=0)
        variables = (('Mass', 'Position'), ('Radius', 'Velocity'), ('Restitution', 'Acceleration'))
        obj_dict = {}
        for j in range(len(variables)):
            # creating input boxes whose values can be changed during runtime
            tk.Label(instance.control.sub_frame, text=f'{variables[j][0]}: ').grid(row=j, column=0)
            content_1 = tk.StringVar()
            field = ttk.Entry(instance.control.sub_frame, textvariable=content_1)
            field.grid(row=j, column=1)
            tk.Label(instance.control.sub_frame, text=f'{variables[j][1]}: ').grid(row=j, column=2)
            content_2 = tk.StringVar()
            field_1 = ttk.Entry(instance.control.sub_frame, textvariable=content_2)
            field_1.grid(row=j, column=3)
            obj_dict[variables[j][0]] = content_1
            obj_dict[variables[j][1]] = content_2
        all_attrs.append(obj_dict)
    environmental_control = ToggledFrame(instance.control_panel, text='Environmental Variables', image=tab_background, width=65)
    environmental_control.grid(row=i, column=0)
    ttk.Label(environmental_control.sub_frame, text='Viscous Drag (ON/OFF): ').grid(row=0, column=0)
    drag_state = tk.Button(environmental_control.sub_frame, 
                           text='False', padx=5,  
                           command=lambda:change_drag(instance.sim_window, drag_state))
    drag_state.grid(row=0, column=1)
    tk.Label(environmental_control.sub_frame, text='        ').grid(row=0, column=2)
    ttk.Label(environmental_control.sub_frame, text='Drag Coefficient: ').grid(row=0, column=3)
    drag_coefficient = tk.StringVar()# textvariable for drag coefficient
    field_2 = ttk.Entry(environmental_control.sub_frame, textvariable=drag_coefficient)
    field_2.grid(row=0, column=4)
    field_2.insert(0, str(instance.sim_window.drag_coefficient))
    tk.Label(environmental_control.sub_frame, text='Velocity Arrows').grid(row=1, column=0)
    velocity_arrows = tk.Button(environmental_control.sub_frame, 
                                text='True', padx=5, 
                                command=lambda:change_velocity_arrows(instance.sim_window, velocity_arrows))
    velocity_arrows.grid(row=1, column=1)
    tk.Label(environmental_control.sub_frame, text='        ')
    tk.Label(environmental_control.sub_frame, text='Gravity: ').grid(row=1, column=3)
    gravity = tk.StringVar()
    field_3 = ttk.Entry(environmental_control.sub_frame, textvariable=gravity)
    field_3.insert(0, str(instance.sim_window.GRAVITY))
    field_3.grid(row=1, column=4)
    ttk.Button(environmental_control.sub_frame, 
               text='Update Environmental Variables', 
               command=lambda:update_environmental_variables(instance.sim_window)).grid(row=2, column=0, columnspan=5)

    instance.update_buttons_frame = tk.Frame(instance.control_panel)
    instance.update_buttons_frame.grid(row=4, column=0)
    get_update = tk.Button(instance.update_buttons_frame, text='Update Data', command=lambda:get_update_func(instance.sim_window, all_attrs))
    get_update.grid(row=0, column=0)
    set_update = tk.Button(instance.update_buttons_frame, text='Commit Changes', command=lambda:set_update_func(instance.sim_window, all_attrs))
    set_update.grid(row=0, column=1)

    plotter_container = ToggledFrame(instance.control_panel, text='Graph', image=tab_background, width=65)
    plotter_container.toggle()
    plotter_container.grid(row=10, column=0, columnspan=2)
    Collection(plotter_container.sub_frame)

    add_button = tk.Button(instance.control_panel, text='Add new object', command=lambda:add_object(instance.sim_window))
    add_button.grid(row=11, column=0, columnspan=2)
        
    root.bind_all('<Button>', change_focus) # unfocus mouse cursor from entry box when not using it
    instance.root.bind('<Return>', update_data_func)
    instance.sim_window.initialize_window()
    get_update_func(instance.sim_window, all_attrs)
    instance.sim_window.run()

    


def update_tkinter(master):
    master.update()


def load_simulation(event):
    '''Load data to simulation space after user selects simulation.
    '''
    number = event.widget.number
    current_simulation = user.simulation_mapping[number] # getting simulation 
    # making api call - left join 'Object' entity on to 'Simulation'
    result = requests.get(f"{BASE}object/{current_simulation['simulation_id']}").json()
    if not result: return # no objects found for given simulation - do nothing
    # set environmental variables
    simulation.space.gravity = Vec2d(float(result[0]['gravity_x']), float(result[0]['gravity_y']))
    simulation.drag_coefficient = float(result[0]['drag_coefficient'])
    for obj, obj_data in zip(simulation.objects.values(), result): # getting data for each object
        obj.shape.unsafe_set_radius(obj_data['radius'])
        obj.draw_radius = round(obj_data['radius'] * simulation.scale_x)
        obj.body.position = Vec2d(obj_data['position_x'], obj_data['position_y'])
        obj.body.velocity = Vec2d(obj_data['velocity_x'], obj_data['velocity_y'])
        obj.acceleration = obj_data['acceleration']
        obj.shape.e = obj_data['restitution']
    # changing the values in the input boxes
    for obj, input_box in zip(simulation.objects.values(), all_attrs):
        input_box['Mass'].set(str(obj.body.mass))
        input_box['Radius'].set(str(obj.shape.radius))
        input_box['Restitution'].set(str(obj.shape.e))
        input_box['Position'].set(f'({str(round(obj.body.position.x))}, {str(round(obj.body.position.y))})')
        input_box['Velocity'].set(f'({str(round(obj.body.velocity.x))}, {str(round(obj.body.velocity.y))})')
        input_box['Acceleration'].set(f'{str(round(obj.body.acceleration, 2))}')
    drag_coefficient.set(result[0]['drag_coefficient'])
    gravity.set(f"({result[0]['gravity_x']}, {result[0]['gravity_y']})")    




root = tk.Tk()
root.resizable(False, False)
root.attributes('-fullscreen', True)
root.configure(bg='black')
root.update() # updating the root window to get the dimentions

bg_dimentions = (root.winfo_width()-5, root.winfo_height()-30) # configuring to screen size
img = ImageTk.PhotoImage(Image.open(fr'{os.path.dirname(__file__)}/modules/images/background.png').resize(bg_dimentions))
img_label= tk.Label(root, image=img)
img_label.grid(row=0, padx=0, pady=0)
root.configure(bg=root.cget('bg'))


simulation = SimulationSpace(800, 700, root)
simulation.update_tkinter = update_tkinter
user = User(root, simulation) # passing a reference to the simulation
user.on_login_callback = initialize
user.load_simulation_callback = load_simulation

root.mainloop()


