from .info import information, requirements
from .custom_widgets import HamburgerMenu, ToggledFrame, VerticalScrolledFrame
from functools import partial
from tkinter import ttk
from tkinter import *
from PIL import ImageTk, Image
from .themes import Style
import datetime
import hashlib
import os
import random
import requests
import string
import sqlite3
import re


BASE = "http://127.0.0.1:5000/"


# this is a class containing functionality (methods) for security
class Hashing:
    def __init__(self):
        sha256 = hashlib.sha256() # initilizing sha256 class

    # hashing the password to prevent sql-injection
    def hash_password(self, text):
        hashed_password = hashlib.sha256(text.encode())
        return hashed_password.hexdigest() # this is the comparison hex value

    # for simplicity, generates a 3 lowercase-letter salt
    def gen_salt(self):
        return ''.join(random.choices(string.ascii_lowercase, k=3))



# customised tkinter frame widget
# input boxes for user registration
class RegisterInterface(Frame, Style):
    def __init__(self, *args, **kwargs):
        # the super() function automatically passes in the self argument
        Frame.__init__(self, *args, **kwargs)
        Style.__init__(self)
        # creating widgets
        self.email_text = ttk.Label(self, text='Email: ', style='default.TLabel')
        self.email_input = ttk.Entry(self, width=40, style='default.TEntry')
        self.email_text.grid(row=0, column=0, pady=10)
        self.email_input.grid(row=0, column=1)
        self.username_text = ttk.Label(self, text='Username: ', style='default.TLabel')
        self.username_input = ttk.Entry(self, width=40, style='default.TEntry')
        self.username_text.grid(row=1, column=0, pady=10)
        self.username_input.grid(row=1, column=1)
        self.password = StringVar()
        self.open_images()
        self.showing = False
        self.password_text = ttk.Label(self, text='Password: ', style='default.TLabel')
        self.password_input = ttk.Entry(self, width=40, textvariable=self.password, show='⬤', style='default.TEntry')
        self.show_hide = ttk.Button(self, image=self.password_view, command=self.show_password, style='default.TButton')
        self.password_text.grid(row=2, column=0, pady=10)
        self.password_input.grid(row=2, column=1)
        self.show_hide.grid(row=2, column=2)
        

    def show_password(self):
        if self.showing:
            self.password_input.configure(show='⬤')
            self.show_hide.configure(image=self.password_view)
            self.showing=False
        else:
            self.password_input.configure(show='')
            self.show_hide.configure(image=self.password_hide)
            self.showing = True

    def open_images(self):
        # specifying the relative path from this working directory
        rel_path_1 = fr'{os.path.dirname(__file__)}/images/password_view.png'
        rel_path_2 = fr'{os.path.dirname(__file__)}/images/password_hide.png'
        # storing PhotoImage in attribute to prevent garbage collection
        self.password_view = ImageTk.PhotoImage(Image.open(rel_path_1).resize((20, 20)))
        self.password_hide = ImageTk.PhotoImage(Image.open(rel_path_2).resize((20, 20)))

    # returns the information in the input widgets
    def get_info(self):
        return (self.email_input.get(), self.username_input.get(), self.password_input.get())


# customised tkinter frame widget
# input boxes for user login
class LoginInterface(Frame, Style):
    def __init__(self, *args, **kwargs):
        Frame.__init__(self, *args, **kwargs)
        Style.__init__(self)
        # creating widgets
        self.email_text = ttk.Label(self, text='Email: ', style='default.TLabel')
        self.email_input = ttk.Entry(self, width=40, style='default.TEntry')
        self.email_text.grid(row=0, column=0, pady=10)
        self.email_input.grid(row=0, column=1)
        self.password = StringVar()
        self.open_images()
        self.showing = False
        self.password_text = ttk.Label(self, text='Password: ', style='default.TLabel')
        self.password_input = ttk.Entry(self, width=40, textvariable=self.password, show='⬤', style='default.TEntry')
        self.show_hide = ttk.Button(self, image=self.password_view, command=self.show_password, style='default.TButton')
        self.password_text.grid(row=1, column=0, pady=10)
        self.password_input.grid(row=1, column=1)
        self.show_hide.grid(row=1, column=2)

    def show_password(self):
        if self.showing:
            self.password_input.configure(show='⬤')
            self.show_hide.configure(image=self.password_view)
            self.showing=False
        else:
            self.password_input.configure(show='')
            self.show_hide.configure(image=self.password_hide)
            self.showing = True

    def open_images(self):
        rel_path_1 = fr'{os.path.dirname(__file__)}/images/password_view.png'
        rel_path_2 = fr'{os.path.dirname(__file__)}/images/password_hide.png'
        self.password_view = ImageTk.PhotoImage(Image.open(rel_path_1).resize((20, 20)))
        self.password_hide = ImageTk.PhotoImage(Image.open(rel_path_2).resize((20, 20)))
    
    def get_info(self):
        return (self.email_input.get(), self.password.get())


# this class can behave like a tkinter frame widget
# manages the account once the user logs in
class AccountManager(Frame, Style): 
    def __init__(self, master, email, *args, **kwargs):
        Frame.__init__(self, master, *args, **kwargs)
        Style.__init__(self)
        # this class asks for permission to manipulate the root window
        self.menu = ttk.LabelFrame(self)
        self.menu.grid(row=0, column=0, padx=10, pady=10)
        self.display = ttk.Frame(self)
        self.display.grid(row=1, column=0, padx=10, pady=10)
        self.notifications = Label(self, font=('helvetica', 12, 'italic'))
        self.notifications.grid(row=2, column=0)
        self.email = email
        self.security = Hashing()
        
        def choose(msg):
            if msg == '-=Account Actions=-':
                self.clear_choice()
            elif msg == 'View Profile':
                self.view_profile()
            elif msg == 'Update Profile':
                self.update_profile()
            elif msg == 'Delete Profile':
                self.delete_profile()

        options = ['-=Account Actions=-', 'View Profile', 'Update Profile', 'Delete Profile']
        self.option_select = StringVar()
        self.option_select.set('-=Account Actions=-')

        self.account_options = ttk.OptionMenu(self.menu, self.option_select, options[0], 
                                              *options, command=choose, style='default.TMenubutton')
        self.account_options.grid(row=0, column=0, padx=5, pady=5)

    def clear_choice(self):
        for widget in self.display.winfo_children():
            try: widget.destroy()
            except Exception: pass
        self.master.update()

    def view_profile(self):

        def show_password(msg):
            if self.showing:
                self.password.configure(text=len(msg)*'⬤')
                self.show_hide.configure(image=self.password_view)
                self.showing=False
            else:
                self.password.configure(text=msg)
                self.show_hide.configure(image=self.password_hide)
                self.showing = True

        self.clear_display()
        res = self.get_record()
        try:
            self.open_images()
            self.showing = False
            ttk.Label(self.display, text='My Email:', style='default.TLabel').grid(row=0, column=0)
            ttk.Label(self.display, text=self.email, style='default.TLabel').grid(row=0, column=1)
            ttk.Label(self.display, text='My Username:', style='default.TLabel').grid(row=1, column=0)
            ttk.Label(self.display, text=res[0][1], style='default.TLabel').grid(row=1, column=1)
            ttk.Label(self.display, text='My Password:', style='default.TLabel').grid(row=2, column=0)
            self.password = ttk.Label(self.display, text=len('Hashed')*'⬤', style='default.TLabel')
            self.password.grid(row=2, column=1)
            self.show_hide = ttk.Button(self.display, image=self.password_view, command=lambda:show_password('Hashed'))
            self.show_hide.grid(row=2, column=2)
        except Exception:
            raise ValueError('ERROR - Email not found!')

    def update_profile(self):
        self.clear_display()
        res = self.get_record()
        try:
            self.open_images()
            self.showing = False
            ttk.Label(self.display, text='New Email:', style='default.TLabel').grid(row=0, column=0)
            email_change = ttk.Entry(self.display, width=40, style='default.TEntry')
            email_change.insert(0, res[0][0])
            email_change.configure(state=DISABLED)
            email_change.grid(row=0, column=1)
            ttk.Label(self.display, text='New Username:', style='default.TLabel').grid(row=1, column=0)
            username_change = ttk.Entry(self.display, width=40, style='default.TEntry')
            username_change.insert(0, res[0][1])
            username_change.grid(row=1, column=1)
            ttk.Label(self.display, text='New Password:', style='default.TLabel').grid(row=2, column=0)
            password_change = ttk.Entry(self.display, width=40, style='default.TEntry')
            password_change.insert(0, 'New Password')
            password_change.grid(row=2, column=1)
            save = ttk.Button(self.display, text='Commit Changes', style='default.TButton', command=lambda:self.set_record((username_change.get(), password_change.get())))
            save.grid(row=3, column=1, pady=5)
        
        except Exception:
            raise ValueError('ERROR - Cannot overwrite')
        
    def delete_profile(self):
        self.clear_display()
        msg = Label(self.display,
                        text='''
                        Are you sure?
                        This action is irreversible!
                        ''',
                        font=('helvetica', 13, 'bold'), fg='red')
        msg.grid(row=0, column=0, columnspan=2)
        confirm = ttk.Button(self.display, text='Confirm', style='default.TButton', command=self.delete_record)
        confirm.grid(row=1, column=0)
        cancel = ttk.Button(self.display, text='Cancel', style='default.TButton', command=self.clear_display)
        cancel.grid(row=1, column=1)

    def delete_record(self):
        # conn = sqlite3.connect(fr'{os.path.dirname(__file__)}/main_database.db')
        # cur = conn.cursor()
        # cur.execute("DELETE FROM Accounts WHERE Email=?", (self.email,))
        # conn.commit()
        # conn.close()
        requests.delete(f'{BASE}account/{self.email}')
        self.clear_display()
        self.destroy()

    def get_record(self): # helper functions
        # conn = sqlite3.connect(fr'{os.path.dirname(__file__)}/main_database.db')
        # cur = conn.cursor()
        # cur.execute("SELECT * FROM Accounts WHERE Email=?", (self.email,))
        # res = cur.fetchall()
        # conn.close()
        res = [tuple(requests.get(f'{BASE}account/{self.email}').json().values())]
        return res
    
    def set_record(self, data:tuple):
        # validating username
        # conn = sqlite3.connect(fr'{os.path.dirname(__file__)}/main_database.db')
        # cur = conn.cursor()
        # cur.execute("SELECT Username FROM Accounts WHERE Username=? AND Email != ?", (data[0], self.email))
        # res = cur.fetchall()
        # conn.close()
        response = requests.get(f'{BASE}account/{data[0]}/exclude/{self.email}')
        if not bool(data[0]):
            self.show_notification('Username must not be empty.', 'red')
            return
        if response.status_code == 200:
            self.show_notification('Username is already taken.', 'red')
            return
        
        # validating password
        if len(data[1]) < 8:
            self.show_notification('Password must be at least 8 characters long.', 'red')
            return
        if not re.search(r"[a-zA-Z]", data[1]):
            self.show_notification('Password must contain at least one alphabetical character.', 'red')
            return
        if not re.search(r"[0-9]", data[1]):
            self.show_notification('Password must contain at least one numerical character.', 'red')
            return
        if not re.search(r"[^a-zA-Z0-9]", data[1]):
            self.show_notification('Password must contain at least one special character.', 'red')
            return        
        
        # generating salt
        random_salt = self.security.gen_salt()

        # conn = sqlite3.connect(fr'{os.path.dirname(__file__)}/main_database.db')
        # cur = conn.cursor()
        # print('The new password:', data[1])
        # cur.execute('UPDATE Accounts SET Username=?, Password=?, Salt=? WHERE Email=?', (data[0], self.security.hash_password(data[1]+random_salt), random_salt, self.email))
        # conn.commit()
        # conn.close()
        requests.patch(f'{BASE}account/{self.email}', {
            'username': data[0],
            'password': self.security.hash_password(data[1]+random_salt),
            'salt': random_salt
        })
        self.show_notification('Updated Successfully', 'green')

    def clear_display(self): # destroying all sub-widgets contained within the display frame
        for widget in self.display.winfo_children():
            widget.destroy()
        self.notifications.configure(text='')

    def show_notification(self, alert, colour):
        self.notifications.configure(text=alert)
        self.notifications.configure(fg=colour)

    def open_images(self):
        rel_path_1 = fr'{os.path.dirname(__file__)}/images/password_view.png'
        rel_path_2 = fr'{os.path.dirname(__file__)}/images/password_hide.png'
        self.password_view = ImageTk.PhotoImage(Image.open(rel_path_1).resize((20, 20)))
        self.password_hide = ImageTk.PhotoImage(Image.open(rel_path_2).resize((20, 20)))



# defines the interface with the user
class User:
    def __init__(self, master, simulation_window=None):
        self.root = master
        self.sim_window = simulation_window
        self.input_field = Frame(self.root) # defines a general area to fit all user input
        self.input_field.grid(row=0, column=0)
        self.security = Hashing()
        self.default_colour = '#f0f0f0' 
        rel_path = fr'{os.path.dirname(__file__)}/images/info_icon.png'
        self.info_image = ImageTk.PhotoImage(Image.open(rel_path).resize((35, 35)))
        # initiate menubar
        menubar = Menu(self.root)
        actions = Menu(menubar, tearoff=0) # creating a sub-menu
        menubar.add_checkbutton(label='Home', command=lambda:self.home(self.root)) # just a button, not a sub-menu
        menubar.add_cascade(label="Actions", menu=actions) # physically adding the sub-menu
        actions.add_command(label="None", command=None)
        actions.add_command(label='None', command=None)
        menubar.add_checkbutton(label='Exit', command=self.quit_both)
        self.root.config(menu=menubar)
        self.home(self.root)

    def home(self, master):
        self.clear_screen()
        self.input_field = Frame(master)
        self.input_field.grid(row=0, column=0)
        Label(self.input_field, height=2).grid(row=1, column=0) # spacer

        def sign_up():
            destroy_all()
            self.register_option.configure(bg='black')
            self.register_option.configure(fg='white')
            self.login_option.configure(bg=self.default_colour)
            self.login_option.configure(fg='black')
            self.info_button.configure(bg=self.default_colour)
            self.info_button.configure(fg='black')
            # display sign-up screen
            self.register = RegisterInterface(self.input_field)
            self.register.grid(row=2, column=0, pady=20)
            self.submit_register = ttk.Button(
            self.input_field, text='Submit', command=self.func_register
            )
            self.submit_register.grid(row=3, column=0)
        
        def login():
            destroy_all()
            self.login_option.configure(bg='black')
            self.login_option.configure(fg='white')
            self.register_option.configure(bg=self.default_colour)
            self.register_option.configure(fg='black')
            self.info_button.configure(bg=self.default_colour)
            self.info_button.configure(fg='black')
            # display login screen
            self.login = LoginInterface(self.input_field)
            self.login.grid(row=2, column=0, padx=10)
            self.submit_login = ttk.Button(
            self.input_field, text='Submit', command=self.func_login
            )
            self.submit_login.grid(row=3, column=0)

        def info_function():
            destroy_all()
            self.register_option.configure(bg=self.default_colour)
            self.register_option.configure(fg='black')
            self.login_option.configure(bg=self.default_colour)
            self.login_option.configure(fg='black')
            # displaying information text
            self.info_container = Frame(self.input_field)
            self.info_container.grid(row=2, column=0)
            self.vertical = Scrollbar(self.info_container, orient=VERTICAL)
            self.vertical.grid(row=0, column=1, sticky=NS)
            self.text_display = Text(self.info_container, yscrollcommand=self.vertical.set)
            self.text_display.grid(row=0, column=0, padx=20)
            self.vertical.config(command=self.text_display.yview)
            self.text_display.insert(END, information)
            self.text_display.insert(END, requirements)
            # enter as guest
            self.guest_login = ttk.Button(self.info_container, text='Enter as Guest', command=enter_as_guest)
            self.guest_login.grid(row=1, column=0, columnspan=2)
            
        def enter_as_guest():
            self.clear_screen() # displays blank screen
            # creating control field because input field has been deleted
            self.control_field = Frame(self.root)
            self.control_field.grid(row=0, column=0)
            # redirect user to account manager program
            self.on_login_callback(self, self.control_field)

        def destroy_all():
            try: self.login.destroy()
            except Exception: pass
            try: self.submit_login.destroy()
            except Exception: pass
            try: self.register.destroy()
            except Exception: pass
            try: self.submit_register.destroy()
            except Exception: pass
            try: self.info_container.destroy()
            except Exception: pass

        # sign-up / login choice
        user_choice = Frame(self.input_field)
        user_choice.grid(row=0, column=0)
        self.register_option = Button(user_choice, text='Sign-Up', font=(None, 16, 'bold'), bg='black', fg='white', command=sign_up)
        self.register_option.grid(row=0, column=0)
        self.login_option = Button(user_choice, text='Login', font=(None, 16, 'bold'), padx=10, command=login)
        self.login_option.grid(row=0, column=1)
        self.info_button = Button(user_choice, text='   ', image=self.info_image, padx=35, pady=5, compound=CENTER, command=info_function)
        self.info_button.grid(row=0, column=2)

        # initializing register page
        self.register = RegisterInterface(self.input_field)
        self.register.grid(row=2, column=0, pady=20)
        self.submit_register = ttk.Button(
            self.input_field, text='Submit', command=self.func_register
            )
        self.submit_register.grid(row=3, column=0)

        # the submit buttons are not located in their respectives classes
        # because once clicked, there is no way to pass the information to the 
        # user class for processing
        
        self.notifications = Label(self.input_field, font=('helvetica', 14, 'italic')) # non ttk widget to remain dynamic
        self.notifications.grid(row=5, column=0)

    def clear_screen(self):
        try: self.input_field.destroy()
        except Exception: pass
        try: self.a_manage.destroy()
        except Exception: pass

    def show_notification(self, alert, colour='black'):
        self.notifications.configure(fg=colour)
        self.notifications.configure(text=alert)
        
    # registering a user
    def func_register(self):
        # initializing
        # conn = sqlite3.connect(fr'{os.path.dirname(__file__)}/main_database.db')
        # cur = conn.cursor()
        info = self.register.get_info()

        # validating email
        email_pattern = "^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]*[a-zA-Z0-9-]+$"            
        if not re.match(email_pattern, info[0].strip()):
            self.show_notification('Email is Invalid.', 'red')
            return
        # cur.execute("SELECT Email FROM Accounts WHERE Email=?", (info[0].strip(),))
        # res = cur.fetchall()
        try:
            response = requests.get(f'{BASE}account/{info[0].strip()}')
            if response.status_code == 200:
                self.show_notification('This email is already taken.', 'red')
                return
        except Exception:
            self.show_notification('Cannot establish connection with server.', 'red')

        # validating username
        # cur.execute("SELECT Username FROM Accounts WHERE Username=?", (info[1].strip(),))
        # res = cur.fetchall()
        # conn.close()
        response = requests.get(f'{BASE}account/username/{info[1].strip()}')
        if not bool(info[1].strip()):
            self.show_notification('Username must not be empty.', 'red')
            return
        if response.status_code == 200:
            self.show_notification('Username is already taken.', 'red')
            return
        
        # validating password
        if len(info[2]) < 8:
            self.show_notification('Password must be at least 8 characters long.', 'red')
            return
        if not re.search(r"[a-zA-Z]", info[2]):
            self.show_notification('Password must contain at least one alphabetical character.', 'red')
            return
        if not re.search(r"[0-9]", info[2]):
            self.show_notification('Password must contain at least one numerical character.', 'red')
            return
        if not re.search(r"[^a-zA-Z0-9]", info[2]):
            self.show_notification('Password must contain at least one special character.', 'red')
            return        
        
        # create account object
        new_account = Account(*info)
        self.show_notification(
            '''
            New account created,
            with email: {}
            and username: {}
            '''.format(*new_account.view_details()[:2]), 'green')

    def func_login(self):
        info = self.login.get_info()

        # conn = sqlite3.connect(fr'{os.path.dirname(__file__)}/main_database.db')
        # cur = conn.cursor()
        # cur.execute("SELECT Email, Password, Salt FROM Accounts WHERE LOWER(Email)=LOWER(?)", (info[0],))
        # res = cur.fetchall()
        try:
            response = requests.get(f'{BASE}account/{info[0]}')
            res = [tuple(response.json().get(name) for name in ('email', 'password', 'salt'))] # converting to 2D array
        except Exception:
            print('error')
            self.show_notification('Cannot establish connection with server.', 'red')
        if response:
            if response.status_code == 200:
                if len(res[0]) == 3: # full dataset retrived
                    if info[0].lower() == res[0][0].lower() and self.security.hash_password(info[1]+res[0][2]) == res[0][1]:
                        self.show_notification('Successfully Signed In!', 'green')
                        self.clear_screen() # displays blank screen
                        # creating control field because input field has been deleted
                        self.control_field = Frame(self.root)
                        self.control_field.grid(row=0, column=0)

                        # redirect user to account manager program
                        self.user_menu = HamburgerMenu(self.control_field)
                        self.user_menu.grid(row=0, column=0, rowspan=3)
                        self.a_manage = AccountManager(self.user_menu.sub_menu, email=res[0][0].lower())
                        self.a_manage.grid(row=0, column=0)

                        # displaying list of saved simulations
                        Label(self.user_menu.sub_menu, text='Saved Simulations:', font=('helvetica', 12)).grid(row=1, column=0)
                        self.saved = VerticalScrolledFrame(self.user_menu.sub_menu, width=30)
                        self.saved.grid(row=2, column=0)
                        self.saved.interior.configure(width=60)
                        self.display_simulation_list(self.saved.interior, res[0][0])

                        # section for user to save simulation
                        self.user_menu.insert_break()
                        sim_name, sim_description = StringVar(), StringVar()
                        sim_save_frame = Frame(self.user_menu.sub_menu)
                        sim_save_frame.grid(row=4, column=0)
                        ttk.Label(sim_save_frame, text='Simulation Name: ', style='default.TLabel').grid(row=1, column=0)
                        Entry(sim_save_frame, borderwidth=1, textvariable=sim_name).grid(row=1, column=1)
                        ttk.Label(sim_save_frame, text='Description: ', style='default.TLabel').grid(row=2, column=0)
                        Entry(sim_save_frame, borderwidth=1, textvariable=sim_description).grid(row=2, column=1)
                        ttk.Button(sim_save_frame, text='Save Simulation',
                                command=lambda:self.save_simulation(sim_name.get(), 
                                    sim_description.get(), res[0][0].lower(),
                                        sim_name, sim_description)).grid(row=3, column=1)

                        self.on_login_callback(self, self.control_field, logged_in=True)
                    else:
                        self.show_notification('Username or Password is incorrect.', 'red')
                else:
                    raise ConnectionError('There was a problem with fetching user information from the database.')
        else:
            self.show_notification('Username doesn\'t exist in database.', 'red')

    def save_simulation(self, name, description, email, string_var_1, string_var_2):
        today = datetime.datetime.now()
        date = f'{today.day}-{today.month}-{today.year}'
        # save simulation to database
        result = requests.put(f'{BASE}simulation/1', {
            'simulation_name': name,
            'date_created': date,
            'simulation_description': description,
            'drag_coefficient': self.sim_window.drag_coefficient,
            'gravity_x': self.sim_window.space.gravity.x,
            'gravity_y': self.sim_window.space.gravity.y,
            'email': email})
        unique_sim_id = result.json()['simulation_id']
        # save objects in simulation
        for obj in self.sim_window.objects.values():
            result = requests.put(f'{BASE}object/1', {
                'radius': int(obj.shape.radius),
                'position_x': obj.body.position.x,
                'position_y': obj.body.position.y,
                'velocity_x': obj.body.velocity.x,
                'velocity_y': obj.body.velocity.y,
                'acceleration': obj.body.acceleration,
                'restitution': obj.shape.e,
                'simulation_id': unique_sim_id})
        print('simulation has been saved to database')
        string_var_1.set('') # clear the input boxes
        string_var_2.set('')
        # displaying the saved simulation
        self.display_simulation_list(self.saved.interior, email)
        info = Label(self.user_menu.sub_menu, 
                    text='Simulation has been saved\nin its current state.',
                    font=('helvetica', 11), fg='green')
        info.grid(row=5, column=0)
        self.root.after(5000, info.destroy)

    def display_simulation_list(self, master, email):
        # clearing all existing simulations within the master widget
        try:
            for widget in master.winfo_children():
                widget.destroy()
        except Exception: pass
        result = requests.get(f'{BASE}simulation/email/{email.lower()}')
        if not result.status_code == 404:
            self.saved_simulations = result.json()
            # a mapping between simulation number in application and actual simulation ID
            self.simulation_mapping = dict(zip(range(len(self.saved_simulations)), self.saved_simulations))
            self.delete_icon = ImageTk.PhotoImage(Image.open(f'{os.path.dirname(__file__)}/images/delete.png').resize((20, 20)))
            # parse the simulations and display to user
            for i, sim in enumerate(self.saved_simulations):
                description = '\n'.join(
                    [sim['simulation_description'][j:j+25] for j in range(
                        0, len(sim['simulation_description']), 25)])
                Label(master, text=i, font=('helvetica', 12, 'bold')).grid(row=i, column=0)
                # clickable simulation label displaying data
                clickable = Label(master, 
                        text=f"{sim['simulation_name']}\n{sim['date_created']}\n{description}",
                        relief=GROOVE, borderwidth=2, width=28)
                clickable.grid(row=i, column=1)
                clickable.__setattr__('number', i) # setting custom attribute
                clickable.bind("<Button-1>", self.load_simulation_callback)
                # delete button for removing selected simulation
                delete = ttk.Button(master, image=self.delete_icon, 
                    command=partial(self.delete_simulation, sim['simulation_id'], master, email))
                delete.grid(row=i, column=2)

    def delete_simulation(self, simulation_id, master, email):
        response = requests.delete(f'{BASE}simulation/{simulation_id}')
        if response.status_code == 404: # simulation id is invalid
            message = 'An error has occured.'
            info = Label(self.user_menu.sub_menu, 
                    text=message, font=('helvetica', 11), fg='green')
            info.grid(row=5, column=0)
            self.root.after(5000, info.destroy)
        else: self.display_simulation_list(master, email)

    def on_login_callback(self, master):
        pass # additional functional to perform when logging in

    def load_simulation_callback(self, event):
        print(f'Loading Simulation with number : {event.widget.number}')

    def quit_both(self): # quit without triggering a threading error
        self.root.destroy()
        self.root.quit()
        
    def delete_account(self):
        pass


class Account: # account can be an API resource
    def __init__(self, email, username, password):
        # instantiating hashing buffer object
        self.email = email
        self.username = username
        self.password = password
        self.security = Hashing() # instantiate a security class
        self.add_to_database() # commiting to persistant storage
    
    # getter method
    def view_details(self):
        return (self.email, self.username, self.password)
    
    def add_to_database(self):
        random_salt = self.security.gen_salt()
        self.salt = random_salt
        # conn = sqlite3.connect(fr'{os.path.dirname(__file__)}/main_database.db')
        # cur = conn.cursor()
        # cur.execute('''
        #             INSERT INTO Accounts(
        #             Email, Username, Password, Salt)
        #             VALUES(?, ?, ?, ?)
        #             ''', (self.email, self.username, self.security.hash_password(self.password+random_salt), random_salt)
        #             )
        # conn.commit()
        # conn.close()
        requests.put(f'{BASE}account/{self.email}', {
            'email': self.email,
            'username': self.username,
            'password': self.security.hash_password(self.password+random_salt),
            'salt': random_salt
        })
        
    
    def __repr__(self):
        return '{}, {}, {}'.format(str(self.email), str(self.username), str(self.password), str(self.salt))



if __name__ == '__main__':
    root = Tk()
    root.attributes('-fullscreen', True)
    root.configure(bg='black')
    root.update() # updating the root window to get the dimentions

    bg_dimentions = (root.winfo_width()-5, root.winfo_height()-30) # configuring to screen size
    img = ImageTk.PhotoImage(Image.open(fr'{os.path.dirname(__file__)}/images/background.png').resize(bg_dimentions))
    img_label= Label(root, image=img)
    img_label.grid(row=0, padx=0, pady=0)

    root.configure(bg=root.cget('bg'))
    user = User(root)

    root.mainloop()


'(1362, 742)'