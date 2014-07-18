#!/usr/bin/env python
# coding: utf-8
"""
Gets data from a video (most likely H.264 stream) using mplayer and plots it
"""
from os import path, chdir, rename, remove, devnull
from io import open as iopen
from subprocess import Popen
from time import sleep
from params import VideoParameters, FolderOfVideos
from glob import glob
from time import ctime
import unittest

class GetStats(object):
    """
    Contains the definitions for file handling, uses wrappers
    """
    def __init__(self):
        """
        Initialize the parameters and fills it in
        """
        return

    def newest_file_in_path(self, root_path, file_reg):
        """
        Returns the path of the newest version of a file in root_path
        The file is searched using the file_reg regular expression
        """
        got_file = None
        if not isinstance(root_path, str) or not isinstance(file_reg, str):
            print("root_path, file_reg should be %s not %s or %s"
                % (type(root_path), type(file_reg), type(str)))
            return -1
        for fname in glob(path.join(root_path, file_reg)):
            if got_file is None:
                got_file = path.join(root_path, fname)
            else:
                dup_file = path.join(root_path, fname)
                time_file = ctime(path.getmtime(dup_file))
                time_vstat = ctime(path.getmtime(got_file))
                if time_file > time_vstat:
                    #Replace old file by newest
                    got_file = path.join(root_path, fname)
        return got_file

    def get_vid(self, par):
        """
        Detects if it is a folder or file and get stats
        """
        ret = -1
        if isinstance(par, FolderOfVideos):
            ret = self.get_multiple_vid(par)
        elif isinstance(par, VideoParameters):
            ret = self.get_single_vid(par)
        else:
            print("Object type not handled")
            return -1
        return ret

    def get_multiple_vid(self, par):
        """
        Plays the videos pointed to in par and returns path to stat files
        """
        if not isinstance(par, FolderOfVideos):
            print("get_multiple_vid: %s is not %s"
                    % (type(par), type(FolderOfVideos)))
            return -1
        #Process files in folder
        par.create_video_tree()
        errors = 0
        for files in par.videos:
            filename = path.split(files.in_file)[1]
            print("Processing %s" % filename)
            if self.get_single_vid(files) < 0:
                errors += 1;
        return errors


    def get_single_vid(self, par):
        """
        Plays the video pointed to in par and returns path to stat file
        """
        if not isinstance(par, VideoParameters):
            print("get_multiple_vid: %s is not %s"
                    % (type(par), type(VideoParameters)))
            return -1
        #Check that we are good to go
        par.check_if_good_to_get()
        if not par.good_to_get:
            print("Missing parameters to fetch video")
            return -1

        #Instantiate other objects
        wrap = Wrapper()

        #Rebase script to out_path (to save the vstat files in correct location)
        if par.out_file is not None:
            if path.isfile(par.out_file):
                print("The file %s already exists ! Overwrite !" % par.out_file)
                out_dir = path.split(par.out_file)[0]
            elif path.isdir(par.out_file):
                out_dir = par.out_file
            else:
                out_dir = path.split(par.out_file)[0]
        else:
            out_dir = path.dirname(path.realpath(__file__))
        chdir(out_dir)

        if wrap.handle_mplayer(par.in_file, out_dir, par.framerate) < 0:
            #mplayer crashed
            print("Displayed data will be incomplete")
            result = 0 #0 means the video failed to get completely
        else:
            result = 1 #1 means the video stats are supposed complete

        #Search vstat file of the video
        vstat_file = self.newest_file_in_path(out_dir, 'vstats*')

        if vstat_file is None:
            print("ERROR: Can't find vstat file")
            return result
        if par.out_file is not None:
            par.set_stat_file(par.out_file + ".stats")
        else:
            print("Please provide out_file !")
            return -1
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
            print("One of the parameter is incorrect !")
            return -1
        if not path.isfile(in_file):
            print("in_file and/or out_path doesn't exist")
            return -1
        if fps < 1 or fps > 240:
            print("The framerate provided is incorrect")
            return -1

        args = []
        args.append("mplayer -speed 100")
        args.append("-lavdopts vstats") #Create stats file
        args.append("-vo null") #Don't display video
        args.append("-nosound") #Don't play sound
        args.append("-fps %d" % fps) #Set framerate of the video
        args.append("\"%s\"" % (in_file))

        #execute mplayer
        command = ' '.join(args)
        fname = path.join (out_path,
                            (path.splitext(path.basename(in_file))[0] +
                            "_mplayer_error.log"))

        print("Mplayer gets stats from \"%s\"" % path.basename(in_file))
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
                        print("It seems mplayer crashed...")
                        process.kill()
                        return -1
                sleep(0.5)

        #Mplayer didn't crash, remove logfile
        try:
            remove(fname)
        except OSError:
            pass
        return 0

class testGet(unittest.TestCase):
    """
    Unittest
    """
    stats = GetStats()

    def test_newest_file_in_path(self):
        """
        unittest for list_files_in_dir
        """
        #Check success (parent should have python files)
        folder = path.dirname(path.realpath(__file__))
        res = self.stats.newest_file_in_path(folder, '*')
        self.failUnless(isinstance(res, str))
        #Check stupid parameters
        res = self.stats.newest_file_in_path(10, '*')
        self.failIf(isinstance(res, str) or res > 0)
        res = self.stats.newest_file_in_path(folder, 10)

    def test_get_vid(self):
        """
        unittest for get_vid
        """
        self.failIf(self.stats.get_vid(8) > 0)
        self.failIf(self.stats.get_vid("Duh") > 0)

    def test_get_multiple_vid(self):
        """
        unittest for get_multiple_vid
        """
        self.failIf(self.stats.get_multiple_vid(8) > 0)
        self.failIf(self.stats.get_multiple_vid("Duh") > 0)

    def test_get_single_vid(self):
        """
        unittest for get_single_vid
        """
        self.failIf(self.stats.get_single_vid(8) > 0)
        self.failIf(self.stats.get_single_vid("Duh") > 0)

if __name__ == "__main__":
    unittest.main()
