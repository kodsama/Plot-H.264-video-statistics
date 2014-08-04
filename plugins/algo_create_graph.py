#!/usr/bin/env python
# coding: utf-8
# Copyright (C) 2014 Alexandre Martins (a.k.a Maral Afris)
#
# This program is subject to the terms and conditions of the GPLv3 license
# Please refer to file 'LICENSE' of the code package.
"""
Python plugin that adds basic data creation from data parsed
"""
from os import path
from numpy import mean, nan
import unittest

def create_per_fr_type_data(fr_data, fr_type, type_to_use):
    """
    Create data from specified type type_to_use, otherwise fills with nan
    Arguments:
        fr_data: list of int/float data from frames (size, qp...)
        fr_type: list of str frame types ('I', 'B' or 'P')
        type_to_use: str of the frame type to use ('I', 'B' or 'P')
    Returns:
        list of frame data of type_to_use type, 'nan' if not of type_to_use
    """
    #Create custom data containing only asked data
    out = []
    try:
        for num, data in enumerate(fr_data):
            if fr_type[num] == type_to_use:
                out.append(data)
            else:
                out.append(nan)
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("create_per_fr_type_data", err))
        return -1
    return out

def margins(fr_data, fr_type=None, type_to_use=None):
    """
    Finds min, max and average of fr_data
    Arguments:
        fr_data: list of int/float data from frames (size, qp...)
        fr_type: list of str frame types ('I', 'B' or 'P')
        type_to_use: str of the frame type to use ('I', 'B' or 'P')
    Returns:
        tuple of the minimum, average and maximum data from fr_data
    """
    try:
        if type_to_use is not None:
            #Check that we have all the needed information
            if len(fr_data) != len(fr_type):
                print("margins: fr_data and fr_type should have same size")
                return -1
            #Create custom list containing needed data
            data_to_use = []
            for num, data in enumerate(fr_data):
                if fr_type[num] == type_to_use:
                    data_to_use.append(data)
        else:
            #Use provided list directly as soon as we use all data
            data_to_use = list(fr_data)
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("margins", err))
        return -1
    mini = min(data_to_use)
    ave = mean(data_to_use)
    maxi = max(data_to_use)
    return (mini, ave, maxi)

def cnt_out_nb(fr_data, low_thr, high_thr, fr_type=None, type_to_use=None):
    """
    Returns the number of values which are between thresholds
    Arguments:
        fr_data: list of int/float data from frames (size, qp...)
        low_thr: int of the low limit to check
        high_thr: int of the high limit to check
        fr_type: list of str frame types ('I', 'B' or 'P')
        type_to_use: str of the frame type to use ('I', 'B' or 'P')
    Returns:
        int value of the number of found values between low_thr and high_thr
    """
    try:
        if type_to_use is not None:
            #Check that we have all the needed information
            if len(fr_data) != len(fr_type):
                print("cnt_out_nb: fr_data and fr_type should have same size")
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
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("cnt_out_nb", err))
        return -1
    return counted

def compute_average(fr_data, framerate, seconds, mult, div):
    """
    Compute average on seconds from data in fr_data, output to out the results
    mult and div are scaling parameters
    Average is done on framerate * seconds values
    Arguments:
        fr_data: list of int/float data from frames (size, qp...)
        framerate: int of the video framerate
        seconds: int of the number of seconds to average over
        mult: int of the factor to multiply the value by
        div: int of the factor to divide the value by
    Returns:
        list of int values representing fr_data averaged
    """
    #TODO: Re-write algorithm as it fails
    out = []
    goback = 0
    try:
        values = framerate * seconds
        if len(fr_data) < 1 or values < 1:
            print("compute_average: fr_data, framerate, seconds not expected")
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
            print("compute_average: diff:%d Add fake data" % diff)
            for prev in range(0, diff):
                out.append(0) #Fill in missing data
        elif diff < 0:
            print("compute_average: diff:%d Remove data" % diff)
            out = out[:diff]
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("compute_average", err))
        return -1
    return out

def percentage(part, total):
    """
    Returns the percentage number of part compared to total
    Arguments:
        part: int representing the part of total
        total: int of the total representing 100%
    Returns:
        float of the percentage of part from total
    """
    try:
        result = 100 * (float(part) / float(total))
    except (AttributeError, TypeError) as err:
        print("%s:%s" % (percentage, err))
        return -1
    return result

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
        self.failUnless(compute_average(data, 1, -1, -1, -1) < 0)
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
