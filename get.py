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
from plot import PlotStats
from common import OsRelated
from params import VideoParameters

class GetStats:
    """
    Contains the definitions for file handling, uses wrappers
    """
    def get_multiple_vid(self, par):
        #TODO
        return 0

    def get_single_vid(self, par):
        """
        List videos in in_path, plays them to get statistics anr return path
        to the vstat file
        """
        #TODO: Modify function to handle VideoParameters object

        #Check that parameters are not missing
        if par is not VideoParameters:
            print "Expect a VideoParameters object"
            return -1

        #Rebase script to out_path (to save the vstat files in correct location)
        if not os.path.exists(out_path):
            os.makedirs(out_path)
        os.chdir(out_path)

        #If in_path is a directory: list files in folder
        print "================================"
        if os.path.isdir(in_path):
            print "Processing folder"
            in_path_list = OsRelated.list_files_in_dir(in_path, extensions)
            if not isinstance(extensions, (list, tuple)): #received a int =error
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
            if handle_mplayer(files, out_path, framerate) < 0: #mplayer crashed
                print "Displayed data will be incomplete"
                self.count_failed += 1
            else:
                self.count_success += 1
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
                PlotStats.plot_vid_data(stat_file, out_path, framerate, display, save)
                #Remove vstats file
                os.remove(stat_file)

        return (self.count_success, self.count_failed)

class Wrapper:
    """
    Contains the wrappers for mplayer, ffprobe...)
    """
    def handle_mplayer(in_file, out_path, fps):
        """
        Calls mplayer to play video with vstats activated
        to create a statistics file to be parsed for plotting
        """
        if (not isinstance(in_file, str)
            or not isinstance(out_path, str)
            or not isinstance(fps, int)):
            print "One of the parameter is incorrect !"
            return -1
        if not os.path.isfile(in_file) or not os.path.isdir(out_path):
            print "in_file and/or out_path doesn't exist"
            return -1
        if fps < 1 or fps > 240:
            print "The framerate provided is incorrect"
            return -1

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

if __name__ == "__main__":
    print "This part is not meant to be called directly"
