# -*- coding: utf-8 -*-
"""
@author: pdulab
"""

import pandas as pd

import simplekml

from pathlib import Path




##############
## Settings ##
##############


# -- Inputs -- #


# Track data
filename = './example/data/TEST123_ABC_DEF_2025_03_14.csv'



# -- Outputs -- #

# Track name
track_name = "Example flight"

# Output folder
output_path = './example/out/'

# Name of the kml output file
kml_out_filename = 'track.kml'




#################
## Data import ##
#################

## Import the track file
track = pd.read_csv(filename)


## Extract the latitude and longitude to two fields
# FlightRadar stores it as a single string : "48.995623,2.553164", instead of
# two numbers

# Split the column in two
pos = track.Position.str.split(',', expand=True)

# Rename them
pos = pos.rename(columns={0: 'Latitude', 1:'Longitude'})

# Convert them to floats
pos.Latitude = pd.to_numeric(pos.Latitude)
pos.Longitude = pd.to_numeric(pos.Longitude)

# Add them to the dataframe
track = pd.concat([track, pos], axis=1)

# Remove the original column
track.drop('Position', axis=1)


############
## Output ##
############


# Create the kml object
kml = simplekml.Kml()

# Create a line
line = kml.newlinestring(name=track_name)

# Make a list of coords
coords = list(zip(track['Longitude'], track['Latitude'], track['Altitude']*0.3048))

# Set the coordinate of the line segments
line.coords = coords

# Set the correct altitude mode
line.altitudemode = simplekml.AltitudeMode.absolute

# Save the file
kml.save(path = Path(output_path, kml_out_filename))