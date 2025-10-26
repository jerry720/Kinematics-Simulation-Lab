from tkinter import *
from tkinter import ttk


# centralized place to manage the styling of gui widgets
class Style:
    def __init__(self):
        self.style = ttk.Style()
        # creating a dictionary of different styles for each interface element
        self.style.configure('default.TButton', font=('helvetica'), bg=3)
        self.style.configure('default.TEntry', width='20', font=('courier new', 12), bd=2)
        self.style.configure('default.TLabel', font=('calibri', 12), bg='red')
        self.style.configure('default.TMenubutton', font=('times', 12, 'bold'), bd=4)
        self.style.configure('default.TLabelFrame', bg='a0a0a0', width=5, height=10)