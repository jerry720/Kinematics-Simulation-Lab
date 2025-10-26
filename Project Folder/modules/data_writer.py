import csv
import os


class DataWriter:
    def __init__(self, filename, fieldnames:list, fps, write_freq=5):
        self.FPS = fps
        self.count = 0
        self.write_freq = write_freq
        self.filename = filename
        self.fieldnames = fieldnames

        with open(fr'{os.path.dirname(__file__)}/{self.filename}.csv', 'w', newline='') as csv_file:
            csv_writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            csv_writer.writeheader() # the entire csv file is cleared

    def step(self, *args): # to be called every iteration fo the loop
        if not self.count % int(self.FPS/self.write_freq): # how many times do you want to write each second
            # after every iteration of the loop, the file must be closed to prevent corruption
            with open(fr'{os.path.dirname(__file__)}/{self.filename}.csv', 'a', newline='') as csv_file: # appending new data to the file
                csv_writer = csv.DictWriter(csv_file, fieldnames=self.fieldnames)
                info = dict(zip(self.fieldnames, map(lambda _:round(_, 5), args)))
                
                csv_writer.writerow(info) # writing new row
        self.count = (self.count + 1) % 1000 # resetting count every 1000 iterations