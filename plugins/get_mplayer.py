#!/usr/bin/env python
# coding: utf-8
"""
Gets data from a video (most likely H.264 stream) using mplayer
"""
from os import path, remove, devnull
from io import open as iopen
from subprocess import Popen
from time import sleep
import unittest

def get(in_file, out_path, fps):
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
    fname = path.join(out_path,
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
    except OSError as err:
        print("get: %s when removing logfile" % err)
    return 0


class TestGetMplayerPlugin(unittest.TestCase):
    """
    Unittest
    """
    def test_get(self):
        """
        unittest for load_from_dict
        """
        #Stupid parameters
        self.failUnless(get(None, None, None) < 0)
        self.failUnless(get(8, 8, 8) < 0)
        self.failUnless(get("str", "str", None) < 0)
        self.failUnless(get("str", "str", 10) < 0)
        #Working parameters
        file_in = path.realpath(__file__)
        folder = path.dirname(file_in)
        self.failIf(get(file_in, folder, 10) < 0)

if __name__ == "__main__":
    unittest.main()
