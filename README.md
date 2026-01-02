# simple_flight_pictures_geoloc - A (very) simple script to geolocate pictures taken from an airplane

If you recently flew on a plane, took many pictures and would like to know where each picture was taken (because it's _important_ to know the name of each river or mountain you see ...), this repo might be for you.

This repo contains two Python scripts that can geolocate the pictures based on their timestamps and the track data of your flight. It's nothing too fancy (some file reading and writing, plus a little bit of interpolation), but now you don't have to write the code yourself. 

## Description
The main script is `flight_pictures_geoloc.py`.
Given a `.csv` file with the airplane GPS track (retrieved from an aircraft tracking website, for example) and a folder with pictures, it computes the position where each picture was taken.
The position is determined based on the timestamp contained in the filename of the pictures (e.g. `20250314_150926.jpg`) and a simple lookup and interpolation from the `.csv` file.

Multiple outputs are available :
- A simple `.csv` file with the name of the pictures and the corresponding coordinates
- A Markdown file (`.md`), containing the pictures and the coordinates (with a section for each picture). This can be useful if you want to add a quick description to each picture later on (the name of the town/mountain/river in the picture, …). You could use it to create a photo album afterward, for example.
- A `.kml` file, with the position of each picture and a link to it. It can be imported in programs such as Google Earth. Clicking on the marker shows the picture.

There is also a second script, `track_csv_to_kml.py` that will convert the `.csv` file with the airplane trajectory to a `.kml` file.
This script is mainly useful if you forgot to download/save the `.kml` file from your preferred website/program.

## Example
There are a few test pictures and a test aircraft track (as well as the script used to generate it) in the `./example/` folder.
They show a fictitious flight above the Greenland where you would first see the ocean (blue picture), then the coast (blue and white picture) and finally the snow covered land (white picture).
This way you can see the output of the scripts or test your installation.

## Usage
Note : Outputting `.kml` requires the `simplekml` Python library. You can disable the `.kml` output if you want (set `output_kml = False`), this library won't be needed then.

1. Download the relevant aircraft track from your favorite flight tracking website (Flighradar24, ...) as a `.csv` file (You can also download the `.kml` for good measure, although we will not use it here.). To find the correct track, you can search by flight number (c.f. your plane ticket), and then by date. Downloading the track might require an account and the download might be limited in time, depending on the website.
2. Open `flight_pictures_geoloc.py` and fill in the appropriate settings (`Settings` section, at the top of the file).
3. Launch the script
5. If you haven't downloaded the `.kml` file, and you want to display the trajectory in, say, Google Earth, you can fill in the settings in `track_csv_to_kml.py` and run it.
6. Enjoy ! (Add description to the pictures in the Markdown file, import the pictures in Google Earth, ...)

## Dependencies
This script has been tested in Python 3.12 & 3.13, but it should probably work in older Python 3.x versions.

The following modules are required :
- `pandas` to load `.csv` files. For installation, see the [official documentation](https://pandas.pydata.org/docs/getting_started/install.html).
- `numpy` for some very light computations (Note : `numpy` is a dependency of `pandas`, anyway)
- (Optional) `simplekml` to write `.kml` files. You can find the documentation here : [simplekml](https://simplekml.readthedocs.io/en/latest/index.html).

## License
This project is licensed under [GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.en.html).

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.




