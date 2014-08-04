#!/usr/bin/env python
# coding: utf-8
# Copyright (C) 2014 Alexandre Martins (a.k.a Maral Afris)
#
# This program is subject to the terms and conditions of the GPLv3 license
# Please refer to file 'LICENSE' of the code package.
"""
Gets data from a video (most likely H.264 stream) using mplayer and plots it
"""
import argparse
from os import path, remove
from params import VideoParameters, FolderOfVideos
import plugin
import get
import parse
import plot

def handle_direct_call():
    """
    Handles function calls from shell
    """
    try:
        arg_dict = parse_arguments()
        video_stat_plot(arg_dict)
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("handle_direct_call", err))
        return -1
    return 0

def parse_arguments():
    """
    Parse the arguments and put them in a dictionnary
    """
    parser = argparse.ArgumentParser(description='Process arguments')
    parser.add_argument('-i', '--in', dest='in_path',
                        type=str, required=True,
                        default="~/", help='path to videos directory')
    parser.add_argument('-e', '--ext', dest='extensions',
                        type=str, required=False,
                        default=None, nargs='+',
                        help='extensions of files separated by spaces')
    parser.add_argument('-o', '--out', dest='out_path',
                        type=str, required=False,
                        default=None, help='path to output plots')
    parser.add_argument('-f', '--fps', dest='framerate',
                        type=int, required=False,
                        default=25, help='framerate of the input video')
    parser.add_argument('-d', '--display', action='store_true', required=False,
                        dest='display', default=False,
                        help='display graphs')
    parser.add_argument('-s', '--save', action='store_true', required=False,
                        dest='save', default=False,
                        help='save graphs')
    parser.add_argument('-t', '--bitrate_target', dest='bitrate_target',
                        type=int, required=False,
                        default=50000, help='target bitrate (kbps) of video')
    parser.add_argument('-g', '--gop_size', dest='gop_size',
                        type=int, required=False,
                        default=30, help='Group of Pictures size in video')
    parser.add_argument('-m', '--markers', dest='frametype_markers',
                        type=int, required=False,
                        default=0,
                        help='Frame type markers plot (7:all, 4:I, 2:P, 1=B)')
    parser.add_argument('-w', '--compute_window', dest='window',
                        type=int, required=False,
                        default=1,
                        help='Size of the window in seconds to compute values')
    parser.add_argument('-sc', '--scale_y', dest='scale_y',
                        type=str, required=False,
                        default='linear',
                        help='y-axis scale (linear, log, symlog)')
    parser.add_argument('-p', '--plugins', dest='plugins',
                    type=str, required=False, nargs='+',
                    default=("get=mplayer",
                             "parse=mplayer",
                             "plot=matplotlib",
                             "algo=create_graph"),
                    help='plugins to use, example: get=mplayer plot=mplayer')

    args = vars(parser.parse_args())

    #Check arguments
    if not args['display'] and not args['save']:
        print("You must at least choose one option: display and/or save")
        return -1
    if args['save'] and args['out_path'] == None:
        print("Please specify a output path")
        return -1
    if path.isdir(args['in_path']) and args['extensions'] == None:
        print("Please specify video file(s) extension(s)")
        return -1

    #Format plugins dictionary
    args['plugins'] = dict(item.split("=") for item in args['plugins'])
    #Check that the 3 minimal plugins are provided, otherwise use default
    if not 'get' in args['plugins']:
        args['plugins']['get'] = "mplayer"
    if not 'parse' in args['plugins']:
        args['plugins']['parse'] = "mplayer"
    if not 'plot' in args['plugins']:
        args['plugins']['plot'] = "matplotlib"

    return args


def video_stat_plot(args):
    """
    Calls the functions for plotting the video statistics
    """
    #Load plugins to use
    if plugin.load_from_dict(args['plugins']) < 0:
        print("Error loading plugins")
        return -1

    #Create params instances depending on input type
    if path.isfile(args['in_path']):
        args['in_file'] = args['in_path']
        vid_properties = VideoParameters(args)
    elif path.isdir(args['in_path']):
        vid_properties = FolderOfVideos(args)
        vid_properties.create_video_tree()
    else:
        print("Path/File doesn't exist !")
        return -1

    try:
        ret = get.get_vid(vid_properties)
        if ret is None:
            ret = 999
        print("Get encountered error(s) with %d files" % ret)
        ret = parse.parse_stats(vid_properties)
        if ret is None:
            ret = 999
        print("Parse encountered error(s) with %d files" % ret)
        ret = plot.plot_vid_stats(vid_properties)
        if ret is None:
            ret = 999
        print("Plot encountered error(s) with %d file" % ret)
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("parse_single_stats", err))
        return -1

    #If we don't want to save, remove file
    if args['save'] == False:
        if isinstance(vid_properties, FolderOfVideos):
            for st_file in vid_properties.videos:
                if (st_file.stat_file is not None and
                   path.exists(st_file.stat_file) and
                   st_file.in_file != st_file.stat_file):
                    remove(st_file.stat_file)
        elif isinstance(vid_properties, VideoParameters):
            if (vid_properties.stat_file is not None and
               path.exists(vid_properties.stat_file) and
               vid_properties.in_file != vid_properties.stat_file):
                remove(vid_properties.stat_file)
        #Delete files in the software path (stored if no out_path provided)
        plugin.delete_files_in_dir(path.dirname(path.realpath(__file__)),
                                   ("stats", "log"))
    return


if __name__ == "__main__":
    handle_direct_call()
