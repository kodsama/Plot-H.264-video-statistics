#!/usr/bin/env python
# coding: utf-8
"""
Python plugin that plots using matplotlib
"""
from os import path
from numpy import average, amin, amax, count_nonzero, nan
from matplotlib import pyplot as plt
from matplotlib import mlab
import unittest

fig = None
plot_text = None
plots = []

def plot(params, x_val, y_val, texts):
    """
    Plot graph with data, returns the pointer to the plot
    Input:
        params: plot parameters (dict)
        labels: labels for the plot (list)
                format: (title, x_label, Y_label)
        x_val: x axis data (array)
                format: 1D array
        y_val: y axis data (list of arrays and attached parameters)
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
        print("Expected a dictionary ! not a %s" % type(txt))
        return -1

    #Create plot
    if not params.get('x_pos') or not params.get('y_pos'):
        print("Please provide coordinates")
        return -1
    if (not isinstance(params.get('x_pos'), tuple) or
        not isinstance(params.get('y_pos'), tuple)):
        print("Please provide correct coordinates")
        return -1

    if params.get('rowspan') and params.get('colspan'):
        graph = plt.subplot2grid(params.get('x_pos'), params.get('y_pos'),
                                    colspan=params.get('colspan'),
                                    rowspan=params.get('rowspan'))
    else:
        graph = plt.subplot2grid(params.get('x_pos'), params.get('y_pos'))

    #Add custom limits ?
    if (params.get('lim_min') and params.get('lim_max')):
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
    if y_val is None or not isinstance(y_val, list):
        print("Expected a list ! not a %s" % type(y_val))
        return -1
    #Plot everything available data for this graph
    for val in y_val:
        if not isinstance(val, dict):
            print("Expected a dictionary ! not a %s" % type(val))
            continue
        if len(val.get('data', 0)) != len(x_val):
            print("Invalid val size (x:%d, y:%d)" % (len(x_val), len(val)))
            continue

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
                print("Expected a dictionary ! not a %s" % type(txt))
                continue
            if txt.get('text') and len(txt.get('text')) > 0:
                graph.text(txt.get('x_pos', 1.0), txt.get('y_pos', 1.0),
                    txt.get('text'),
                    horizontalalignment=txt.get('align','right'),
                    color=txt.get('color','black'),
                    fontsize=txt.get('size',10),
                    alpha=txt.get('alpha', 1.0),
                    transform=graph.transAxes)
            else:
                print("this string doesn't contain any text ?!")
    return graph


class testPlotMatplotlibPlugin(unittest.TestCase):
    """
    Unittest
    """
    def test_plot(self):
        """
        unittest for plot
        """
        #TODO

if __name__ == "__main__":
    unittest.main()
