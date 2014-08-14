#!/usr/bin/env python
# coding: utf-8
# Copyright (C) 2014 Alexandre Martins (a.k.a Maral Afris)
#
# This program is subject to the terms and conditions of the GPLv3 license
# Please refer to file 'LICENSE' of the code package.
"""
Gets data from a video (most likely H.264 stream) using mplayer and plots it
"""
from os import path, chdir, rename
from params import VideoParameters, FolderOfVideos
from glob import glob
from time import ctime
import unittest
import inject

def newest_file_in_path(root_path, file_reg):
    """
    Returns the path of the newest version of a file in root_path
    Arguments:
        root_path: str of the path to search in
        file_reg: str of the regex to search
    Returns:
        str path to found file
    """
    got_file = None
    try:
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
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("newest_file_in_path", err))
        return -1
    return got_file

def get_vid(par):
    """
    Detects if it is a folder or file and get stats
    Arguments:
        par: VideoParameters object
    Returns:
        int of the number of errors
    """
    ret = -1
    if isinstance(par, FolderOfVideos):
        ret = get_multiple_vid(par)
    elif isinstance(par, VideoParameters):
        ret = get_single_vid(par)
    else:
        print("Object type not handled")
        return -1
    return ret

def get_multiple_vid(par):
    """
    Plays the videos pointed to in par, plays it an returns path to stat files
    Arguments:
        par: FolderOfVideos object
    Returns:
        int of the number of errors
    """
    #Process files in folder
    try:
        errors = 0
        for files in par.videos:
            filename = path.split(files.in_file)[1]
            print("Processing %s" % filename)
            if get_single_vid(par=files) < 0:
                errors += 1
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("get_multiple_vid", err))
        return -1
    return errors

def get_single_vid(par):
    """
    Plays the video pointed to in par, plays it an returns path to stat file
    Arguments:
        par: VideoParameters object
    Returns:
        int of the number of errors
    """
    try:
        #Check that we are good to go
        par.check_if_good_to_get()
        if not par.good_to_get:
            print("Missing parameters to fetch video")
            return -1
        #Inject plugin
        get_plugin = inject.instance('get')
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("get_single_vid", err))
        return -1
    if par.stat_file is not None:
        print("get_single_vid: It seems that the stats are already here !")
        return 0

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

    if get_plugin.get(par.in_file, out_dir, par.framerate) < 0:
        #mplayer crashed
        print("Displayed data will be incomplete")
        result = 0 #0 means the video failed to get completely
    else:
        result = 1 #1 means the video stats are supposed complete

    #Search vstat file of the video
    vstat_file = newest_file_in_path(out_dir, 'vstats*')

    if vstat_file is None:
        print("ERROR: Can't find vstat file")
        return result
    if par.out_file is not None:
        name = par.out_file + ".stats"
        rename(vstat_file, name)
        par.set_stat_file(name)
    else:
        print("Please provide out_file !")
        return -1
    return result


class TestGet(unittest.TestCase):
    """
    Unittest
    """
    def test_newest_file_in_path(self):
        """
        unittest for list_files_in_dir
        """
        #Check success (parent should have python files)
        folder = path.dirname(path.realpath(__file__))
        res = newest_file_in_path(folder, '*')
        self.failUnless(isinstance(res, str))
        #Check stupid parameters
        res = newest_file_in_path(10, '*')
        self.failIf(isinstance(res, str) or res > 0)
        res = newest_file_in_path(folder, 10)

    def test_get_vid(self):
        """
        unittest for get_vid
        """
        self.failIf(get_vid(8) > 0)
        self.failIf(get_vid("Duh") > 0)

    def test_get_multiple_vid(self):
        """
        unittest for get_multiple_vid
        """
        self.failIf(get_multiple_vid(8) > 0)
        self.failIf(get_multiple_vid("Duh") > 0)

    def test_get_single_vid(self):
        """
        unittest for get_single_vid
        """
        self.failIf(get_single_vid(8) > 0)
        self.failIf(get_single_vid("Duh") > 0)

if __name__ == "__main__":
    unittest.main()
