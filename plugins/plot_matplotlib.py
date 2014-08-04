#!/usr/bin/env python
# coding: utf-8
"""
Python plugin that plots using matplotlib
"""
from matplotlib import pyplot as plt
from os import environ
import unittest

def create(options=None):
    """
    Create a figure handler with parameters and returns it
    """
    if options is not None and not isinstance(options, dict):
        print("createc: options is %s, expected %s" % (type(options), dict))
        return -1
    #Create figure
    if 'size' in options and isinstance(options['size'], tuple):
        figure = plt.figure(figsize=options['size'])
    else:
        figure = plt.figure()
    #Add other parameters if needed
    if 'title' in options:
        figure.suptitle(options['title'])
    return figure

def save(options):
    """
    Create a figure handler with parameters and returns it
    """
    if options is not None and not isinstance(options, dict):
        print("save: options is %s, expected %s" % (type(options), dict))
        return -1
    if not options['filename'] or not isinstance(options['filename'], str):
        print("save: filename is %s, expected %s" % (type(filename), str))
        return -1
    filename = options['filename']
    del options['filename']
    plt.savefig(filename, **options)
    return 0

def show(options=None):
    """
    Create a figure handler with parameters and returns it
    """
    plt.show()
    return 0

def plot(params, x_val, y_vals, texts=None):
    """
    Plot graph with data, returns the pointer to the plot
    Input:
        params: plot parameters (dict)
        labels: labels for the plot (list)
                format: (title, x_label, Y_label)
        x_val: x axis data (array)
                format: 1D array
        y_vals: y axis data (list of arrays and attached parameters)
                format: list of 1D array(s) (same length as x_val)
                        attached dictionnary with parameters
        texts: texts data (list of arrays and attached parameters)
                format: list of texts
                        attached dictionnary with parameters
        Note: The last graph in the list will be drawn last so on top
    Output:
        pointer to the subplot
    """
    #Check that we have a dictionnary
    if not isinstance(params, dict):
        print("Expected params as a dictionary ! not a %s" % type(params))
        return -1

    #Create plot
    if not params.get('x_pos') or not params.get('y_pos'):
        print("Please provide coordinates")
        return -1
    if (not isinstance(params.get('x_pos'), tuple) or
        not isinstance(params.get('y_pos'), tuple)):
        print("Please provide correct coordinates")
        return -1

    try:
        if params.get('rowspan') and params.get('colspan'):
            graph = plt.subplot2grid(params.get('x_pos'), params.get('y_pos'),
                                        colspan=params.get('colspan'),
                                        rowspan=params.get('rowspan'))
        else:
            graph = plt.subplot2grid(params.get('x_pos'), params.get('y_pos'))
    except ZeroDivisionError:
        print ("Coordinates x:%s y:%s not valid" % (params.get('x_pos'),
                                                    params.get('y_pos')))
        return -1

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

    #Check that we have a list of dictionnaries
    if y_vals is None or not isinstance(y_vals, list):
        print("Expected a list ! not a %s" % type(y_vals))
        return -1
    #Plot everything available data for this graph
    for val in y_vals:
        if not isinstance(val, dict):
            print("Expected a dictionary ! not a %s" % type(val))
            return -1
        if len(val.get('data', 0)) != len(x_val):
            print("Invalid val size (x:%d, y:%d)" % (len(x_val),
                                                     len(val.get('data', 0))))
            return -1

        #Create plot
        graph.plot(x_val, val.get('data'),
                    val.get('color', 'k'),
                    alpha=val.get('alpha', 1.0))
        #Add filling ?
        if (val.get('fill_color') or val.get('fill_alpha')):
            graph.fill_between(x_val, val.get('data'),
                                facecolor=val.get('fill_color', 'k'),
                                alpha=val.get('fill_alpha', 1.0))
    #Add texts
    if texts is not None and isinstance(texts, list):
        for txt in texts:
            if not isinstance(txt, dict):
                print("Expected a dictionary ! not a %s" % type(texts))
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
                print("this string doesn't contain any text ?!")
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
