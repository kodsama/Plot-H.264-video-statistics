#!/usr/bin/env python
# coding: utf-8
# Copyright (C) 2014 Alexandre Martins (a.k.a Maral Afris)
#
# This program is subject to the terms and conditions of the GPLv3 license
# Please refer to file 'LICENSE' of the code package.
"""
Gets data from a video (most likely H.264 stream) using mplayer and plots it
"""
from os import path
from params import VideoParameters, FolderOfVideos
import unittest
import inject

def parse_stats(par):
    """
    Detects if it is a folder or file and get stats
    Arguments:
        par: FolderOfVideos or VideoParaneters object
    Returns:
        int of the number of errors
    """
    ret = -1
    if isinstance(par, FolderOfVideos):
        ret = parse_multiple_stats(par)
    elif isinstance(par, VideoParameters):
        ret = parse_single_stats(par)
    else:
        print("Object type not handled")
        return -1
    return ret

def parse_multiple_stats(par):
    """
    Plays the videos pointed to in par, plays it an returns path to stat files
    Arguments:
        par: FolderOfVideos object
    Returns:
        int of the number of errors
    """
    if not isinstance(par, FolderOfVideos):
        print("parse_multiple_stats:%s is not %s" % (type(par), FolderOfVideos))
        return -1
    if len(par.videos) < 1:
        print("parse_multiple_stats:len(par.videos)=%d" % len(par.videos))
        return -1

    errors = 0
    try:
        for files in par.videos:
            filename = path.split(files.in_file)[1]
            print("Processing %s" % filename)
            if parse_single_stats(par=files) < 0:
                errors += 1
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("search_plugin", err))
        return -1
    return errors

def parse_single_stats(par):
    """
    Plays the video pointed to in par, plays it an returns path to stat file
    Arguments:
        par: VideoParameters object
    Returns:
        int of the number of errors
    """
    try:
        #Check that we are good to go
        par.check_if_good_to_parse()
        if not par.good_to_parse:
            print("Missing parameters to parse video")
            return -1
        #Inject plugin
        parse_plugin = inject.instance('parse')

        #Parse vstat file
        ret = parse_plugin.parse(par.stat_file, par.vid_data)
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("parse_single_stats", err))
        return -1
    return ret


class TestParse(unittest.TestCase):
    """
    Unittest
    """
    def test_parse_stats(self):
        """
        unittest for parse_stats
        """
        self.failIf(parse_stats(8) > 0)
        self.failIf(parse_stats("Duh") > 0)

    def test_parse_multiple_stats(self):
        """
        unittest for get_multiple_vid
        """
        self.failIf(parse_multiple_stats(8) > 0)
        self.failIf(parse_multiple_stats("Duh") > 0)

    def test_parse_single_stats(self):
        """
        unittest for get_single_vid
        """
        self.failIf(parse_single_stats(8) > 0)
        self.failIf(parse_single_stats("Duh") > 0)

if __name__ == "__main__":
    unittest.main()
