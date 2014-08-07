mplayer - plot H.264 video data
======================
[![](http://img.shields.io/badge/license-GnuGPL3-brightgreen.svg)](http://img.shields.io/badge/license-GnuGPL3-brightgreen.svg)
[![GitHub version](https://badge.fury.io/gh/MaralAfris%2FPlot-H.264-video-statistics.svg)](http://badge.fury.io/gh/MaralAfris%2FPlot-H.264-video-statistics)
[![Build Status](https://travis-ci.org/MaralAfris/Plot-H.264-video-statistics.svg)](https://travis-ci.org/MaralAfris/Plot-H.264-video-statistics)
[![Coverage Status](https://img.shields.io/coveralls/MaralAfris/Plot-H.264-video-statistics.svg)](https://coveralls.io/r/MaralAfris/Plot-H.264-video-statistics)

Draw statistics from H.264 video(s) (single video or in a folder).
Information are provided by mplayer vstats and then displayed as graphs.

Supported operations:
Draw statistics from a single video file and then display these on a graph
Draw statistics from video files in a folder (providing video extensions)
Save graphs to a png files and statistics from mplayer to a stat files
Manipulate the graphs when displayed by zooming, adding frame type markers.

Information :
Bitrate (from mplayer, average, custom instant bitrate on a predefined window)
Frame sizes
QP values

Installation
-----
If you are running on Ubuntu/Debian just run the INSTALL.sh file
It uses apt-get and PyPi to install packages.

    $ chmod +x INSTALL.sh
    $ ./INSTALL.sh

If you use another linux distribution please feel free to complete this script and push the changes

Dependencies
-----

* mplayer (**>= 1.0**)
* python (**>= 2.7**)
* python-matplotlib
* python-numpy
* python-unittest

Usage
-----

    $ Get command list
    $ ./cli.py -h
    $ Save statistics file and png from a folder of .mkv and .ps files
    $ ./cli.py -i input/folder -o output/folder -f 25 -e mkv ps -s
    $ Display statistics from a file (25 fps, gop 30, window of 1, no markers by default)
    $ ./cli.py -i input/file.mp4 -d
    $ Display statistics from a file of a gop 2, framerate 10, with I-frame markers
    $ ./cli.py -i input/file.mp4 -d -g 2 -f 10 -m 4
    $ Display statistics from a file of a gop 2, framerate 10, with all frame markers
    $ ./cli.py -i input/file.mp4 -d -g 2 -f 10 -m 7
    $ Display statistics from a file of framerate 10 with average bitrate over 4 seconds
    $ ./cli.py -i input/file.mp4 -d -f 10 -w 4
    $ Display statistics from a file with logarithmic scale for the y axis
    $ ./cli.py -i input/file.mp4 -d -sc log
    $ Set the get plugin and parse plugin to use (then uses default as plot)
    $ ./cli.py -i input/file.mp4 -d -p get=mplayer parse=mplayer

Files
-----
* get.py : video parsing file, handles mplayer and calls the plot functions
* plot.py : plotting functions, get data from mplayer vstats files
* common.py : contains common general usage functions
* params.py : contains the objects used by the functions
* plugin.py : plugins injection handler
* cli.py : wrapper for CLI calls
* INSTALL.sh : installation shell script (installs dependencies)
* README.md : this file, contains the readme
* LICENSE : contains the licensing information

Dependencies
-----

* mplayer (>= 1.0 and < 2.0)
* python (>= 2.6 and < 3.0)
* matplotlib (python module)
* numpy (python module)
* inject (python module)

![Alt text](/../master/dependencies.jpg?raw=true "Software dependencies map")