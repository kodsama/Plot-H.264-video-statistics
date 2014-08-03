#!/usr/bin/env python
# coding: utf-8
"""
Python plugin that adds basic data creation from data parsed
"""
from os import path
from numpy import mean, nan
import unittest

def create_per_fr_type_data(fr_data, fr_type, type_to_use):
    """
    Create data from specified type type_to_use, otherwise fills with nan
    """
    if not isinstance(type_to_use, str):
        print("expected %s or None, not %s" % (str, type(type_to_use)))
        return -1
    if not isinstance(fr_data, list):
        print("expected %s not %s" % (list, type(fr_data)))
        return -1
    if not isinstance(fr_type, list):
        print("expected %s or None, not %s" % (list, type(fr_type)))
        return -1
    if len(fr_data) != len(fr_type):
        print("fr_data:%d != fr_type:%d" % (len(fr_data), len(fr_type)))
        return -1

    #Create custom data containing only asked data
    out = []
    for num, data in enumerate(fr_data):
        if fr_type[num] == type_to_use:
            out.append(data)
        else:
            out.append(nan)
    return out

def margins(fr_data, fr_type=None, type_to_use=None):
    """
    Finds min, max and average of fr_data
    """
    if type_to_use is not None and not isinstance(type_to_use, str):
        print("expected %s or None, not %s" % (str, type(type_to_use)))
        return -1
    if not isinstance(fr_data, list):
        print("expected %s not %s" % (list, type(fr_data)))
        return -1
    if type_to_use is not None and not isinstance(fr_type, list):
        print("expected %s or None, not %s" % (list, type(fr_type)))
        return -1

    if type_to_use is not None:
        #Check that we have all the needed information
        if len(fr_data) != len(fr_type):
            print("fr_data and fr_type should have same size but don't...")
            return -1
        #Create custom list containing needed data
        data_to_use = []
        for num, data in enumerate(fr_data):
            if fr_type[num] == type_to_use:
                data_to_use.append(data)
    else:
        #Use provided list directly as soon as we use all data
        data_to_use = list(fr_data)
    mini = min(data_to_use)
    ave = mean(data_to_use)
    maxi = max(data_to_use)
    return (mini, ave, maxi)

def cnt_out_nb(fr_data, low_thr, high_thr, fr_type=None, type_to_use=None):
    """
    Returns the number of values which are between thresholds
    """
    if type_to_use is not None and not isinstance(type_to_use, str):
        print("expected %s or None, not %s" % (str, type(type_to_use)))
        return -1
    if not isinstance(fr_data, list):
        print("expected %s not %s" % (list, type(fr_data)))
        return -1
    if type_to_use is not None and not isinstance(fr_type, list):
        print("expected %s or None, not %s" % (list, type(fr_type)))
        return -1
    if not isinstance(low_thr, int) or not isinstance(high_thr, int):
        print("expected %s not %s" % (int, type(low_thr)))
        print("expected %s not %s" % (int, type(high_thr)))
        return -1
    if type_to_use is not None:
        #Check that we have all the needed information
        if len(fr_data) != len(fr_type):
            print("fr_data and fr_type should have same size but don't...")
            return -1
        #Create custom list containing needed data
        data_to_use = []
        for num, data in enumerate(fr_data):
            if fr_type[num] == type_to_use:
                data_to_use.append(data)
    else:
        #Use provided list directly as soon as we use all data
        data_to_use = list(fr_data)
    counted = sum(val > high_thr for val in data_to_use)
    counted += sum(val < low_thr for val in data_to_use)
    return counted

def compute_average(fr_data, framerate, seconds, mult, div):
    """
    Compute average on seconds from data in fr_data, output to out the results
    mult and div are scaling parameters
    Average is done on framerate * seconds values
    """
    #TODO: Re-write algorithm as it fails
    if not isinstance(fr_data, list):
        print("expected %s not %s" % (list, type(fr_data)))
        return -1
    if (not isinstance(framerate, int) or framerate < 0 or
        not isinstance(seconds, int) or seconds < 0 or
        not isinstance(mult, int) or mult < 0 or
        not isinstance(div, int) or div < 0):
        print("framerate, seconds, mult, div should be a positive int")
        return -1

    out = []
    goback = 0
    values = framerate * seconds
    if len(fr_data) < 1 or values < 1:
        print("fr_data, framerate or seconds are non existant !")
        return -1
    for fr, val in enumerate(fr_data):
        if fr < values:
            goback = fr
        elif fr == values:
            goback = values
        if goback <= 1:
            continue

        sec_ave = 0
        #Sum data
        for prev in range(0, goback):
            if fr_data[fr-prev] != 'nan':
                sec_ave += fr_data[fr-prev]
        #Scale if requested
        sec_ave = (sec_ave * mult) / div
        #Get the per second average (accurate only when full window)
        sec_ave /= seconds
        #Add to data out
        out.append(sec_ave)

    diff = len(fr_data) - len(out)
    if diff > 0:
        print("ERROR: diff:%d Add fake data to compensate" % diff)
        for prev in range(0, diff):
            out.append(0) #Fill in missing data
    elif diff < 0:
        print("ERROR: diff:%d Remove data to compensate" % diff)
        out = out[:diff]
    return out

def percentage(part, total):
    """
    Returns the percentage number of part compared to total
    """
    if (not isinstance(part, (int, float)) or
        not isinstance(total, (int, float))):
        print("percentage: expected %s not %s" % (int, type(part)))
        print("percentage: expected %s not %s" % (int, type(total)))
        return -1
    return 100 * (float(part) / float(total))

class TestAlgoCreateGraph(unittest.TestCase):
    """
    Unittest
    """
    def test_create_per_fr_type_data(self):
        #Stupid parameters
        self.failUnless(create_per_fr_type_data(None, None, None) < 0)
        self.failUnless(create_per_fr_type_data(8, 8, 8) < 0)
        self.failUnless(create_per_fr_type_data(list, 8, 8) < 0)
        self.failUnless(create_per_fr_type_data(list, list, 8) < 0)
        #Working parameters
        data = list(range(0,6))
        fr_type = ['I', 'P', 'B', 'I', 'P', 'B']
        typ = 'I'
        ret = create_per_fr_type_data(data, fr_type, typ)
        self.failUnless(isinstance(ret, list))
        self.failUnless(len(ret) == len (data))

    def test_margins(self):
        #Stupid parameters
        self.failUnless(margins(None) < 0)
        self.failUnless(margins(None, fr_type=None) < 0)
        self.failUnless(margins(None, fr_type=None, type_to_use=None) < 0)
        #Working parameters
        data = list(range(0,6))
        fr_type = ['I', 'P', 'B', 'I', 'P', 'B']
        typ = 'I'
        ret = margins(data)
        self.failUnless(isinstance(ret, tuple))
        self.failUnless(ret[0] == 0 and ret[1] == 2.5 and ret[2] == 5)
        ret = margins(data, fr_type, typ)
        self.failUnless(isinstance(ret, tuple))
        self.failUnless(ret[0] == 0 and ret[1] == 1.5 and ret[2] == 3)


    def test_cnt_out_nb(self):
        #Stupid parameters
        self.failUnless(cnt_out_nb(None, None, None) < 0)
        self.failUnless(cnt_out_nb(None, None, None, fr_type=None) < 0)
        self.failUnless(cnt_out_nb(None, None, None, fr_type=None, 
                                   type_to_use=None) < 0)
        #Working parameters
        data = list(range(0,6))
        fr_type = ['I', 'P', 'B', 'I', 'P', 'B']
        typ = 'I'
        ret = cnt_out_nb(data, 1, 4)
        self.failUnless(isinstance(ret, int) and ret == 2)
        ret = cnt_out_nb(data, 1, 4, fr_type, typ)
        self.failUnless(isinstance(ret, int) and ret == 1)

    def test_compute_average(self):
        """
        unittest for compute_average
        """
        #Stupid parameters
        self.failUnless(compute_average(None, None, None, None, None) < 0)
        self.failUnless(compute_average(list, None, None, None, None) < 0)
        self.failUnless(compute_average(list, -1, -1, -1, -1) < 0)
        data = list(range(0,6))
        self.failUnless(compute_average(data, -1, -1, -1, -1) < 0)
        #Working parameters
        self.failUnless(isinstance(compute_average(data, 2, 1, 1, 1), list))

    def test_percentage(self):
        #Stupid parameters
        self.failUnless(percentage(None, None) < 0)
        self.failUnless(percentage(str, str) < 0)
        #Working parameters
        ret = percentage(10, 100)
        self.failUnless(isinstance(ret, float) and ret == 10.0)
        ret = percentage(120, 100)
        self.failUnless(isinstance(ret, float) and ret == 120.0)
        ret = percentage(-50, 100)
        self.failUnless(isinstance(ret, float) and ret == -50.0)
        ret = percentage(50, -100)
        self.failUnless(isinstance(ret, float) and ret == -50.0)

if __name__ == "__main__":
    unittest.main()
