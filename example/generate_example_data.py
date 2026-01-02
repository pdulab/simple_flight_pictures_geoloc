# -*- coding: utf-8 -*-
"""
@author: pdulab
"""

import pandas as pd

import datetime as dt

import numpy as np




################
## Parameters ##
################

# Exampel location
out_filename = './data/TEST123_ABC_DEF_2025_03_14.csv'




# -- Input parameters -- #


example_date = dt.datetime(2025, 3, 14, 15, 9, 26)


callsign = 'TEST123'

duration = 1800 # Seconds
delta_t = 30 # Seconds

lat_start = 65.0
lat_end = 66.0

lon_start = -31.5
lon_end = -41.10

alt_start = 34000 # Feet
alt_end = 34025

speed_start = 500 # Knots
speed_end = 490

dir_start = 288 # Deg
dir_end = 288


#####################
## Data generation ##
#####################

# Time array
t = example_date.timestamp() + np.arange(0, duration+delta_t, delta_t)



def interpolate(x, x0, x1, y0, y1):
    y = (y1 - y0)/(x1 - x0) * (x - x0) + y0
    return(y)


# Create the data for each time
lat_data = interpolate(t, t[0], t[-1], lat_start, lat_end)
lon_data = interpolate(t, t[0], t[-1], lon_start, lon_end)
alt_data = interpolate(t, t[0], t[-1], alt_start, alt_end)
speed_data = interpolate(t, t[0], t[-1], speed_start, speed_end)
dir_data = interpolate(t, t[0], t[-1], dir_start, dir_end)



# Conversion
t_utc = [dt.datetime.fromtimestamp(ts).strftime('%Y-%m-%dT%H:%M:%SZ') for ts in t] # To human readable time
pos = [f'{lat:.5f},{lon:.5f}' for lat,lon in zip(lat_data, lon_data)] # To a "lat,lon" string


# Put everything in a dataframe
data = pd.DataFrame()
data['Timestamp'] = t
data['UTC'] = t_utc
data['Callsign'] = [callsign for i in range(len(t))]
data['Position'] = pos
data['Altitude'] = alt_data
data['Speed'] = speed_data
data['Direction'] = dir_data


# Write the dataframe to the example folder
data.to_csv(out_filename, sep=',', float_format='%.0f', header=True, index=False, mode='w')






    