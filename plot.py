#!/usr/bin/env python
# coding: utf-8
# Copyright (C) 2014 Alexandre Martins (a.k.a Maral Afris)
#
# This program is subject to the terms and conditions of the GPLv3 license
# Please refer to file 'LICENSE' of the code package.
"""
Python script that plots video data from mplayer
"""
from os import path
from params import VideoParameters, FolderOfVideos
import unittest
import inject

def add_markers(par, curve):
    """
    Create markers if needed for the specified curve
    Arguments:
        par: VideoParameters or FolderOfVideos object
        curve: str of the curve data to retrieve from vid_data
    Returns:
        list of dict containing the parameters/data to plot
    """
    #Inject plugins
    try:
        algo_plugin = inject.instance('algo')
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("add_markers", err))
        return -1

    graphs = []
    if par.frametype_markers & 1: #B-frame markers
        to_plot = {
            'data' : algo_plugin.create_per_fr_type_data(par.vid_data[curve],
                                                         par.vid_data['type'],
                                                         'B'),
            'color' : 'co',
            'alpha' : 0.5
            }
        graphs.append(to_plot)
    if par.frametype_markers & 2: #P-frame markers
        to_plot = {
            'data' : algo_plugin.create_per_fr_type_data(par.vid_data[curve],
                                                         par.vid_data['type'],
                                                         'P'),
            'color' : 'go',
            'alpha' : 0.5}
        graphs.append(to_plot)
    if par.frametype_markers & 4: #I-frame markers
        to_plot = {
            'data' : algo_plugin.create_per_fr_type_data(par.vid_data[curve],
                                                         par.vid_data['type'],
                                                         'I'),
            'color' : 'mo',
            'alpha' : 0.5
            }
        graphs.append(to_plot)
    return graphs

def plot_single_stats(par):
    """
    Plot a single video stats data
    Arguments:
        par: VideoParameters or FolderOfVideos object
    Returns:
        zero and plot/save figure
    """
    #
    #Check that we are good to go
    #
    try:
        par.check_if_good_to_plot()
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("plot_single_stats", err))
        return -1
    if not par.good_to_plot:
        print("Missing parameters to plot video")
        return -1
    #Inject plugins
    try:
        plot_plugin = inject.instance('plot')
        algo_plugin = inject.instance('algo')
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("plot_single_stats", err))
        return -1

    #
    #Create picture title
    #
    try:
        filename = path.splitext(path.basename(par.out_file))[0]
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("plot_single_stats", err))
        return -1
    test_str = []
    test_str.append("Video: %s" % filename)
    test_str.append("              maximum bitrate:%s" % par.bitrate_target)
    test_str.append("              gop:%s" % par.gop_size)
    test_str.append("              framerate:%s" % par.framerate)
    test_str = ''.join(test_str)

    #
    #Create instant bitrate data
    #
    x_val = list(range(1, len(par.vid_data['size']) + 1))
    targ = par.bitrate_target*0.95
    maxrate = [par.bitrate_target for fr in x_val]
    targrate = [targ for fr in x_val]

    par.vid_data['bitrate_custom'] = algo_plugin.compute_average(
                                        par.vid_data['size'],
                                        par.framerate,
                                        par.window, 8, 1024)

    br_fr_above_maxi = algo_plugin.cnt_out_nb(par.vid_data['size'],
                                                   0, par.bitrate_target)
    mplay_fr_over_max = algo_plugin.cnt_out_nb(par.vid_data['bitrate_mplayer'],
                                                    0, par.bitrate_target)

    br_over_pcent = algo_plugin.percentage(
        algo_plugin.margins(par.vid_data['bitrate_custom'])[2],
        par.bitrate_target)
    br_over_num = br_fr_above_maxi * 100 / len(par.vid_data['bitrate_custom'])
    mplay_over_pcent = algo_plugin.percentage(algo_plugin.margins(
        par.vid_data['bitrate_mplayer'])[2],
        par.bitrate_target)
    mplay_over_num = mplay_fr_over_max * 100
    mplay_over_num /= len(par.vid_data['bitrate_mplayer'])

    #
    #Plot graphs
    #
    fig = plot_plugin.create({'size': (20.0, 16.0), 'title': test_str})
    plots = []

    #Create QP values data
    y_val = []
    params = {
        'x_pos' : (4, 2),
        'y_pos' : (3, 1),
        'title' : 'QP values',
        'x_label' : 'Frame number',
        'y_label' : 'QP values',
        'lim_min' : algo_plugin.margins(par.vid_data['qp'])[0] - 0.5,
        'lim_max' : algo_plugin.margins(par.vid_data['qp'])[2] + 0.5,
        'grid' : True
        }
    to_plot = {
        'data' : par.vid_data['qp'],
        'color' : 'b-',
        'alpha' : 1.0
        }
    y_val.append(to_plot)
    #Create markers data (if needed)
    y_val.extend(add_markers(par, 'qp'))
    #Add linked text
    text = []
    text.append({
        'x_pos' : 1.0,
        'y_pos' : 1.01,
        'size' : 12,
        'alpha' : 0.8,
        'text' : 'Mean QP: %d' % (algo_plugin.margins(par.vid_data['qp'])[1])
        })
    #Draw QP plot
    plotted = plot_plugin.plot(params, x_val, y_val, texts=text)
    if plotted < 0:
        print("Error printing %s" % params.get('title', 'None'))
    else:
        plots.append(plotted)

    #Create Mplayer provided bitrate data
    y_val = []
    params = {
        'x_pos' : (4, 2),
        'y_pos' : (1, 0),
        'colspan' : 2,
        'rowspan' : 1,
        'title' : 'Instant bitrate (from mplayer)',
        'x_label' : 'Frame number',
        'y_label' : 'Bit rate (kbps)',
        'grid' : True
        }
    #Change y-axis scale if needed
    if isinstance(par.scale_y, str):
        params['scale_y'] = par.scale_y
    if algo_plugin.margins(par.vid_data['bitrate_mplayer'])[0] > par.bitrate_target:
        to_plot = {
            'data' : maxrate,
            'color' : 'k-',
            'alpha' : 0.6
            }
        y_val.append(to_plot)
        to_plot = {
            'data' : targrate,
            'color' : 'm--',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    to_plot = {
        'data' : par.vid_data['bitrate_mplayer'],
        'color' : 'r-'
        }
    y_val.append(to_plot)
    #Create markers data (if needed)
    y_val.extend(add_markers(par, 'bitrate_mplayer'))
    #Add linked text
    text = []
    text.append({
        'x_pos' : 1.0,
        'y_pos' : 1.01,
        'size' : 12,
        'alpha' : 0.8,
        'text' : 'Bitrate Max: %d (%d%% overshoot)\n \
                 Frames above max bitrate: %d (%d%%)' \
                 % (algo_plugin.margins(par.vid_data['bitrate_mplayer'])[2],
                    mplay_over_pcent,
                    mplay_fr_over_max,
                    mplay_over_num)
        })
    #Draw Mplayer provided bitrate plot
    plotted = plot_plugin.plot(params, x_val, y_val, texts=text)
    if plotted < 0:
        print("Error printing %s" % params.get('title', 'None'))
    else:
        plots.append(plotted)

    #Create size data
    y_val = []
    params = {
        'x_pos' : (4, 2),
        'y_pos' : (3, 0),
        'title' : 'Size of frames',
        'x_label' : 'Frame number',
        'y_label' : 'Size (bits)',
        'grid' : True
        }
    #Change y-axis scale if needed
    if isinstance(par.scale_y, str):
        params['scale_y'] = par.scale_y
    to_plot = {
        'data' : par.vid_data['size'],
        'color' : 'b-',
        'fill_color' : 'b',
        'fill_alpha' : 0.5
        }
    y_val.append(to_plot)
    #Create markers data (if needed)
    y_val.extend(add_markers(par, 'size'))
    #Draw Mplayer provided bitrate plot
    plotted = plot_plugin.plot(params, x_val, y_val)
    if plotted < 0:
        print("Error printing %s" % params.get('title', 'None'))
    else:
        plots.append(plotted)

    #Plot Mplayer average bitrate
    y_val = []
    params = {
        'x_pos' : (4, 2),
        'y_pos' : (2, 0),
        'colspan' : 2,
        'rowspan' : 1,
        'title' : 'Average bitrate (from mplayer)',
        'x_label' : 'Frame number',
        'y_label' : 'Bit rate (kbps)',
        'grid' : True
        }
    #Change y-axis scale if needed
    if isinstance(par.scale_y, str):
        params['scale_y'] = par.scale_y
    high_val = algo_plugin.margins(par.vid_data['bitrate_average'])[1]
    high_val += 0.25 * high_val
    if high_val < algo_plugin.margins(par.vid_data['bitrate_average'])[2]:
        params['limit_min'] = 0
        params['limit_max'] = high_val
    if algo_plugin.margins(par.vid_data['bitrate_average'])[2] > par.bitrate_target:
        to_plot = {
            'data' : maxrate,
            'color' : 'k-',
            'alpha' : 0.6
            }
        y_val.append(to_plot)
        to_plot = {
            'data' : targrate,
            'color' : 'm--',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    to_plot = {
        'data' : par.vid_data['bitrate_average'],
        'color' : 'y-',
        'fill_color' : 'y',
        'fill_alpha' : 0.5
        }
    y_val.append(to_plot)
    #Create markers data (if needed)
    y_val.extend(add_markers(par, 'bitrate_average'))
    #Draw Mplayer average plot
    plotted = plot_plugin.plot(params, x_val, y_val)
    if plotted < 0:
        print("Error printing %s" % params.get('title', 'None'))
    else:
        plots.append(plotted)

    #Create custom bitrate frames
    y_val = []
    params = {
        'x_pos' : (4, 2),
        'y_pos' : (0, 0),
        'colspan' : 2,
        'rowspan' : 1,
        'title' : 'Instant bitrate (calculated from image sizes)',
        'x_label' : 'Frame number',
        'y_label' : 'Bit rate (kbps)',
        'grid' : True
        }
    #Change y-axis scale if needed
    if isinstance(par.scale_y, str):
        params['scale_y'] = par.scale_y
    if algo_plugin.margins(par.vid_data['bitrate_custom'])[2] > par.bitrate_target:
        to_plot = {
            'data' : maxrate,
            'color' : 'k-',
            'alpha' : 0.6
            }
        y_val.append(to_plot)
        to_plot = {
            'data' : targrate,
            'color' : 'm--',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    to_plot = {
        'data' : par.vid_data['bitrate_custom'],
        'color' : 'r-'
        }
    y_val.append(to_plot)
    #Create markers data (if needed)
    y_val.extend(add_markers(par, 'bitrate_custom'))
    #Add linked text
    text = []
    text.append({
        'x_pos' : 1.0,
        'y_pos' : 1.01,
        'size' : 12,
        'alpha' : 0.8,
        'text' : 'Bitrate Max: %d (%d%% overshoot)\n \
                 Frames above max bitrate: %d (%d%%)' \
                 % (algo_plugin.margins(par.vid_data['bitrate_custom'])[2],
                    br_over_pcent,
                    br_fr_above_maxi,
                    br_over_num)
        })
    #Draw custom bitrate plot
    plotted = plot_plugin.plot(params, x_val, y_val, texts=text)
    if plotted < 0:
        print("Error printing %s" % params.get('title', 'None'))
    else:
        plots.append(plotted)

    fig.tight_layout()
    fig.subplots_adjust(top=0.94)

    #
    #Save to png (after resize)
    #
    if par.save:
        save_file = path.splitext(par.out_file)[0] + ".png"
        plot_plugin.save({'filename': save_file, 'format': 'png', 'dpi': 100,
                          'bbox_inches': 'tight'})

    #
    #Display
    #
    if par.display:
        plot_plugin.show()
    print(">>> Finished plotting %s" % par.out_file)
    return 0

def plot_multiple_stats(par):
    """
    Plot every scenarios
    Arguments:
        par: FolderOfVideos object
    Returns:
        int of the number of errors
    """
    #Get every stat files in directory
    errors = 0
    try:
        for files in par.videos:
            filename = path.split(files.in_file)[1]
            print("Processing %s" % filename)
            if plot_single_stats(files) < 0:
                errors += 1
    except (AttributeError, TypeError) as err:
        print("%s:%s" % ("plot_multiple_stats", err))
        return -1
    return errors

def plot_vid_stats(par):
    """
    Detects if it is a folder or file and plot stats
    Arguments:
        par: VideoParameters object
    Returns:
        int of the number of errors
    """
    ret = -1
    if isinstance(par, FolderOfVideos):
        ret = plot_multiple_stats(par)
    elif isinstance(par, VideoParameters):
        ret = plot_single_stats(par)
    else:
        print("Object type not handled")
        return -1
    return ret


class TestPlot(unittest.TestCase):
    """
    Unittest
    """
    def test_plot_vid_stats(self):
        """
        unittest for plot_vid_stats
        """
        self.failIf(plot_vid_stats(8) > 0)
        self.failIf(plot_vid_stats("Duh") > 0)

    def test_plot_multiple_stats(self):
        """
        unittest for plot_multiple_stats
        """
        self.failIf(plot_multiple_stats(8) > 0)
        self.failIf(plot_multiple_stats("Duh") > 0)

    def test_plot_single_stats(self):
        """
        unittest for plot_single_stats
        """
        self.failIf(plot_single_stats(8) > 0)
        self.failIf(plot_single_stats("Duh") > 0)

if __name__ == "__main__":
    unittest.main()
