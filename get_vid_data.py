#!/usr/bin/env python
# coding: utf-8
"""
Gets data from a video (most likely H.264 stream) using mplayer and plots it
"""
import os
import io
import sys
import glob
import time
from subprocess import Popen
import argparse
from plot_vid_data import plot_vid_data
from general_functions import list_files_in_dir

#------------------------------------------------------------------------------
# plot_vid_in_dir
#------------------------------------------------------------------------------
def plot_vid(in_path, out_path, extensions, framerate):
    """
    List videos in in_path, plays them to get statistics anr return path
    to the vstat file
    """

    #Check that parameters are not missing
    if (not in_path or not out_path or not extensions or not framerate):
        print "Error: at least one of the parameters is empty !"
        return -1
    if not os.path.exists(in_path):
        print "Error: in_path doesn't exist !"
        return -1
    if not isinstance(framerate, int) or framerate < 1 or framerate > 240:
        print "Error: the framerate provided is not valid !"
        return -1
    if not isinstance(extensions, (list, tuple)):
        if isinstance(extensions, str):
            extensions = (extensions,)

    #Initialize count plots to zero
    count_suceeded = 0
    count_failed = 0
    #Rebase script to out_path (to save the vstat files in correct location)
    if not os.path.exists(out_path):
        os.makedirs(out_path)
    os.chdir(out_path)

    #If in_path is a directory: list files in folder
    print "================================"
    if os.path.isdir(in_path):
        print "Processing folder"
        in_path_list = list_files_in_dir(in_path, extensions)
        if not isinstance(extensions, (list, tuple)): #received a int -> error
            return -1
    #If it is a file, only process it
    elif os.path.isfile(in_path):
        print "Processing file"
        in_path_list = (in_path,)
    #Not a file or directory, issue error
    else:
        print "Error: it seems that the in argument isn't a file or folder !"
        return -1
    print "================================"

    #Erase possible previous vstat files in folder
    for fname in glob.glob(os.path.join(out_path, 'vstats*')):
        os.remove(fname)

    print "Found %d file(s) to process." % len(in_path_list)

    for files in in_path_list:
        #Process files in folder
        filename = os.path.split(files)[1]
        print "Processing %s" % filename
        vstat_file = None
        if handle_mplayer(out_path, files, framerate) < 0: #Return < 0 indicates a crash
            print "Displayed data will be incomplete"
            count_failed += 1
        else:
            count_suceeded += 1
        #Search vstat file of the video
        for fname in glob.glob(os.path.join(out_path, 'vstats*')):
            if vstat_file is None:
                vstat_file = os.path.join(in_path, fname)
            else:
                print "ERROR: more than one vstat files are present !"
                dup_file = os.path.join(in_path, fname)
                time_file = time.ctime(os.path.getmtime(dup_file))
                time_vstat = time.ctime(os.path.getmtime(vstat_file))
                if time_file > time_vstat:
                    print "Replacing previous by newest"
                    vstat_file = os.path.join(in_path, fname)
                else:
                    print "First file found is the most up to date"

        if vstat_file is None:
            print "ERROR: Can't find vstat file"
        else:
            stat_file = os.path.splitext(os.path.split(files)[1])[0] + ".log"
            os.rename(vstat_file, stat_file)
            plot_vid_data(stat_file, out_path, framerate, 0, 1)

    return (count_suceeded, count_failed)

#------------------------------------------------------------------------------
# handle_mplayer
#------------------------------------------------------------------------------
def handle_mplayer(out_path, in_file, fps):
    """
    Calls mplayer to play video with vstats activated
    to create a statistics file to be parsed for plotting
    """
    args = []
    args.append("mplayer")
    args.append("-lavdopts vstats") #Create stats file
    args.append("-vo null") #Don't display video
    args.append("-fps %d" % fps) #Set framerate of the video
    args.append("\"%s\"" % (in_file))

    #execute mplayer
    command = ' '.join(args)
    fname = os.path.join (out_path,
                          (os.path.splitext(os.path.basename(in_file))[0] + 
                          "_mplayer_error.log"))

    with io.open(fname, 'wb') as writer, io.open(fname, 'rb', 1) as reader:
        process = Popen(command,
                        shell=True,
                        stdout=open(os.devnull, 'wb'),
                        stderr=writer)
        while process.poll() is None:
            #Mplayer crashed...
            err = reader.read()
            if len(err) > 0:
                if "MPlayer interrupted" in err:
                    print "It seems mplayer crashed..."
                    process.kill()
                    return -1
            time.sleep(0.5)

    #Mplayer didn't crash, remove logfile
    os.remove(fname)
    return 0

#------------------------------------------------------------------------------
# main
#------------------------------------------------------------------------------
def main():
    """
    Main function, call for command line
    """
    parser = argparse.ArgumentParser(description='Process arguments')
    parser.add_argument('-i', '--in', dest='in_string_path',
                        type=str, required=True,
                        default="~/", help='path to videos directory')
    parser.add_argument('-e', '--ext', dest='extensions',
                        type=str, required=True,
                        default="mp4 h264 mkv m4v", nargs='+',
                        help='extensions of files separated by spaces')
    parser.add_argument('-o', '--out', dest='out_string_path',
                        type=str, required=True,
                        default="~/Plots", help='path to output plots')
    parser.add_argument('-f', '--fps', dest='framerate',
                        type=int, required=False,
                        default=25, help='framerate of the input video')

    args = vars(parser.parse_args())

    #Start test scenario
    if os.path.exists(args['in_string_path']):
        success, fail = plot_vid(args['in_string_path'],
                          args['out_string_path'],
                          args['extensions'],
                          args['framerate'])
    else:
        print "The input directory/file doesn't exist !"

    print "================================"
    print ("Processed videos: %d (succeeded: %d, failed:%d)"
            % (success + fail, success, fail))

if __name__ == "__main__":
    main()
