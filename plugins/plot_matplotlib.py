#!/usr/bin/env python
# coding: utf-8
# Copyright (C) 2014 Alexandre Martins (a.k.a Maral Afris)
#
# This program is subject to the terms and conditions of the GPLv3 license
# Please refer to file 'LICENSE' of the code package.
"""
Python plugin that plots using matplotlib
"""
from matplotlib import pyplot as plt
from os import environ
import unittest

def create(options=None):
    """
    Create a figure handler with parameters and returns it
    Arguments:
        options: dict with options
    Returns:
        figure object
    """
    try:
        #Create figure
        if 'size' in options and isinstance(options['size'], tuple):
            figure = plt.figure(figsize=options['size'])
        else:
            figure = plt.figure()
        #Add other parameters if needed
        if 'title' in options:
            figure.suptitle(options['title'])
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("create", err))
        return -1
    return figure

def save(options):
    """
    Create a figure handler with parameters and returns it
    Arguments:
        options: dict with options
    Returns:
        zero and saved picture
    """
    try:
        filename = options['filename']
        del options['filename']
        plt.savefig(filename, **options)
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("save", err))
        return -1
    except (OSError, IOError) as err:
        print("%s:%s" % ("save", err))
        return -1
    return 0

def show():
    """
    Create a figure handler with parameters and returns it
    Arguments:
        None
    Returns:
        zero and show plot
    """
    plt.show()
    return 0

def plot(params, x_val, y_vals, texts=None):
    """
    Plot graph with data, returns the pointer to the plot
    Input:
        params: dict of plot parameters
        labels: list of labels for the plot
                format: (title, x_label, Y_label)
        x_val: list of x axis data
                format: 1D array
        y_vals: list of arrays of y axis data
                format: list of 1D array(s) (same length as x_val)
                        attached dictionnary with parameters
        texts: list of arrays of texts data
                format: list of texts
                        attached dictionnary with parameters
        Note: The last graph in the list will be drawn last so on top
    Output:
        subplot type
    """
    try:
        if params.get('rowspan') and params.get('colspan'):
            graph = plt.subplot2grid(params.get('x_pos'), params.get('y_pos'),
                                        colspan=params.get('colspan'),
                                        rowspan=params.get('rowspan'))
        else:
            graph = plt.subplot2grid(params.get('x_pos'), params.get('y_pos'))
    except (TypeError, AttributeError) as err:
        print("%s:%s" % ("plot", err))
        return -1
    except ZeroDivisionError:
        print ("%s: x:%s y:%s not valid" % ("plot",
                                            params.get('x_pos'),
                                            params.get('y_pos')))
        return -1

    try:
        #Add custom limits ?
        if params.get('lim_min') and params.get('lim_max'):
            graph.set_ylim(params.get('lim_min'), params.get('lim_max'))
        #Set title ?
        if params.get('title'):
            graph.set_title(params.get('title'))
        #Set labels ?
        if params.get('x_label'):
            graph.set_xlabel(params.get('x_label'))
        if params.get('y_label'):
            graph.set_xlabel(params.get('y_label'))
        #Add grid ?
        if params.get('grid'):
            graph.grid()
    except (TypeError, AttributeError) as err:
        print("%s:%s" % ("plot", err))
        return -1

    try:
        #Plot everything available data for this graph
        for val in y_vals:
            if len(val.get('data', 0)) != len(x_val):
                print("%s:Invalid val size" % "plot")
                return -1

            #Create plot
            graph.plot(x_val, val.get('data'),
                        val.get('color', 'k'),
                        alpha=val.get('alpha', 1.0))
            #Add filling ?
            if val.get('fill_color') or val.get('fill_alpha'):
                graph.fill_between(x_val, val.get('data'),
                                    facecolor=val.get('fill_color', 'k'),
                                    alpha=val.get('fill_alpha', 1.0))
    except (TypeError, AttributeError) as err:
        print("%s:%s" % ("plot", err))
        return -1
    try:
        #Add texts
        if texts is not None and isinstance(texts, list):
            for txt in texts:
                if not isinstance(txt, dict):
                    print("%s: %s is not %s" % ("plot", type(texts), dict))
                    continue
                if txt.get('text') and len(txt.get('text')) > 0:
                    graph.text(txt.get('x_pos', 1.0), txt.get('y_pos', 1.0),
                        txt.get('text'),
                        horizontalalignment=txt.get('align', 'right'),
                        color=txt.get('color', 'black'),
                        fontsize=txt.get('size', 10),
                        alpha=txt.get('alpha', 1.0),
                        transform=graph.transAxes)
                else:
                    print("plot:this string doesn't contain any text ?!")
    except (TypeError, AttributeError) as err:
        print("%s:%s" % ("plot", err))
        return -1
    return graph


class TestPlotMatplotlibPlugin(unittest.TestCase):
    """
    Unittest
    """
    def test_plot(self):
        """
        unittest for plot
        Only run if a display is available
        """
        try:
            if environ["DISPLAY"]:
                print("test_plot: Run unittest...")
        except KeyError:
            print("test_plot: No display, skipping unittest...")
            return 0

        #Stupid parameters
        self.failIf(plot(None, None, None) > 0)
        par = {'x_pos' : (1, 0), 'y_pos' : (0, 1)} #Wrong
        self.failIf(plot(par, None, None) > 0)
        par = {'x_pos' : (4, 2), 'y_pos' : (3, 1)} #Correct
        self.failIf(plot(par, None, None) > 0)
        xval = list(range(4))
        yval = list(range(4))
        self.failIf(plot(par, xval, yval) > 0)
        yval = [{'data' : list(range(3))}]
        self.failIf(plot(par, xval, yval) > 0)
        #Working parameters
        yval = [{'data' : list(range(len(xval)))}]
        self.failUnless(plot(par, xval, yval) > 0)

if __name__ == "__main__":
    unittest.main()
