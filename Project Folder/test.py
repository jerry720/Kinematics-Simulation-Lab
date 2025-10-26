

# import sqlite3
# import datetime

# conn = sqlite3.connect('accounts.db')
# cur = conn.cursor()

# current = datetime.datetime.now()
# time_now = f'{current.year}-{current.month}-{current.day} {current.hour}:{current.minute}'

# command = '''
# INSERT INTO Simulations (Simulation_ID, Date_created, Simulation_name, Simulation_description, Email)
# VALUES (?, ?, ?, ?, ?)
# '''
# # cur.execute(command, (1, time_now, 'Atom Collision', 'Very cool collision!', '18jerryh@students-wbs.school'))
# # cur.execute(command, (2, time_now, 'Restitution Investigation', 'Kaboom', 'jennyfishcake@gmail.com'))

# command = '''
# INSERT INTO Objects (Object_ID, Radius, Position_x, Position_y, Velocity_x, Velocity_y, Acceleration_x, Acceleration_y, Restitution, Simulation_ID)
# VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
# '''
# cur.execute(command, (1, 10, 300, 250, -20, 30, -2, 3, 0.7, 1))
# cur.execute(command, (2, 25, 30, 70, 65, 80, 13, 16, 0.5, 1))
# cur.execute(command, (3, 8, 200, 781, 0, 0, 0, 0, 1, 2))

# conn.commit()
# conn.close()


import requests

BASE = "http://127.0.0.1:5000/"

# response_1 = requests.put(BASE + "account/"+'18jackc@students-wbs.school', {
#     'email': '18jackc@students-wbs.school',
#     'username': 'kaggle man',
#     'password': 'JustAnotherThrowAway123!!',
#     'salt': 'abc'
# })
# print(response_1.status_code, response_1.content)

# response_2 = requests.patch(BASE + "account/"+'18jackc@students-wbs.school', {
#     'username': 'Updated Username'
# })
# print(response_2.status_code, response_2.json())




# response_1 = requests.get(BASE+'simulation/email/18jerryh@students-wbs.school')
# print(response_1.json())

# response_2 = requests.put(BASE+'simulation/18jerryh@students-wbs.school',
#     {'simulation_id': 7, 'simulation_name': 'foo', 'date_created': 'bar', 
#      'simulation_description': 'baz', 'email': '18jerryh@students-wbs.school'})
# print(response_2.json())

# response_3 = requests.delete(BASE+'simulation/8')
# print(response_3.json())

# objects = [
#     {'radius': 20, 'position_x': 324, 'position_y': 103, 'velocity_x': 20, 'velocity_y': -40, 'acceleration': 5, 'restitution': 1, 'simulation_id': 1},
#     {'radius': 25, 'position_x': 830, 'position_y': 1000, 'velocity_x': 30, 'velocity_y': 0, 'acceleration': 5, 'restitution': 1, 'simulation_id': 1},
#     {'radius': 10, 'position_x': 102, 'position_y': 13, 'velocity_x': 10, 'velocity_y': 60, 'acceleration': 0, 'restitution': 1, 'simulation_id': 2},
#     {'radius': 43, 'position_x': 503, 'position_y': 123, 'velocity_x': 20, 'velocity_y': 40, 'acceleration': -0.25, 'restitution': 1, 'simulation_id': 3}
# ]

# for o in objects:
#     response_4 = requests.put(BASE+'object/1', o)
#     print(response_4.json())

# response_5 = requests.get(BASE+'object/4')
# print(response_5.json())

# response_6 = requests.put(BASE+'simulation/1', 
#     {
#         'simulation_name': 'cool simulation',
#         'date_created': '5-8-2020',
#         'simulation_description': 'No description',
#         'drag_coefficient': 0.7,
#         'gravity_x': -100,
#         'gravity_y': 0,
#         'email': '18jackc@students-wbs.school'
#     })
# print(response_6.json())


from ball import Ball
from pymunk import Vec2d
from sklearn.linear_model import LinearRegression
import numpy as np



class Validater:
    '''Velocity validator independent of the program.
    Modelling assumptions: Assuming constant acceleration.
    Only works on horizontally moving ball.
    '''

    def __init__(self, ball:Ball, num_readings:int):
        self.paused = False
        self.elapsed = 0
        self.stop_time = 5 # seconds until stop
        self.num_readings = num_readings # number of position readings allowed
        self.readings_done = 0 # keeps track of readings done
        self.ball = ball
        self.times = []
        self.position_readings = []
        self.acceleration = None
        self.initial_velocity = None

    def step(self, delta):
        if not self.paused: # only takes reading if not paused
            self.elapsed += delta
            if self.elapsed >= self.stop_time * (self.readings_done/self.num_readings):
                # perform a reading
                self.position_readings.append(self.ball.get_position()[0]) # get x-coordinate
                self.times.append(self.elapsed)
                self.readings_done += 1
                if self.readings_done >= self.num_readings:
                    self.paused = True
                    self.calculate()

    def calculate(self): # calculate acceleration and initial velocity
        times = np.array(self.times[:-1])
        velocities = [((self.position_readings[i+1]-self.position_readings[i]
                       )/(self.times[i+1]-self.times[i])) for i in range(len(self.position_readings)-1)]
        model = LinearRegression()
        model.fit(times.reshape(-1, 1), velocities)
        self.acceleration = model.coef_[0] # gradient is acceleration
        self.initial_velocity = velocities[0]








