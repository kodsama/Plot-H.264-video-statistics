#!/usr/bin/env python
# coding: utf-8
"""
Functions parameter object
"""
import os

class VideoParameters:
    """
    Contains parameters for different functions
    Checks if they seem valid before changing them
    If an invalid value is provided, parameter is resetted to default
    """

    def __init__(self, **kwargs):
        """
        Initialize the parameters and fills it in
        """
        self.in_file = None
        self.out_file = None
        self.software = None
        self.framerate = None
        self.display = False
        self.save = False
        self.create_out_dir = True
        self.good_to_go = False

        self.map = {
            'in_file': self.set_in_file,
            'out_file' : self.set_out_file,
            'software' : self.set_software,
            'framerate' : self.set_framerate,
            'display' : self.set_display,
            'save' : self.set_save
            }

        for key, value in kwargs.iteritems():
            try:
                self.map[key](value)
            except KeyError:
                pass

#-------------------------------------------------------------------------------
# internal definitions
#-------------------------------------------------------------------------------
    def check_if_good_to_go(self):
        """
        Check that every needed parameter is set
        Parameters must be set through the class functions to ensure
        that they are the correct type
        """
        if (self.in_file is None or self.out_file is None or
            self.software is None or self.framerate is None):
            self.good_to_go = False
        elif self.display == False and self.save == False:
            self.good_to_go = False
        else:
            self.good_to_go = True
        return 0

#-------------------------------------------------------------------------------
# set definitions
#-------------------------------------------------------------------------------
    def set_in_file(self, string):
        """
        Check and set the file path parameter
        """
        try:
            string = str(string)
        except ValueError:
            print "the path provided is not a string"
            self.in_file = None
            return -1

        if not os.path.isfile(string):
            print "Error: input file doesn't exist !"
        else:
            self.in_file = os.path.abspath(string)
        return 0

    def set_out_file(self, string):
        """
        Check and set the output file path
        """
        try:
            string = str(string)
        except ValueError:
            print "the path provided is not a string"
            self.out_file = None
            return -1

        if os.path.isfile(string):
            self.out_file = os.path.abspath(string)
        elif os.path.splitext(string)[1] == "":
            if self.in_file is not None:
                if not os.path.isdir(string):
                    if self.create_out_dir:
                        try:
                            os.mkdir(string)
                        except OSError:
                            print "Error while creating the output folder"
                            self.out_file = None
                            return -1
                    else:
                        print "Folder doesn't exist and can't be created"
                        self.out_file = None
                        return -1
                self.out_file = os.path.join(string,
                                             os.path.split(self.in_file)[1])
            else :
                print "Can't set the output_path, need input file"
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
        if 1 < value < 240:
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
