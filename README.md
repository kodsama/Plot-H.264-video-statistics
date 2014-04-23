mplayer - plot H.264 video data
======================

Draw statistics about H.264 video(s) in a folder pr a single video.
Information are provided by mplayer vstats.

Supported operations:
Draw statistics from a single video file and then display and/or save it as png
Draw statistics from video files in a folder (selected extensions)

Information :
Bitrate (from mplayer, average, custom instantanious)
Frame sizes
QP values

Usage
-----

    $ Get command list
    $ ./main.py -h
    $ Draw statistics from a folder of .mkv and .ps files (25 fps) to png files
    $ ./main.py -i input/folder -o output/folder -f 25 -e mkv ps -s
    $ Display statistics from a file (25 fps by default)
    $ ./main.py -i input/file.mp4 -d

Files
-----
* get.py : video parsing file, handles mplayer and calls the plot functions
* plot.py : plotting functions, get data from mplayer vstats files
* common.py : contains common general usage functions
* params.py : contains the objects used by the functions
* main.py : Wrapper for CLI calls