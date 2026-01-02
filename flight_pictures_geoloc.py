# -*- coding: utf-8 -*-
"""
@author: pdulab
"""

# For importing the csv file
import pandas as pd

# Fast lookup in a list
import bisect

# For date and time 
import datetime as dt
import zoneinfo

# For working with paths
from pathlib import Path


# Write/Read kml files (Optional)
try:
    import simplekml
except ImportError:
    simplekml = None
        
        



##############
## Settings ##
##############


# -- Choice of outputs -- #

# Output a simple csv file with the list of pictures and corresponding coordinates
output_csv = True


# Output a Markdown file with the pictures and their coordinates
output_md = True


# Output a .kml file with a marker for each picture
output_kml = True



# -- Input sttings -- #

# Pictures folder
picture_folder = './example/data/'

# Pictures file extension
picture_ext = 'jpg'

# Track data filenae (with path)
track_filename = './example/data/TEST123_ABC_DEF_2025_03_14.csv'

# Timezone of the phone when taking the pictures
# (Probably the one from the departure airport)
# You can check for the timezone string by using the `available_timezones`
# function from the `zoneinfo` module
timezone = zoneinfo.ZoneInfo('Europe/Paris')


# Format of the date in the filename
# For example : '20250314_150926.jpg' -> [Year][Month][Day]_[Hour][Min][Sec] -> '%Y%m%d_%H%M%S'
# For more info, see : https://docs.python.org/3/library/datetime.html#strftime-strptime-behavior
dateformat = '%Y%m%d_%H%M%S'


# -- Output settings -- #

# Output folder
output_path = './example/out/'


# Name of the .csv output file
csv_out_filename = 'pictures.csv'

# Name of the Markdown output file
md_out_filename = 'pictures.md'


# Name of the kml output file
kml_out_filename = 'pictures.kml'

# Whether to use relative paths or absolute paths for the pictures
# in the output Markdown and kml files
# (The relative path is relative to the output folder)
use_relative_path = True



# -- Misc -- #

# Path to the marker icons used to show the locations when displaying the .kml 
# file (after importing in Google Earth, for example)
# Here, it the default red icon used in Google Maps
icon_path = 'http://maps.google.com/mapfiles/kml/paddle/red-circle.png'







##################
## Input checks ##
##################

# If the option output_kml is enabled, check that the module exists
if output_kml:
    if simplekml is None:
        raise ModuleNotFoundError('The `simplekml` module is missing, but ' +
                                  'is  needed to output a `.kml` file. ' +
                                  'Either install it or deactivate the ' +
                                  'kml output.')


#################
## Import data ##
#################


# -- Track data import -- #

## Import the track file
track = pd.read_csv(track_filename)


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



## Convert the time column to datetime object
# (not really needed, since there's a timestamp column)
track['UTC'] = pd.to_datetime(track['UTC'])
track.rename(columns={'UTC' : 'time'}, inplace=True)



## Convert altitude to meters
track['Altitude'] = track['Altitude'] * 0.3048




# -- List of pictures -- #

# If present, remove the leading '.' in the extenstion
# (To uniformize the glob search just after)
if picture_ext[0] == '.':
    picture_ext = picture_ext[1:]

# List the pictures in the given folder
picture_folder = Path(picture_folder)
picture_files = list(picture_folder.glob(f'*.{picture_ext}'))

   


################
## Processing ##
################


class Picture():
    """
    A simple class to store the info for each picture
    """
    def __init__(self, name, path, fullname='', time=-1, lat=-999, lon=-999, altitude=-999, desc=''):
        self.name = name
        self.fullname = fullname
        self.path = path
        self.time = time
        self.lat = lat
        self.lon = lon
        self.altitude = altitude
        self.desc = desc



## Build a list of pictures with their respective timestamps

pictures_list = []
        
for pf in picture_files:
    # Create the Picture instance
    pic = Picture(name=pf.stem, path=pf, fullname=pf.name)
    
    # Get the date from the filename
    time = dt.datetime.strptime(pic.name, dateformat)
    time = time.replace(tzinfo=timezone)
    
    pic.time = time

    # Add to the list of pictures
    pictures_list.append(pic)
    

## Add the location info to the pictures
# This is based on the picture timestamp and the aircraft track

# List of timestamps, for searching with bisect
track_timestamp = track['Timestamp'].to_list()

for pic in pictures_list:
    
    t = pic.time.timestamp()
    
    
    ## Interpolate the position
    
    # Find the indices corresponding to that timestamp
    idx = bisect.bisect_right(track_timestamp, t)
    
    
    # Time
    t2 = track_timestamp[idx]
    t1 = track_timestamp[idx-1]
    
    
    # Latitude
    lat2 = track['Latitude'].iloc[idx]
    lat1 = track['Latitude'].iloc[idx-1]
    
    lat = (lat2-lat1)/(t2-t1)*(t-t1)+lat1
    
    
    # Longitude
    lon2 = track['Longitude'].iloc[idx]
    lon1 = track['Longitude'].iloc[idx-1]

    lon = (lon2-lon1)/(t2-t1)*(t-t1)+lon1
    
    
    # Altitude
    alt2 = track['Altitude'].iloc[idx]
    alt1 = track['Altitude'].iloc[idx-1]

    alt = (alt2-alt1)/(t2-t1)*(t-t1)+alt1
    
    
    ## Add the info to the picture
    pic.lat = lat
    pic.lon = lon
    pic.altitude = alt
    



################
## Output csv ##
################


# Utils function
def path_chooser(filepath, output_path, use_relative_path):
    """Small function that returns either the relative path or the absolute path."""
    if use_relative_path:
        p = filepath.relative_to(output_path, walk_up=True)
    else:
        p = filepath.absolute()
    return(p)



picture_folder_tmp = path_chooser(picture_folder, output_path, use_relative_path)


if output_csv:
    
    # For each picture
    with open(Path(output_path, csv_out_filename), 'w') as csv_file:
        
        csv_file.write('# Pictures geolocation\n')
        csv_file.write(f'# Picture folder: "{picture_folder_tmp}"\n')
        csv_file.write('filename, latitude, longitude, altitude_meters\n')
        
        for pic in pictures_list:
            csv_file.write(f'{pic.fullname}, {pic.lat:.4f}, {pic.lon:.4f}, {pic.altitude:.0f}\n')







##########################
## Output Markdown file ##
##########################


if output_md:

    # For each picture
    with open(Path(output_path, md_out_filename), 'w') as md_file:
        md_file.write('# Pictures\n\n')
        
        md_file.write(f'Picture folder: `{picture_folder_tmp}` \n\n')
        
        for pic in pictures_list:
            
            pic_path = path_chooser(pic.path, output_path, use_relative_path)
            
            # Set the picture filename as the section header
            md_file.write(f'## {pic.name}\n')
            
            # Add an picture hyperlink, to show the picture
            md_file.write(f'![{pic.name}]({pic_path})\n')
            
            # Add the coordinates below the picture
            md_file.write(f'{pic.lat:.4f}, {pic.lon:.4f}, {pic.altitude:.0f}m\n')
            
            # Some space between pictures
            md_file.write('\n\n\n')






################
## Output KML ##
################


if output_kml:
    
    # Note : we already checked whether the simplekml module exists or not

    # Create the output KML object
    kml = simplekml.Kml()
    
    # For each picture, add the corresponding point
    for pic in pictures_list:
        
        # Create a point
        pt = kml.newpoint(name=pic.name, coords=[(pic.lon, pic.lat, pic.altitude)])
        
        # Set the altitude mode to absolute = relative to ground
        pt.altitudemode = simplekml.AltitudeMode.absolute
        
        # Path to the picture
        pic_path = str(path_chooser(pic.path, output_path, use_relative_path))
        
        # In the case of absolute paths, we need to add 'file:///' at the
        # beginning of the path to the picture
        if use_relative_path:
            pass
        else:
            pic_path = 'file:///' + pic_path
        
        # Add the patch to description : this way, the picture will be displayed
        # when clicking on the marker
        pt.description = f'<img style="max-width:500px;" src="{pic_path}">'
        
        # Marker icon
        pt.style.iconstyle.icon.href = icon_path
    
    
    # Save the kml file
    kml.save(path = Path(output_path, kml_out_filename))
        




