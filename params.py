#!/usr/bin/env python
# coding: utf-8
# Copyright (C) 2014 Alexandre Martins (a.k.a Maral Afris)
#
# This program is subject to the terms and conditions of the GPLv3 license
# Please refer to file 'LICENSE' of the code package.
"""
Functions parameter object
"""
from os import path, mkdir
from plugin import list_files_in_dir
import unittest

class VideoParameters(object):
    """
    Contains parameters for different functions
    Checks if they seem valid before changing them
    If an invalid value is provided, parameter is resetted to default
    """

    def __init__(self, *args):
        """
        Initialize the parameters and fills it in
        """
        self.in_file = None     #Video file to play
        self.out_file = None    #Output files path & name related to video
        self.out_path = None    #Output files path & name related to video
        self.stat_file = None   #Video stat file
        self.plugins = []       #Plugins dictionnary (get, parse, plot...)
        self.framerate = None
        self.display = False
        self.save = False
        self.frametype_markers = 0 #Markers to activate mask (uses IPB mask)
        self.window = 1         #Window in seconds to use for computations
        self.create_out_dir = True
        self.good_to_get = False
        self.good_to_parse = False
        self.good_to_plot = False
        self.bitrate_target = 50000
        self.gop_size = 30
        self.scale_y = 'linear'
        self.vid_data = {}      #Dictionnary containing retrieved video data

        self.map = {
            'out_path' : self.set_out_path,
            'in_file': self.set_in_file,
            'out_file' : self.set_out_file,
            'stat_file' : self.set_stat_file,
            'plugins' : self.set_plugins,
            'framerate' : self.set_framerate,
            'display' : self.set_display,
            'save' : self.set_save,
            'frametype_markers' : self.set_frametype_markers,
            'window' : self.set_window,
            'gop_size' : self.set_gop,
            'scale_y' : self.set_scale_y,
            'bitrate_target' : self.set_bitrate_target
            }

        if isinstance(args, (list, tuple)):
            if len(args) > 0 and isinstance(args[0], dict):
                for key, value in sorted(args[0].items()):
                    try:
                        self.map[key](value)
                    except KeyError:
                        pass


    def check_if_good_to_get(self):
        """
        Check that every needed parameter is set for getting video stats
        Parameters must be set through the class functions to ensure
        that they are the correct type
        """
        if (not isinstance(self.in_file, str) or
            not path.isfile(self.in_file) or
            not 'get' in self.plugins):
            self.good_to_get = False
        else:
            self.good_to_get = True
        return self.good_to_get


    def check_if_good_to_parse(self):
        """
        Check that every needed parameter is set for parse the video stats
        Parameters must be set through the class functions to ensure
        that they are the correct type
        """
        if (not isinstance(self.stat_file, str) or
            not path.isfile(self.stat_file) or
            not 'parse' in self.plugins):
            self.good_to_parse = False
        else:
            self.good_to_parse = True
        return self.good_to_parse


    def check_if_good_to_plot(self):
        """
        Check that every needed parameter is set to plot graphs from stats
        Parameters must be set through the class functions to ensure
        that they are the correct type
        """
        if self.display == False and self.save == False:
            self.good_to_plot = False
        elif not isinstance(self.out_file, str) and self.save == True:
            self.good_to_plot = False
        else:
            self.good_to_plot = True
        if not isinstance(self.frametype_markers, int):
            self.good_to_plot = False
        return self.good_to_plot


    def set_in_file(self, string):
        """
        Check and set the file path parameter
        """
        #Reset variable as we changed the input file
        self.good_to_get = False

        if isinstance(string, str):
            string = path.abspath(string)
        else:
            print("in_file:%s is not %s" % (type(string), str))
            return -1
        if not path.isfile(string):
            print("in_file doesn't exist !")
            return -1
        self.in_file = string
        #Check if it is a stat file, if yes assign to stat_file
        if path.splitext(self.in_file)[1] == ".stats":
            self.set_stat_file(self.in_file)
        #Changed the input file, may have to re-compute output file
        if isinstance(self.out_path, str):
            self.set_out_file()
        return 0


    def set_out_file(self):
        """
        Check and set the output file path
        """
        #Reset variable as we changed the input file
        self.good_to_get = False

        if isinstance(self.out_path, str):
            if isinstance(self.in_file, str):
                no_ext_file = path.splitext(self.in_file)[0]
                self.out_file = path.join(self.out_path,
                                             path.split(no_ext_file)[1])
            else:
                print("Can't set out_file, need in_file")
                self.out_file = None
                return -1
        else:
            print("No out_path provided. What can we do ?")
            self.out_file = None
            return -1
        return 0

    def set_out_path(self, string):
        """
        Check and set the output file path
        """
        if isinstance(string, str):
            string = path.abspath(string)
        else: #No output option, use run directory as output
            string = path.dirname(path.abspath(__file__))

        #If we provided a file, get the path out
        if path.isfile(string):
            self.out_path = path.dirname(string)
        #It is already an existing path
        elif path.isdir(string):
            self.out_path = string
        #We need to create the folder
        elif not path.exists(string):
            if self.create_out_dir:
                try:
                    mkdir(string)
                except OSError:
                    print("Error while creating out_path")
                    self.out_path = None
                    return -1
            else:
                print("out_path doesn't exist and can't be created")
                self.out_path = None
                return -1
            self.out_path = string
        else:
            print("Jesus, we created a monster ! It is not a file or folder !")
            self.out_path = None
            return -1
        #Changed the output path, may have to re-compute output file
        if self.in_file is not None:
            self.set_out_file()
        return 0

    def set_stat_file(self, string):
        """
        Check and set the output file path
        """
        #Reset variable as we changed the stat file
        self.good_to_plot = False
        if isinstance(string, str) and path.isfile(path.abspath(string)):
            self.stat_file = path.abspath(string)
        else:
            print("stat_file:%s is not %s or exist ?" % (type(string), str))
            self.stat_file = None
            return -1
        return 0


    def set_plugins(self, dictionnary):
        """
        Set plugins to use
        """
        if isinstance(dictionnary, dict):
            for value in dictionnary:
                self.plugins = dictionnary.copy()
        else:
            print("plugins:%s is not %s" % (type(dictionnary), dict))
            return -1
        return 0


    def set_framerate(self, value):
        """
        Check and set the save parameter
        """
        if isinstance(value, int):
            self.framerate = value
        else:
            print("It seems that the framerate is not an int")
            self.framerate = None
            return -1
        if not 1 < value < 240:
            print("Framerate provided is not realistic")
            self.framerate = None
            return -1
        return 0


    def set_display(self, boolean):
        """
        Check and set the display parameter
        """
        if isinstance(boolean, bool):
            self.display = boolean
        else:
            print("display:%s is not %s" % (type(boolean), bool))
            self.display = None
            return -1
        return 0


    def set_save(self, boolean):
        """
        Check and set the save parameter
        """
        if isinstance(boolean, bool):
            self.save = boolean
        else:
            print("save:%s is not %s" % (type(boolean), bool))
            self.save = None
            return -1
        return 0

    def set_frametype_markers(self, value):
        """
        Check and set the frametype_markers parameter
        """
        if isinstance(value, int):
            self.frametype_markers = value
        else:
            print("frametype_markers:%s is not %s" % (type(value), int))
            self.frametype_markers = None
            return -1
        if not 0 <= value <= 7:
            print("frametype_markers provided is not realistic")
            print("Set the mask to mark frames in the plot (-m followed by):")
            print("IPB  Ixx  xPx  xxB  IPx  IxB  xPB  none")
            print("111  100  010  001  110  101  011  000")
            print(" 7    4    2    1    6    5    3    0")
            self.frametype_markers = None
            return -1
        return 0

    def set_window(self, value):
        """
        Check and set the window parameter
        """
        if isinstance(value, int):
            self.window = value
        else:
            print("window:%s is not %s" % (type(value), int))
            self.window = None
            return -1
        if not 0 < value < 100000:
            print("window:window provided is not realistic")
            self.window = None
            return -1
        return 0

    def set_create_out_dir(self, boolean):
        """
        Check and set the save parameter
        """
        if isinstance(boolean, bool):
            self.create_out_dir = boolean
        else:
            print("create_out_dir:%s is not %s" % (type(boolean), bool))
            self.create_out_dir = None
            return -1
        return 0

    def set_gop(self, value):
        """
        Check and set the save parameter
        """
        if isinstance(value, int):
            self.gop_size = value
        else:
            print("gop_size:%s is not %s" % (type(value), int))
            self.gop_size = None
            return -1
        if not 1 < value < 99999:
            print("gop size provided is not realistic")
            self.gop_size = None
            return -1
        return 0

    def set_scale_y(self, string):
        """
        Check and set the save parameter
        """
        if isinstance(string, str):
            string = string.lower()
            if string == "linear" or string == "log" or string == "symlog":
                self.scale_y = string
            else:
                print("scale_y:%s is not linear, log, symlog" % string)
                self.scale_y = 'linear'
                return -1
        else:
            print("scale_y:%s is not %s" % (type(string), str))
            print("Please provide linear, log or symlog")
            self.scale_y = 'linear'
            return -1
        return 0


    def set_bitrate_target(self, value):
        """
        Check and set the save parameter
        """
        if isinstance(value, int):
            self.bitrate_target = value
        else:
            print("bitrate_target:%s is not %s" % (type(value), int))
            self.bitrate_target = 50000
            return -1
        if not 1 < value < 9999999:
            print("Bitrate target provided is not realistic")
            self.bitrate_target = 50000
            return -1
        return 0


class FolderOfVideos(VideoParameters):
    """
    Contains parameters for videos in a folder
    Inherit from VideoParameters
    """

    def __init__(self, *args):
        """
        Initialize the parameters and fills it in
        """
        self.in_path = None     #Video folder with file(s) to play
        self.out_path = None    #Output files path & name related to video
        self.extensions = None
        self.in_file = None     #Video file to play
        self.out_file = None    #Output files path & name related to video
        self.stat_file = None   #Video stat file
        self.plugins = []       #Plugins dictionnary (get, parse, plot...)
        self.framerate = None
        self.display = False
        self.save = False
        self.frametype_markers = 0 #Markers to activate mask (uses IPB mask)
        self.window = 1         #Window in seconds to use for computations
        self.create_out_dir = True
        self.bitrate_target = 50000
        self.gop_size = 30
        self.scale_y = 'linear'
        self.videos = []       #Contains the list of videos in the folder

        self.map = {
            'out_path' : self.set_out_path,
            'in_path': self.set_in_path,
            'extensions' : self.set_extensions,
            'plugins' : self.set_plugins,
            'framerate' : self.set_framerate,
            'display' : self.set_display,
            'save' : self.set_save,
            'frametype_markers' : self.set_frametype_markers,
            'window' : self.set_window,
            'gop_size' : self.set_gop,
            'scale_y' : self.set_scale_y,
            'bitrate_target' : self.set_bitrate_target
            }

        if isinstance(args, (list, tuple)):
            if len(args) > 0 and isinstance(args[0], dict):
                for key, value in sorted(args[0].items()):
                    try:
                        self.map[key](value)
                    except KeyError:
                        pass


    def set_in_path(self, string):
        """
        Check and set the file path parameter
        """
        if not isinstance(string, str):
            print("in_path:%s is not %s" % (type(string), str))
            self.in_path = None
            return -1

        if not path.isdir(path.abspath(string)):
            print("in_path: input path doesn't exist !")
            self.in_path = None
            return -1
        else:
            self.in_path = path.abspath(string)
        return 0

    def set_extensions(self, ext_list):
        """
        Check and set the extensions to search for
        """
        if isinstance(ext_list, (list, tuple)):
            self.extensions = ext_list
        else:
            self.extensions = None
            return -1
        return 0

    def create_video_tree(self):
        """
        Create a tree of VideoParameters for each videos to process
        """
        in_path_list = list_files_in_dir(self.in_path, self.extensions)
        print("Found %d file(s)." % len(in_path_list))
        #Create dictionnary with options from daddy class
        arg = {}
        arg['out_path'] = self.out_path
        if not isinstance(self.plugins, dict):
            print("plugins:%s is not %s" % (type(self.plugins), str))
            return -1
        for key, value in list(self.plugins.items()):
            arg[key] = value
        arg['framerate'] = self.framerate
        arg['display'] = self.display
        arg['save'] = self.save
        arg['frametype_markers'] = self.frametype_markers
        arg['window'] = self.window
        arg['gop_size'] = self.gop_size
        arg['bitrate_target'] = self.bitrate_target
        arg['plugins'] = self.plugins.copy()
        #Create child class per video and add them to daddy
        for files in in_path_list:
            #Create child and feed him
            arg['in_file'] = files
            video = VideoParameters(arg)
            #Check if the child is mature
            chk = video.check_if_good_to_get()
            if chk != True:
                continue
            #If mature, append to daddy
            self.videos.append(video)
        if len(self.videos) < len(in_path_list):
            diff = abs(len(self.videos) - len(in_path_list))
            print("create_video_tree: failed to append %d files" % diff)
            return -1
        return 0


class TestParams(unittest.TestCase):
    """
    Unittest
    """

    vid = VideoParameters()
    fol = FolderOfVideos()

    def test_video_parameters(self):
        """
        unittest for the VideoParameters class
        Note: the order counts in the function calls
        """
        #Check set_out_path (should always return a existing folder)
        folder = path.dirname(path.realpath(__file__))
        self.vid.set_out_path(folder)
        self.failUnless(path.isdir(self.vid.out_path))
        self.vid.set_out_path(folder + "params.py")
        self.failUnless(path.isdir(self.vid.out_path))
        self.vid.set_out_path(8)
        self.failUnless(path.isdir(self.vid.out_path))

        #Check set_in_file
        fil = path.realpath(__file__)
        self.vid.in_file = None
        self.vid.set_in_file(fil + "Nothing--")
        self.failIf(isinstance(self.vid.in_file, str))
        self.vid.set_in_file(8)
        self.failUnless(not isinstance(self.vid.in_file, str))
        self.vid.set_in_file(fil)
        self.failUnless(path.isfile(self.vid.in_file))
        self.vid.set_in_file(8) #Should stay valid
        self.failUnless(isinstance(self.vid.in_file, str))

        #Check set_out_file
        self.vid.set_in_file(fil)
        self.failUnless(path.isfile(self.vid.in_file))
        folder = path.dirname(path.realpath(__file__))
        self.vid.set_out_path(folder)
        self.failUnless(path.isdir(self.vid.out_path))
        self.vid.set_out_file()
        self.failUnless(isinstance(self.vid.out_file, str))
        self.vid.in_file = 8
        self.vid.set_out_file()
        self.failIf(isinstance(self.vid.out_file, str))
        self.vid.in_file = fil
        self.vid.out_path = 8
        self.vid.set_out_file()
        self.failIf(isinstance(self.vid.out_file, str))

        #Check set_stat_file
        self.vid.set_stat_file(fil)
        self.failUnless(isinstance(self.vid.stat_file, str))
        self.vid.set_stat_file(8)
        self.failIf(isinstance(self.vid.stat_file, str))

        #Check set_plugins
        self.vid.plugins = 0
        self.vid.set_plugins(8)
        self.failIf(isinstance(self.vid.plugins, dict))
        plugs = {'get': "mplayer", 'parse': "mplayer", 'plot': "matplotlib"}
        self.vid.set_plugins(plugs)
        self.failUnless(isinstance(self.vid.plugins, dict))

        #Check set_framerate
        self.vid.set_framerate(8)
        self.failUnless(isinstance(self.vid.framerate, int))
        self.vid.set_framerate("mplayer")
        self.failIf(isinstance(self.vid.framerate, (int, str)))
        self.vid.set_framerate(0)
        self.failIf(isinstance(self.vid.framerate, int) and
                    self.vid.framerate < 1)

        #Check set_display
        self.vid.set_display(True)
        self.failUnless(self.vid.display)
        self.vid.set_display(False)
        self.failIf(self.vid.display)
        self.vid.set_display("Nothing")
        self.failIf(isinstance(self.vid.display, bool))

        #Check set_save
        self.vid.set_save(True)
        self.failUnless(self.vid.save)
        self.vid.set_save(False)
        self.failIf(self.vid.save)
        self.vid.set_save("Nothing")
        self.failIf(isinstance(self.vid.save, bool))

        #Check set_frametype_markers
        self.vid.set_frametype_markers(8)
        self.failIf(isinstance(self.vid.frametype_markers, int))
        self.vid.set_frametype_markers("mplayer")
        self.failIf(isinstance(self.vid.frametype_markers, (int, str)))
        self.vid.set_frametype_markers(0)
        self.failUnless(isinstance(self.vid.frametype_markers, int))

        #Check set_window
        self.vid.set_window(8)
        self.failUnless(isinstance(self.vid.window, int))
        self.vid.set_window("mplayer")
        self.failIf(isinstance(self.vid.window, (int, str)))
        self.vid.set_window(0)
        self.failIf(isinstance(self.vid.window, int))

        #Check set_gop
        self.vid.set_gop(8)
        self.failUnless(isinstance(self.vid.gop_size, int))
        self.vid.set_gop("mplayer")
        self.failIf(isinstance(self.vid.gop_size, (int, str)))
        self.vid.set_gop(0)
        self.failIf(isinstance(self.vid.gop_size, int))

        #Check set_scale_y
        self.vid.set_scale_y(8)
        self.failUnless(self.vid.scale_y == "linear")
        self.vid.set_scale_y("LOG")
        self.failUnless(isinstance(self.vid.scale_y, str))
        self.failUnless(self.vid.scale_y == "log")
        self.vid.set_scale_y("mplayer")
        self.failUnless(self.vid.scale_y == "linear")

        #Check set_bitrate_target
        self.vid.set_bitrate_target(8)
        self.failUnless(isinstance(self.vid.bitrate_target, int))
        self.vid.set_bitrate_target("mplayer")
        self.failIf(isinstance(self.vid.bitrate_target, str))
        self.vid.set_bitrate_target(0)
        self.failIf(self.vid.bitrate_target == 0)

    def test_folder_of_video(self):
        """
        unittest for the FolderOfVideos class
        Note: the order counts in the function calls
        """
        #Check set_in_path (should always return a existing folder)
        folder = path.dirname(path.realpath(__file__))
        self.fol.set_in_path(folder)
        self.failUnless(path.isdir(self.fol.in_path))
        self.fol.set_in_path(folder + "/params.py")
        self.failUnless(self.fol.in_path is None)
        self.fol.set_in_path(8)
        self.failUnless(self.fol.in_path is None)

        #Check set_extensions
        self.fol.set_extensions("pdf")
        self.failUnless(self.fol.extensions is None)
        self.fol.set_extensions(0)
        self.failUnless(self.fol.extensions is None)
        self.fol.set_extensions(("py", "pip"))
        self.failUnless(isinstance(self.fol.extensions, (list, tuple)))

        #Check create_video_tree
        folder = path.dirname(path.realpath(__file__))
        self.fol.in_path = folder
        self.fol.extensions = ("py",)
        self.fol.out_path = folder
        self.fol.plugins = {
            'get': "mplayer",
            'parse': "mplayer",
            'plot': "matplotlib"
            }
        self.fol.framerate = 8
        self.fol.display = False
        self.fol.save = True
        self.fol.frametype_markers = 0
        self.fol.window = 1
        self.fol.gop_size = 10
        self.fol.bitrate_target = 50
        self.fol.create_video_tree()
        self.failUnless(len(self.fol.videos) > 1)

if __name__ == "__main__":
    unittest.main()
