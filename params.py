#!/usr/bin/env python
# coding: utf-8
"""
Functions parameter object
"""
from os import path, mkdir
from common import list_files_in_dir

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
        self.software = None    #Software/path to call
        self.framerate = None
        self.display = False
        self.save = False
        self.frametype_markers = 0 #Markers to activate mask (uses IPB mask)
        self.window = 1         #Window in seconds to use for computations
        self.create_out_dir = True
        self.good_to_get = False
        self.good_to_plot = False
        self.bitrate_target = 50000
        self.gop_size = 30
        self.scale_y = 'linear'

        self.map = {
            'out_path' : self.set_out_path,
            'in_file': self.set_in_file,
            'out_file' : self.set_out_file,
            'stat_file' : self.set_stat_file,
            'software' : self.set_software,
            'framerate' : self.set_framerate,
            'display' : self.set_display,
            'save' : self.set_save,
            'frametype_markers' : self.set_frametype_markers,
            'window' : self.set_window,
            'gop_size' : self.set_gop,
            'scale_y' : self.set_scale_y,
            'bitrate_target' : self.set_bitrate_target
            }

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
        if (self.in_file is None or
            (self.out_file is None and self.save == True) or
            self.software is None or
            self.framerate is None):
            self.good_to_get = False
        elif self.display == False and self.save == False:
            self.good_to_get = False
        else:
            self.good_to_get = True
        if self.frametype_markers is None:
            self.good_to_get = False
        return self.good_to_get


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
        if self.frametype_markers is None:
            self.good_to_plot = False
        return self.good_to_plot


    def set_in_file(self, string):
        """
        Check and set the file path parameter
        """
        #Reset variable as we changed the input file
        self.good_to_get = False

        string = path.abspath(string)

        if not path.isfile(string):
            print("Error: input file doesn't exist !")
        else:
            self.in_file = string
            #Changed the input file, may have to re-compute output file
            if self.out_path is not None:
                self.set_out_file()
        return 0


    def set_out_file(self):
        """
        Check and set the output file path
        """
        #Reset variable as we changed the input file
        self.good_to_get = False

        if self.out_path is not None:
            if self.in_file is not None:
                no_ext_file = path.splitext(self.in_file)[0]
                self.out_file = path.join(self.out_path,
                                             path.split(no_ext_file)[1])
            else :
                print("Can't set out_file, need in_file")
                self.out_file = None
        else:
            print("No out_path provided. What can we do ?")
            self.out_file = None
        return 0

    def set_out_path(self, string):
        """
        Check and set the output file path
        """
        if string is not None:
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
                    print("Error while creating the output folder")
                    self.out_path = None
                    return -1
            else:
                print("Folder doesn't exist and can't be created")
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
        try:
            string = str(string)
        except ValueError:
            print("the path provided is not a string")
            self.stat_file = None
            return -1

        self.stat_file = path.abspath(string)
        return 0


    def set_software(self, string):
        """
        Check and set the software command or path
        """
        try:
            string = str(string)
        except ValueError:
            print("the software command/path provided is not a string")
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
            print("It seems that the framerate is not an int")
            self.framerate = None
            return -1
        if not 1 < value < 240:
            print("Framerate provided is not realistic")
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
            print("It seems that display is not a boolean")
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
            print("It seems that display is not a boolean")
            self.save = False
        else:
            self.save = boolean
        return 0

    def set_frametype_markers (self, value):
        """
        Check and set the frametype_markers parameter
        """
        try:
            value = int(value)
        except ValueError:
            print("It seems that the frametype_markers is not an int")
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
        self.frametype_markers = value
        return 0

    def set_window (self, value):
        """
        Check and set the window parameter
        """
        try:
            value = int(value)
        except ValueError:
            print("It seems that the window parameter is not an int")
            self.window = None
            return -1
        if not 0 < value < 100000:
            print("window provided is not realistic")
            self.window = None
            return -1
        self.window = value
        return 0

    def set_create_out_dir(self, boolean):
        """
        Check and set the save parameter
        """
        try:
            boolean = int(boolean)
        except ValueError:
            print("It seems that it is not a boolean")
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
            print("It seems that the gop size is not an int")
            self.gop_size = 0
            return -1
        if not 1 < value < 99999:
            print("gop size provided is not realistic")
            self.gop_size = 0
            return -1
        self.gop_size = value
        return 0

    def set_scale_y(self, string):
        """
        Check and set the save parameter
        """
        try:
            string = str(string)
        except ValueError:
            print("the axis param is not a string")
            print("Please provide linear, log or symlog")
            self.scale_y = 'linear'
            return -1
        self.scale_y = string
        return 0


    def set_bitrate_target(self, value):
        """
        Check and set the save parameter
        """
        try:
            value = int(value)
        except ValueError:
            print("It seems that the bitrate target is not an int")
            self.bitrate_target = 50000
            return -1
        if not 1 < value < 9999999:
            print("Bitrate target provided is not realistic")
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
        self.in_path = None     #Video folder with file(s) to play
        self.out_path = None    #Output files path & name related to video
        self.extensions = None
        self.in_file = None     #Video file to play
        self.out_file = None    #Output files path & name related to video
        self.stat_file = None   #Video stat file
        self.software = None    #Software/path to call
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
            'software' : self.set_software,
            'framerate' : self.set_framerate,
            'display' : self.set_display,
            'save' : self.set_save,
            'frametype_markers' : self.set_frametype_markers,
            'window' : self.set_window,
            'gop_size' : self.set_gop,
            'scale_y' : self.set_scale_y,
            'bitrate_target' : self.set_bitrate_target
            }

        for key, value in sorted(args[0].items()):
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
            print("the path provided is not a string")
            self.in_path = None
            return -1

        if not path.isdir(path.abspath(string)):
            print("Error: input path doesn't exist !")
        else:
            self.in_path = path.abspath(string)
        return 0

    def set_extensions (self, ext_list):
        if isinstance(ext_list, (list, tuple)):
            self.extensions = ext_list
        return 0

    def create_video_tree(self):
        in_path_list = list_files_in_dir(self.in_path, self.extensions)
        print("Found %d file(s)." % len(in_path_list))
        #Create dictionnary with options from daddy class
        arg = {}
        arg['out_path'] = self.out_path
        arg['software'] = self.software
        arg['framerate'] = self.framerate
        arg['display'] = self.display
        arg['save'] = self.save
        arg['frametype_markers'] = self.frametype_markers
        arg['window'] = self.window
        arg['gop_size'] = self.gop_size
        arg['bitrate_target'] = self.bitrate_target
        #Create child class per video and add them to daddy
        for files in in_path_list:
            #Create child and feed him
            arg['in_file'] = files
            video = VideoParameters(arg)
            #Check if the child is mature
            chk = video.check_if_good_to_get()
            if chk != True:
                print("Child class not ready, please check parameters")
                return -1
            #If mature, append to daddy
            self.videos.append(video)
        return 0

if __name__ == "__main__":
    print("This part is not meant to be called directly")
