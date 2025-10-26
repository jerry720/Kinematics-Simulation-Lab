from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import CheckButtons
from matplotlib.widgets import Button
import matplotlib.pyplot as plt
import tkinter as tk
import pandas as pd
import os


class Collection: # a collection of callback functions for widgets
    def __init__(self, master):
        self.master = master # the manager of this matplotlib window
        self.index = 0
        self.active_track = True
        self.callback_list = [self.get_displacement_data, self.get_velocity_data, self.get_acceleration_data]

        self.fig, self.ax = plt.subplots(figsize=(5, 4))

        # initializing an empty axis containing 2 line2d objects
        self.line_1 = self.ax.plot([], [], label='Channel-1')[0]
        self.line_2 = self.ax.plot([], [], label='Channel-2')[0]
        self.lines_by_label = {l.get_label(): l for l in [self.line_1, self.line_2]}
        self.line_colours = [l.get_color() for l in self.lines_by_label.values()]

        # embedding matplotlib figure into tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.master)
        self.canvas.get_tk_widget().pack()
        toolbar = NavigationToolbar2Tk(self.canvas, self.master, pack_toolbar=False)
        toolbar.update()
        toolbar.pack(anchor='w') # anchor to the west

        # creating a check button to toggle line visibility
        self.rax = self.ax.inset_axes([0.0, 0.85, 0.12, 0.15]) # creating a new set of axis (left bottom width height) to contain the check boxes
        self.check = CheckButtons(
            ax=self.rax,
            labels=self.lines_by_label.keys(),
            actives=[l.get_visible() for l in self.lines_by_label.values()],
            label_props={'color': self.line_colours},
            frame_props={'edgecolor': self.line_colours},
            check_props={'facecolor': self.line_colours})
        self.check.on_clicked(self.visibility_callback)

        # creating check button to toggle user drag and drop
        self.rax_1 = self.ax.inset_axes([0.0, 0.8, 0.12, 0.05])
        self.check_1 = CheckButtons(
            ax=self.rax_1,
            labels=['Active'],
            actives=[True])
        self.check_1.on_clicked(self.activate_callback)

        # creating buttons to switch between next and previous graph
        self.ax_prev = self.fig.add_axes([0.85, 0.1, 0.05, 0.06]) # adding an axis to contain 'previous' button
        self.ax_next = self.fig.add_axes([0.90, 0.1, 0.05, 0.06]) # adding an axis to contain 'next' button
        self.button_prev = Button(self.ax_prev, '<<')
        self.button_next = Button(self.ax_next, '>>')
        self.button_prev.on_clicked(self.previous)
        self.button_next.on_clicked(self.next)

        # creating an animation object
        self.ani = FuncAnimation(plt.gcf(), self.animate, interval=2000, cache_frame_data=False)
        
        self.canvas.draw()
        self.canvas.flush_events()
        plt.tight_layout()

    def visibility_callback(self, label):
        ln = self.lines_by_label[label]
        ln.set_visible(not ln.get_visible())
        ln.figure.canvas.draw_idle()

    def activate_callback(self, label):
        self.active_track = not self.active_track

    def previous(self, event):
        self.index = (self.index - 1) % len(self.callback_list)
    
    def next(self, event):
        self.index = (self.index + 1) % len(self.callback_list)
    

    def get_displacement_data(self, times, displacements): # displacement-time data
        self.ax.set_title('Displacement')
        return (times, displacements)
    
    def get_velocity_data(self, times, displacements): # velocity-time data
        self.ax.set_title('Velocity')
        return (
            pd.Series(times.iloc[:-1]),
            pd.Series([
                round((displacements[i]-displacements[i-1]) / (times[i]-times[i-1])+1e-6, 2) 
                for i in range(1, len(times))]))
    
    def get_acceleration_data(self, times, displacements): # acceleration-time data
        times, velocities = self.get_velocity_data(times, displacements)
        self.ax.set_title('Acceleration')
        return (
            pd.Series(times.iloc[:-1]),
            pd.Series([
                round((velocities[i]-velocities[i-1]) / (times[i]-times[i-1])+1e-6, 2)
                for i in range(1, len(times))]))
    
    def get_data(self, times, displacements): # get the data based on the current function index
        return self.callback_list[self.index](times, displacements) # execute the callback function at current index
    
    def animate(self, i): # this function updates the graph at fixed intervals
        df = pd.read_csv(fr'{os.path.dirname(__file__)}/data.csv')
        if not df.empty: # df may be empty because write operations are paused
            time = df['time'] # don't use this series directly
            y2 = df['displacement_y'] # default data is displacement data

            x, y2 = self.get_data(time, y2) # get displacement, velocity or acceleration data
            
            self.line_1, self.line_2 = self.ax.lines

            # updating the existing line using new data
            self.line_2.set_data(x, y2)

            if self.active_track:
                # changing the x-axis to accomodate more values
                # getting the max x-value and working out the x-scale (low & high)
                xmax = x.iloc[-1]
                # shifting the "camera" in correspondence with value of max value in dataset
                xmin = 0 if xmax <= 100 else xmax-100
                self.ax.set_xlim(xmin-5, xmax+5)

                # changing the y-axis to accomodate more values
                if len(y2) > 99: # getting local maximum from last 100 index
                    ymax = y2.iloc[-100:].max()
                    ymin = y2.iloc[-100:].min()
                else:
                    ymax = y2.max()
                    ymin = y2.min()
                self.ax.set_ylim(ymin-5, ymax+5)
        self.canvas.draw()


if __name__ == '__main__':
    root = tk.Tk()
    matplot_embed = tk.Frame(root, bg='lightblue')
    matplot_embed.pack()
    collection = Collection(matplot_embed)

    root.mainloop()







