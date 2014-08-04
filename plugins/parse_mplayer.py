#!/usr/bin/env python
# coding: utf-8
"""
Python plugin that parses a mplayer vstat file
"""
import unittest

def parse(stat_file, data_dict):
    """
    Parse the vstat file and retrieve its output in data_dict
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

    if not isinstance(stat_file, str):
        print("parse: stat_file is %s not %s" % (type(stat_file), str))
        return -1
    if not isinstance(data_dict, dict):
        print("parse: data_dict is %s not %s" % (type(stat_file), str))
        return -1

    #Create lists in dictionnary:
    data_dict['type'] = []
    data_dict['qp'] = []
    data_dict['size'] = []
    data_dict['bitrate_mplayer'] = []
    data_dict['bitrate_average'] = []
    data_dict['frame_timestamp'] = []
    data_dict['frame_size_sum'] = []
    #Parse file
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
                if (current_qp >= 1 and current_qp <= 51):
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
        print("%s: Unexpected data after frame %d" % (err, frames))
        return -1
    except IndexError as err:
        print("%s: Unexpected data after frame %d" % (err, frames))
        return -1
    except IndexError as err:
        print("File seems empty !")
        return -1
    except (OSError, IOError) as err:
        print("File doesn't exist !")
        return -1
    return data_dict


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
