#!/usr/bin/env python
# coding: utf-8
"""
Functions parameter object
"""
from os import path, mkdir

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
        self.stat_file = None   #Video stat file
        self.software = None    #Software/path to call
        self.framerate = None
        self.display = False
        self.save = False
        self.create_out_dir = True
        self.good_to_get = False
        self.good_to_plot = False
        self.bitrate_target = 50000
        self.gop_size = 30

        self.map = {
            'in_file': self.set_in_file,
            'out_file' : self.set_out_file,
            'stat_file' : self.set_stat_file,
            'software' : self.set_software,
            'framerate' : self.set_framerate,
            'display' : self.set_display,
            'save' : self.set_save,
            'gop_size' : self.set_gop,
            'bitrate_target' : self.set_bitrate_target
            }

        for key, value in sorted(args[0].iteritems()):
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
        if (self.in_file is None or
            (self.out_file is None and self.save == True) or
            self.software is None or
            self.framerate is None):
            self.good_to_get = False
        elif self.display == False and self.save == False:
            self.good_to_get = False
        else:
            self.good_to_get = True
        return 0


    def check_if_good_to_plot(self):
        """
        Check that every needed parameter is set to plot graphs from stats
        Parameters must be set through the class functions to ensure
        that they are the correct type
        """
        if (self.stat_file is None or self.framerate is None):
            self.good_to_plot = False
        elif self.display == False and self.save == False:
            self.good_to_plot = False
        else:
            self.good_to_plot = True
        return 0


    def set_in_file(self, string):
        """
        Check and set the file path parameter
        """
        #Reset variables as we changed the input file
        self.good_to_get = False
        self.good_to_plot = False
        self.out_file = None

        try:
            string = str(string)
        except ValueError:
            print "the path provided is not a string"
            self.in_file = None
            return -1

        if not path.isfile(path.abspath(string)):
            print "Error: input file doesn't exist !"
        else:
            self.in_file = path.abspath(string)
        return 0


    def set_out_file(self, string):
        """
        Check and set the output file path
        """
        self.good_to_get = False
        self.good_to_plot = False

        try:
            string = str(string)
        except ValueError:
            print "the path provided is not a string"
            self.out_file = None
            return -1

        if string is None or "None" in string:
            if self.save is False:
                self.out_file = None
                return 0
        print path.splitext(string)[1]
        if path.isfile(path.abspath(string)):
            self.out_file = path.abspath(string)
        elif path.splitext(string)[1] == "":
            if self.in_file is not None:
                if not path.isdir(string):
                    if self.create_out_dir:
                        try:
                            mkdir(string)
                        except OSError:
                            print "Error while creating the output folder"
                            self.out_file = None
                            return -1
                    else:
                        print "Folder doesn't exist and can't be created"
                        self.out_file = None
                        return -1
                no_ext_file = path.splitext(self.in_file)[0]
                self.out_file = path.join(string,
                                             path.split(no_ext_file)[1])
            else :
                print "Can't set the output_path, need input file"
        else:
            print "Shoudn't be here"
        return 0


    def set_stat_file(self, string):
        """
        Check and set the output file path
        """
        try:
            string = str(string)
        except ValueError:
            print "the path provided is not a string"
            self.stat_file = None
            return -1

        if path.isfile(path.abspath(string)):
            self.stat_file = path.abspath(string)
        else :
            print "It seems that the stat file doesn't exist"
            return -1
        return 0


    def set_software(self, string):
        """
        Check and set the software command or path
        """
        try:
            string = str(string)
        except ValueError:
            print "the software command/path provided is not a string"
            self.software = None
            return -1
        self.software = string
        return 0


    def set_framerate(self, value):
        """
        Check and set the save parameter
        """
        try:
            value = int(value)
        except ValueError:
            print "It seems that the framerate is not an int"
            self.framerate = None
            return -1
        if not 1 < value < 240:
            print "Framerate provided is not realistic"
            self.framerate = None
            return -1
        self.framerate = value
        return 0


    def set_display(self, boolean):
        """
        Check and set the display parameter
        """
        try:
            boolean = int(boolean)
        except ValueError:
            print "It seems that display is not a boolean"
            self.display = False
        else:
            self.display = boolean
        return 0


    def set_save(self, boolean):
        """
        Check and set the save parameter
        """
        try:
            boolean = int(boolean)
        except ValueError:
            print "It seems that display is not a boolean"
            self.save = False
        else:
            self.save = boolean
        return 0


    def set_create_out_dir(self, boolean):
        """
        Check and set the save parameter
        """
        try:
            boolean = int(boolean)
        except ValueError:
            print "It seems that it is not a boolean"
            self.create_out_dir = True
        else:
            self.create_out_dir = boolean
        return 0

    def set_gop(self, value):
        """
        Check and set the save parameter
        """
        try:
            value = int(value)
        except ValueError:
            print "It seems that the gop size is not an int"
            self.gop_size = 0
            return -1
        if not 1 < value < 99999:
            print "gop size provided is not realistic"
            self.gop_size = 0
            return -1
        self.gop_size = value
        return 0

    def set_bitrate_target(self, value):
        """
        Check and set the save parameter
        """
        try:
            value = int(value)
        except ValueError:
            print "It seems that the bitrate target is not an int"
            self.bitrate_target = 50000
            return -1
        if not 1 < value < 9999999:
            print "Bitrate target provided is not realistic"
            self.bitrate_target = 50000
            return -1
        self.bitrate_target = value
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
        self.in_path = None     #Video file to play
        self.out_path = None    #Output files path & name related to video
        self.extensions = None
        self.in_file = None     #Video file to play
        self.out_file = None    #Output files path & name related to video
        self.stat_file = None   #Video stat file
        self.software = None    #Software/path to call
        self.framerate = None
        self.display = False
        self.save = False
        self.create_out_dir = True
        self.good_to_get = False
        self.good_to_plot = False
        self.bitrate_target = 50000
        self.gop_size = 30

        self.map = {
            'in_path': self.set_in_path,
            'out_path' : self.set_out_path,
            'extensions' : self.set_extensions,
            'in_file': self.set_in_file,
            'out_file' : self.set_out_file,
            'stat_file' : self.set_stat_file,
            'software' : self.set_software,
            'framerate' : self.set_framerate,
            'display' : self.set_display,
            'save' : self.set_save,
            'gop_size' : self.set_gop,
            'bitrate_target' : self.set_bitrate_target
            }

        for key, value in sorted(args[0].iteritems()):
            try:
                self.map[key](value)
            except KeyError:
                pass


    def set_in_path(self, string):
        """
        Check and set the file path parameter
        """
        try:
            string = str(string)
        except ValueError:
            print "the path provided is not a string"
            self.in_path = None
            return -1

        if not path.isdir(path.abspath(string)):
            print "Error: input path doesn't exist !"
        else:
            self.in_path = path.abspath(string)
        return 0


    def set_out_path(self, string):
        """
        Check and set the output file path
        """
        try:
            string = str(string)
        except ValueError:
            print "the path provided is not a string"
            self.out_path = None
            return -1

        if path.isdir(path.abspath(string)):
            self.out_path = path.abspath(string)
        elif not path.exists(string):
            if self.create_out_dir:
                try:
                    mkdir(string)
                except OSError:
                    print "Error while creating the output folder"
                    self.out_path = None
                    return -1
            else:
                print "Folder doesn't exist and can't be created"
                self.out_file = None
                return -1
            self.out_path = path.abspath(string)
        else:
            print "The output path provided is not a folder"
            self.out_file = None
            return -1
        return 0

    def set_extensions (self, ext_list):
        if isinstance(ext_list, (list, tuple)):
            self.extensions = ext_list
        return 0

if __name__ == "__main__":
    print "This part is not meant to be called directly"
