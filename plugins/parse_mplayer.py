#!/usr/bin/env python
# coding: utf-8
# Copyright (C) 2014 Alexandre Martins (a.k.a Maral Afris)
#
# This program is subject to the terms and conditions of the GPLv3 license
# Please refer to file 'LICENSE' of the code package.
"""
Python plugin that parses a mplayer vstat file
"""
import unittest

def parse(stat_file, data_dict):
    """
    Parse the vstat file and retrieve its output in data_dict
    Arguments:
        stat_file: str of the path to the file with the statistics
        data_dict: dict which will contain the output data
    Returns:
        dict which contains the output data
    """
    #Data positions in the vstat file
    #frame_number = 1 #Counted manually
    qp_value = 3
    frame_size = 5
    sum_size = 7
    frame_time = 9
    mplay_br = 11
    ave_br = 13
    frame_type = 15

    try:
        #Create lists in dictionnary:
        data_dict['type'] = []
        data_dict['qp'] = []
        data_dict['size'] = []
        data_dict['bitrate_mplayer'] = []
        data_dict['bitrate_average'] = []
        data_dict['frame_timestamp'] = []
        data_dict['frame_size_sum'] = []
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("parse", err))
        return -1

    frames = 1
    #Open file
    try:
        with open(stat_file) as stats:
            for lines in stats:
                line = lines.split()
                #Frame type
                data_dict['type'].append(line[frame_type])
                #QP
                current_qp = int(float(line[qp_value]))
                if current_qp >= 1 and current_qp <= 51:
                    data_dict['qp'].append(current_qp)
                else:
                    print("QP isn't sane, skipping frame")
                    if frames > 1:
                        continue
                    else:
                        print("First frame not expected, incorrect data !")
                        return -1
                #Frame size
                data_dict['size'].append(int(float(line[frame_size])))
                #Mplayer bitrate
                data_dict['bitrate_mplayer'].append(float(line[mplay_br][:-7]))
                #Average bitrate
                data_dict['bitrate_average'].append(float(line[ave_br][:-7]))
                #Frame time
                data_dict['frame_timestamp'].append(float(line[frame_time]))
                #Frame size sum
                data_dict['frame_size_sum'].append(float(line[sum_size][:-2]))
                frames += 1
    except AttributeError as err:
        print("%s:%s frame:%d" % ("parse", err, frames))
        return -1
    except IndexError as err:
        print("%s:%s frame:%d" % ("parse", err, frames))
        return -1
    except (OSError, IOError) as err:
        print("%s:%s" % ("parse", err))
        return -1
    return 0


class TestParseMplayerPlugin(unittest.TestCase):
    """
    Unittest
    """
    def test_parse(self):
        """
        unittest for parse
        """
        #Stupid parameters
        self.failUnless(parse(None, None) < 0)
        self.failUnless(parse(8, 8) < 0)
        self.failUnless(parse("str", "str") < 0)
        #Fails due to invalid stat file
        self.failUnless(parse("str", dict) < 0)
        #Missing working unittest as we need a statfile

if __name__ == "__main__":
    unittest.main()
