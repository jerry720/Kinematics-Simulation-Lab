from PIL import ImageTk, Image
from tkinter import ttk 
import tkinter as tk
import os


class ToggledFrame(tk.Frame):

    '''A vertically expandable/contractable tab which can accomodate
       TK widgets. To add widgets to this tab, use the sub_frame attribute as master.'''

    def __init__(self, master, text='', *args, width=40, image:ImageTk.PhotoImage=None, relief='raised', **kwargs):
        tk.Frame.__init__(self, master, *args, borderwidth=1, relief=relief, **kwargs)
        self.tab_width = width
        self.image = image
        self.show = tk.BooleanVar()
        self.show.set(False)

        self.title_frame = ttk.Frame(self)
        self.title_frame.pack(fill="x", expand=1)
        if self.image: # set the image background if image provided
            ttk.Label(self.title_frame, text=text, width=self.tab_width, image=self.image, compound=tk.CENTER
                ).grid(row=0, column=0) # create image label
        else:
            ttk.Label(self.title_frame, text=text, width=self.tab_width
                ).grid(row=0, column=0) # create text label
        
        self.toggle_button = tk.Button(self.title_frame, text='+', padx=4, borderwidth=1, font=('Bold', 12), command=self.toggle)
        self.toggle_button.grid(row=0, column=1)

        # this frame contains the drop-down menu of text or widgets
        self.sub_frame = tk.Frame(self, relief="sunken", borderwidth=1)

    def toggle(self):
        if not bool(self.show.get()):
            self.sub_frame.pack(fill="x", expand=1) # showing sub-menu
            self.toggle_button.configure(text='-')
            self.show.set(True)
        else:
            self.sub_frame.forget()
            self.toggle_button.configure(text='+')
            self.show.set(False)


class HamburgerMenu(tk.Frame):

    '''A horizontally expandable/contractable menu which can accommodate
       TK widgets. To add widgets to this tab, use the sub_menu attribute as master.
       Only supports grid geometry manager.'''

    def __init__(self, master, *args, **kwargs):
        tk.Frame.__init__(self, master, *args, **kwargs)
        self.expand_width, self.contract_width = 350, 65
        self.grid_propagate(False) # prevent frame from changing size
        self.default_colour = tk.Label(self).cget('bg')
        self.theme_colour = '#e5ffec'
        self.configure(width=self.contract_width)
        self.expanded = tk.BooleanVar(self)
        self.expanded.set(False)  # initially not expanded
        self.hamburger = self.__open_image()
        self.toggle_button = tk.Button(self, borderwidth=0, image=self.hamburger, 
                                       command=lambda: self.__button_press())
        self.toggle_button.grid(row=0, column=0, padx=5)

        # spacer and sub_menu for the expandable content
        self.spacer = tk.Label(self, text=' '*40, bg=self.theme_colour)
        self.sub_menu = tk.Frame(self, bg=self.theme_colour)

        # bind the resize event of the window to dynamically update height
        master.bind("<Configure>", self.__update_height)

    def __update_height(self, event=None):
        new_height = self.master.winfo_height()
        self.configure(height=new_height)
        if self.expanded.get():
            self.sub_menu.configure(height=new_height)

    def __button_press(self):
        if self.expanded.get():
            # retract menu
            self.expanded.set(False)
            self.sub_menu.grid_forget()
            self.spacer.grid_forget()
            self.toggle_button.configure(bg=self.default_colour)
            self.configure(bg=self.default_colour)
            self.configure(width=self.contract_width)
        else:
            # expand menu
            self.expanded.set(True)
            self.__update_height()  # update the height to match the window size
            self.sub_menu.grid(row=1, column=0, columnspan=2, sticky="ns")
            self.spacer.grid(row=0, column=1)
            self.configure(bg=self.theme_colour)
            self.toggle_button.configure(bg=self.theme_colour)
            self.toggle_button.configure(activebackground=self.theme_colour)
            self.configure(width=self.expand_width)

    def insert_break(self):
        max_row_num = self.sub_menu.grid_size()[1]  # get number of rows in sub_menu
        tk.Label(self.sub_menu, text='\n'+'_'*50+'\n', bg=self.theme_colour).grid(
            row=max_row_num, column=0)

    def __open_image(self):
        rel_path = f'{os.path.dirname(__file__)}/images/hamburger.png'
        return ImageTk.PhotoImage(Image.open(rel_path).resize((50, 50)))



class VerticalScrolledFrame(ttk.Frame):

    '''Scrollable Frame which can contain buttons and text.'''

    def __init__(self, parent, *args, **kw):
        ttk.Frame.__init__(self, parent, *args, **kw)
 
        # Create a canvas object and a vertical scrollbar for scrolling it.
        vscrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL)
        vscrollbar.pack(fill=tk.Y, side=tk.RIGHT, expand=False)
        self.canvas = tk.Canvas(self, bd=0, highlightthickness=0, 
                                width=200, height=300,
                                yscrollcommand=vscrollbar.set)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vscrollbar.config(command = self.canvas.yview)
 
        # Reset the view
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)
 
        # Create a frame inside the canvas which will be scrolled with it.
        self.interior = ttk.Frame(self.canvas)
        self.interior.bind('<Configure>', self._configure_interior)
        self.canvas.bind('<Configure>', self._configure_canvas)
        self.interior_id = self.canvas.create_window(0, 0, window=self.interior, anchor=tk.NW)
 
 
    def _configure_interior(self, event):
        # Update the scrollbars to match the size of the inner frame.
        size = (self.interior.winfo_reqwidth(), self.interior.winfo_reqheight())
        self.canvas.config(scrollregion=(0, 0, size[0], size[1]))
        if self.interior.winfo_reqwidth() != self.canvas.winfo_width():
            # Update the canvas's width to fit the inner frame.
            self.canvas.config(width = self.interior.winfo_reqwidth())
         
    def _configure_canvas(self, event):
        if self.interior.winfo_reqwidth() != self.canvas.winfo_width():
            # Update the inner frame's width to fill the canvas.
            self.canvas.itemconfigure(self.interior_id, width=self.canvas.winfo_width())


if __name__ == '__main__':
    root = tk.Tk()
    # v = VerticalScrolledFrame(root)
    # v.grid(row=0, column=0)
    # for i in range(20):
    #     tk.Button(v.interior, text=f'button {str(i)}').grid(row=i+1, column=0)
    # root.mainloop()

    import requests

    BASE = 'http://127.0.0.1:5000/'

    saved = VerticalScrolledFrame(root)
    saved.grid(row=2, column=0)
    saved_simulations = requests.get(f'{BASE}simulation/email/18jerryh@students-wbs.school').json()
    # parse the simulations and display to user
    for i, sim in enumerate(saved_simulations):
        description = '\n'.join(
            [sim['simulation_description'][i:i+25] for i in range(
                0, len(sim['simulation_description']), 25)])
        tk.Label(saved.interior, 
                text=f"{sim['simulation_name']}\n{sim['date_created']}\n{description}\n\n--==================--\n\n"
                ).grid(row=i, column=0)

    root.mainloop()

