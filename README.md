mplayer - plot H.264 video data
======================

Draw statistics about H.264 video(s) in a folder pr a single video.
Information are provided by mplayer vstats.

Supported operations:
Draw statistics from a single video files into png files or display it
Draw statistics from an existing vstats file into png files
Draw statistics from video files in a folder (selected extensions) into png file
Draw statistics from existing vstats file in a folder into png or display it

Information :
Bitrate (from mplayer, average, custom instantanious)
Frame sizes
QP values

Usage
-----

    $ ./get_vid_data.py -h
    $ ./plot_vid_data.py -h
    $ ./get_vid_data.py -i input/folder -o output/folder -f 25 -e mkv ps
    $ ./plot_vid_data.py -i input/folder -o output/folder -f 25 -e mkv ps
    $ ./get_vid_data.py -i input/file.mp4 -f 25 -d
    $ ./plot_vid_data.py -i input/vstats_xxx.log -f 25 -d

Get command list
Get command list
Draw statistics from a folder of .mkv and .ps files (25 fps) to png files
Draw statistics from a folder of vstats.log files (25 fps) to png files
Display statistics from a file (25 fps)
Display statistics from a vstats file (25 fps)

Files
-----
* get_vid_data.py : video parsing file, handles mplayer and calls the plot functions
* plot_vid_data.py : plotting functions, get data from mplayer vstats files
* general_functions.py : contains common general usage functions