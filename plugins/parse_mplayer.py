#!/usr/bin/env python
# coding: utf-8
"""
Python plugin that parses a mplayer vstat file
"""
from os import path
from numpy import average, count_nonzero, nan
from matplotlib import mlab
import unittest

class PerFrameTypeData(object):
    """
    Contains frame type arrays
    """
    def __init__(self):
        self.uframe = [] #Data for all frame types (unspecified)
        self.iframe = [] #Data for I-frames only (contains nan if not I-frame)
        self.pframe = [] #Data for P-frames only (contains nan if not P-frame)
        self.bframe = [] #Data for B-frames only (contains nan if not B-frame)

class PerFrameTypeStats(object):
    """
    Contains statistics per frame type
    """
    def __init__(self):
        self.uframe = 0 #Data for all frame types (unspecified)
        self.iframe = 0 #Data for I-frames only (contains nan if not I-frame)
        self.pframe = 0 #Data for P-frames only (contains nan if not P-frame)
        self.bframe = 0 #Data for B-frames only (contains nan if not B-frame)

class PerFrameData(object):
    """
    Contains the statistics per frame type
    """
    def __init__(self):
        self.frames = PerFrameTypeData() #Data for all frame types
        self.mini = PerFrameTypeStats()
        self.ave = PerFrameTypeStats()
        self.maxi = PerFrameTypeStats()

    def find_margins(self):
        """
        Finds min, max and average of available data
        """
        #All frames
        self.mini.uframe = min(self.frames.uframe)
        self.ave.uframe = average(self.frames.uframe)
        self.maxi.uframe = max(self.frames.uframe)
        #I-frames
        self.mini.iframe = min(self.frames.iframe)
        self.ave.iframe = average(self.frames.iframe)
        self.maxi.iframe = max(self.frames.iframe)
        #P-frames
        self.mini.pframe = min(self.frames.pframe)
        self.ave.pframe = average(self.frames.pframe)
        self.maxi.pframe = max(self.frames.pframe)
        #B-frames
        self.mini.bframe = min(self.frames.bframe)
        self.ave.bframe = average(self.frames.bframe)
        self.maxi.bframe = max(self.frames.bframe)

    def val_between_thr(self, low_thr, high_thr):
        """
        Returns the number of values which are between thresholds
        """
        return count_nonzero((low_thr < self.frames.uframe) &
                             (self.frames.uframe < high_thr))

class VideoData(object):
    """
    Contains data parsed from mplayer
    """
    def __init__(self):
        self.frames = 1
        self.qp = PerFrameData()
        self.size = PerFrameData()
        self.mplay_br = PerFrameData()
        self.ave_br = PerFrameData()

def save_by_type(data, typ, per_frame_data):
    """
    Saves data in the corresponding array depending on its frame type
    """
    default = nan
    value = int(data)
    if typ == 'I':
        per_frame_data.frames.uframe.append(value)
        per_frame_data.frames.iframe.append(value)
        per_frame_data.frames.pframe.append(default)
        per_frame_data.frames.bframe.append(default)
    elif typ == 'P':
        per_frame_data.frames.uframe.append(value)
        per_frame_data.frames.iframe.append(default)
        per_frame_data.frames.pframe.append(value)
        per_frame_data.frames.bframe.append(default)
    elif typ == 'B':
        per_frame_data.frames.uframe.append(value)
        per_frame_data.frames.iframe.append(default)
        per_frame_data.frames.pframe.append(default)
        per_frame_data.frames.bframe.append(value)
    else:
        print("Undefined frame type, not adding data :s")
        return -1
    return 0

def compute_average(out, x, y, framerate, seconds, mult, div):
    """
    Compute average on seconds from data in y, output to out the results
    mult and div are scaling parameters
    Average is done on framerate * seconds values
    """
    if not isinstance(out, PerFrameData):
        print("expected %s not %s" %("type PerFrameData", type(out)))
        return -1
    if not isinstance(x, list) or not isinstance(y, PerFrameData):
        print("expected %s not %s" %(list, type(x)))
        print("expected %s not %s" %("type VideoData", type(y)))
        return -1
    if (not isinstance(framerate, int) or framerate < 0 or
        not isinstance(seconds, int) or seconds < 0 or
        not isinstance(mult, int) or mult < 0 or
        not isinstance(div, int) or div < 0):
        print("framerate, seconds, mult, div should be a positive int")
        return -1

    goback = 0
    values = framerate * seconds
    if len(x) < 1 or values < 1:
        print("x values, framerate or seconds are non existant !")
        return -1
    for fr in x[:-1]:
        if fr < values:
            goback = fr
        elif fr == values:
            goback = values
        if goback <= 1:
            save_by_type(0, 'B', out) #Fill in missing data
            save_by_type(0, 'B', out) #Fill in missing data
            continue

        sec_ave = 0
        #Sum data
        for prev in range (0, goback):
            if y.frames.uframe[fr-prev] != 'nan':
                sec_ave += y.frames.uframe[fr-prev]
        #Scale if requested
        sec_ave = (sec_ave * mult) / div
        #Get the per second average (accurate only when full window)
        sec_ave /= seconds

        #Simulate frame type
        if y.frames.iframe[fr] is not nan:
            save_by_type(sec_ave, 'I', out)
        elif y.frames.pframe[fr] is not nan:
            save_by_type(sec_ave, 'P', out)
        elif y.frames.bframe[fr] is not nan:
            save_by_type(sec_ave, 'B', out)
        else:
            print("Do not know which frame type to append data to")
    return 0

def parse(stat_file):
    """
    Parse the vstat file and retrieve its data in data_out
    """
    data = VideoData()
    #Data positions in the vstat file
    #frame_number = 1 #Unused for now
    qp_value = 3
    frame_size = 5
    #sum_size = 7 #Unused for now
    #frame_time = 9 #Unused for now
    mplay_bitrate = 11
    ave_bitrate = 13
    frame_type = 15

    if not isinstance(stat_file, str):
        print("parse: stat_file is %s not %s" % (type(stat_file), str))
        return -1

    #Open file
    try:
        csv = mlab.csv2rec(stat_file, comments='*', delimiter=' ')
    except IndexError as err:
        print("File seems empty !")
        return -1
    except (OSError, IOError) as err:
        print("File doesn't exist !")
        return -1
    if csv is None:
        print("Error when opening file !")
        return -1

    data.frames = 1
    #Parse file
    for line in csv:
        try:
            #Frame type
            fr_type = line[frame_type]
            #QP
            current_qp = int(line[qp_value])
            if (current_qp >= 1 and current_qp <= 51):
                save_by_type(current_qp, fr_type, data.qp)
            else:
                print("QP isn't sane, skipping frame")
                if data.frames > 1:
                    continue
                else:
                    print("First frame not expected, assume not correct data !")
                    return -1
            #Frame size
            current_frame_size = int(line[frame_size])
            save_by_type(current_frame_size, fr_type, data.size)
            #Mplayer bitrate
            current_mplay_br = float(line[mplay_bitrate][:-7])
            save_by_type(current_mplay_br, fr_type, data.mplay_br)
            #Average bitrate
            current_ave_br = float(line[ave_bitrate][:-7])
            save_by_type(current_ave_br, fr_type, data.ave_br)
            data.frames += 1

        except AttributeError as err:
            print("%s: Unexpected data after frame %d" % (err, data.frames))
            break
        except IndexError as err:
            print("%s: Unexpected data after frame %d" % (err, data.frames))
            return -1

    #Get stats about retrieved data
    data.qp.find_margins()
    data.size.find_margins()
    data.mplay_br.find_margins()
    data.ave_br.find_margins()

    return data


class TestParseMplayerPlugin(unittest.TestCase):
    """
    Unittest
    """
    def test_parse(self):
        """
        unittest for parse
        """
        #Stupid parameters
        self.failUnless(parse(None) < 0)
        self.failUnless(parse(8) < 0)
        self.failUnless(parse("str") < 0)
        #Fails due to invalid stat file
        file_in = path.realpath(__file__)
        self.failUnless(parse("str") < 0)
        #Missing working unittest as we need a statfile

    def test_compute_average(self):
        """
        unittest for compute_average
        """
        #Stupid parameters
        self.failUnless(compute_average(None, None, None,
                                        None, None, None, None) < 0)
        self.failUnless(compute_average(dict, None, None,
                                        None, None, None, None) < 0)
        output = PerFrameData()
        self.failUnless(compute_average(output, -1, -1, -1, -1, -1, -1) < 0)
        xval = [1, 2, 3]
        yval = VideoData()
        save_by_type(1, 'I', yval.size)
        save_by_type(2, 'I', yval.size)
        save_by_type(3, 'I', yval.size)
        self.failUnless(compute_average(output, xval, yval, -1, -1, -1, -1) < 0)
        #Working parameters
        self.failIf(compute_average(output, xval, yval.size,
                    len(xval), 1, 1, 1) < 0)

if __name__ == "__main__":
    unittest.main()
