#!/usr/bin/env python
# coding: utf-8
"""
Gets data from a video (most likely H.264 stream) using mplayer and plots it
"""
from os import path, chdir, rename, remove, devnull
from io import open as iopen
from subprocess import Popen
from time import sleep
from plot import PlotStats
from common import list_files_in_dir, newest_file_in_path
from params import VideoParameters, FolderOfVideos

class GetStats(object):
    """
    Contains the definitions for file handling, uses wrappers
    """
    def __init__(self):
        """
        Initialize the parameters and fills it in
        """
        return


    def get_vid(self, par):
        """
        Detects if it is a folder or file and get stats
        """
        if isinstance(par, FolderOfVideos):
            self.get_multiple_vid(par)
        elif isinstance(par, VideoParameters):
            self.get_single_vid(par)
        else:
            print "Object type not handled"
            return -1

    def get_multiple_vid(self, par):
        #TODO
        return 0
        ##If in_path is a directory: list files in folder
        #print "================================"
        #if path.isdir(in_path):
            #print "Processing folder"
            #in_path_list = OsRelated.list_files_in_dir(in_path, extensions)
            #if not isinstance(extensions, (list, tuple)): #received a int =error
                #return -1
        #print "Found %d file(s) to process." % len(in_path_list)
        #for files in in_path_list:
            ##Process files in folder
            #filename = path.split(files)[1]
            #print "Processing %s" % filename
            #vstat_file = None
            #if handle_mplayer(files, out_path, framerate) < 0: #mplayer crashed
                #print "Displayed data will be incomplete"
                #self.count_failed += 1
            #else:
                #self.count_success += 1
            ##Search vstat file of the video
            #for fname in glob.glob(path.join(out_path, 'vstats*')):
                #if vstat_file is None:
                    #vstat_file = path.join(in_path, fname)
                #else:
                    #print "ERROR: more than one vstat files are present !"
                    #dup_file = path.join(in_path, fname)
                    #time_file = time.ctime(path.getmtime(dup_file))
                    #time_vstat = time.ctime(path.getmtime(vstat_file))
                    #if time_file > time_vstat:
                        #print "Replacing previous by newest"
                        #vstat_file = path.join(in_path, fname)
                    #else:
                        #print "First file found is the most up to date"


    def get_single_vid(self, par):
        """
        Plays the video pointed to in par, plays it an returns path to stat file
        """
        #Check that we are good to go
        try:
            par.check_if_good_to_get()
        except:
            print "Error checking if good to get, is object VideoParameters ?"
            return -1
        if not par.good_to_get:
            print "Missing parameters to fetch video"
            return -1

        #Instantiate other objects
        wrap = Wrapper()
        plot = PlotStats()

        #Rebase script to out_path (to save the vstat files in correct location)
        if par.out_file is not None:
            out_dir = path.split(par.out_file)[0]
        else:
            out_dir = path.dirname(path.realpath(__file__))
        chdir(out_dir)

        if wrap.handle_mplayer(par.in_file, out_dir, par.framerate) < 0:
            #mplayer crashed
            print "Displayed data will be incomplete"
            result = 0 #0 means the video failed to get completely
        else:
            result = 1 #1 means the video stats are supposed complete

        #Search vstat file of the video
        vstat_file = newest_file_in_path(out_dir, 'vstats*')

        if vstat_file is None:
            print "ERROR: Can't find vstat file"
            return result
        if par.out_file is not None:
            par.stat_file = par.out_file + ".stats"
        else:
            par.stat_file = path.join(out_dir,path.split(path.splitext(par.in_file)[0])[1])
            par.stat_file += ".stats"
        rename(vstat_file, par.stat_file)
        return result


class Wrapper(object):
    """
    Contains the wrappers for mplayer, ffprobe...)
    """
    def handle_mplayer(self, in_file, out_path, fps):
        """
        Calls mplayer to play video with vstats activated
        to create a statistics file to be parsed for plotting
        """
        if (not isinstance(in_file, str)
            or not isinstance(out_path, str)
            or not isinstance(fps, int)):
            print "One of the parameter is incorrect !"
            return -1
        if not path.isfile(in_file):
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
        fname = path.join (out_path,
                            (path.splitext(path.basename(in_file))[0] +
                            "_mplayer_error.log"))

        with iopen(fname, 'wb') as writer, iopen(fname, 'rb', 1) as reader:
            process = Popen(command,
                            shell=True,
                            stdout=open(devnull, 'wb'),
                            stderr=writer)
            while process.poll() is None:
                #Mplayer crashed...
                err = reader.read()
                if len(err) > 0:
                    if "MPlayer interrupted" in err:
                        print "It seems mplayer crashed..."
                        process.kill()
                        return -1
                sleep(0.5)

        #Mplayer didn't crash, remove logfile
        try:
            remove(fname)
        except OSError:
            pass
        return 0

if __name__ == "__main__":
    print "This part is not meant to be called directly"
