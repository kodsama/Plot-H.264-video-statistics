#!/usr/bin/env python
# coding: utf-8
"""
Python script that plots video data from mplayer
"""
from os import path
from numpy import average, amin, amax, count_nonzero, nan
from matplotlib import pyplot as plt
from matplotlib import mlab
from params import VideoParameters, FolderOfVideos
#TODO: Import only specified modules and change name of it to generic
import plugins.parse_mplayer as parse_plugin
import plugins.plot_matplotlib as plot_plugin
import unittest

def plot_single_vid_stats(par):
    """
    Plot a single video stats data
    """
    if not isinstance(par, VideoParameters):
        print("plot_single_vid_stats:%s is not %s" % (type(par), VideoParameters))
        return -1
    #
    #Check that we are good to go
    #
    try:
        par.check_if_good_to_plot()
    except:
        print("Error checking if good to plot, is object VideoParameters ?")
        return -1
    if not par.good_to_plot:
        print("Missing parameters to plot video")
        return -1

    #
    #Parse vstat file
    #
    print(">>> Starting plot of %s" % par.stat_file)
    data = parse_plugin.parse(par.stat_file)

    #
    #Create picture title
    #
    filename = path.splitext(path.basename(par.stat_file))[0]
    test_str = []
    test_str.append("Video: %s" % filename)
    test_str.append("              maximum bitrate:%s" % par.bitrate_target)
    test_str.append("              gop:%s" % par.gop_size)
    test_str.append("              framerate:%s" % par.framerate)
    test_str = ''.join(test_str)

    #
    #Create instant bitrate data
    #
    x_val = list(range(1, data.frames))
    targ = par.bitrate_target*0.95
    maxrate = [par.bitrate_target for fr in x_val]
    targrate = [targ for fr in x_val]
    calc_bitrate = parse_plugin.PerFrameData()

    parse_plugin.compute_average(calc_bitrate, x_val, data.size,
                                  par.framerate, par.window, 8, 1024)

    calc_bitrate.find_margins()
    br_fr_above_maxi = calc_bitrate.val_between_thr(0, par.bitrate_target)
    mplay_fr_over_max = data.mplay_br.val_between_thr(0, par.bitrate_target)

    br_over_pcent = (calc_bitrate.maxi.uframe - par.bitrate_target) *100
    br_over_pcent /= par.bitrate_target
    br_over_num = br_fr_above_maxi * 100 / data.frames
    mplay_over_pcent = (data.mplay_br.maxi.uframe - par.bitrate_target) *100
    mplay_over_pcent /= par.bitrate_target
    mplay_over_num = mplay_fr_over_max * 100 / data.frames

    #
    #Plot graphs
    #
    fig = plt.figure(figsize=(20.0, 16.0))
    fig.suptitle(test_str)
    plots = []

    #Create QP values data
    y_val = []
    params = {
        'x_pos' : (4, 2),
        'y_pos' : (3, 1),
        'title' : 'QP values',
        'x_label' : 'Frame number',
        'y_label' : 'QP values',
        'lim_min' : data.qp.mini.uframe-0.5,
        'lim_max' : data.qp.maxi.uframe+0.5,
        'grid' : True
        }
    to_plot = {
        'data' : data.qp.frames.uframe,
        'color' : 'b-',
        'alpha' : 1.0
        }
    y_val.append(to_plot)
    #Create markers data (if needed)
    if par.frametype_markers & 1: #B-frame markers
        to_plot = {
            'data' : data.qp.frames.bframe,
            'color' : 'co',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    if par.frametype_markers & 2: #P-frame markers
        to_plot = {
            'data' : data.qp.frames.pframe,
            'color' : 'go',
            'alpha' : 0.5}
        y_val.append(to_plot)
    if par.frametype_markers & 4: #I-frame markers
        to_plot = {
            'data' : data.qp.frames.iframe,
            'color' : 'mo',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    #Add linked text
    text = []
    text.append({
        'x_pos' : 1.0,
        'y_pos' : 1.01,
        'size' : 12,
        'alpha' : 0.8,
        'text' : 'QP average: %d' % (data.qp.ave.uframe)
        })
    #Draw QP plot
    plotted = plot_plugin.plot(params, x_val, y_val, text)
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
    if data.mplay_br.maxi.uframe > par.bitrate_target:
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
        'data' : data.mplay_br.frames.uframe,
        'color' : 'r-'
        }
    y_val.append(to_plot)
    #Create markers data (if needed)
    if par.frametype_markers & 1: #B-frame markers
        to_plot = {
            'data' : data.mplay_br.frames.bframe,
            'color' : 'co',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    if par.frametype_markers & 2: #P-frame markers
        to_plot = {
            'data' : data.mplay_br.frames.pframe,
            'color' : 'go',
            'alpha' : 0.5
        }
        y_val.append(to_plot)
    if par.frametype_markers & 4: #I-frame markers
        to_plot = {
            'data' : data.mplay_br.frames.iframe,
            'color' : 'mo',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    #Add linked text
    text = []
    text.append({
        'x_pos' : 1.0,
        'y_pos' : 1.01,
        'size' : 12,
        'alpha' : 0.8,
        'text' : 'Bitrate Max: %d (%d pcent overshoot)\nFrames above max bitrate: %d (%d pcent)' % (data.mplay_br.maxi.uframe,
                    mplay_over_pcent, mplay_fr_over_max, mplay_over_num)
        })
    #Draw Mplayer provided bitrate plot
    plotted = plot_plugin.plot(params, x_val, y_val, text)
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
        'data' : data.size.frames.uframe,
        'color' : 'b-',
        'fill_color' : 'b',
        'fill_alpha' : 0.5
        }
    y_val.append(to_plot)
    #Create markers data (if needed)
    if par.frametype_markers & 1: #B-frame markers
        to_plot = {
            'data' : data.size.frames.bframe,
            'color' : 'co',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    if par.frametype_markers & 2: #P-frame markers
        to_plot = {
            'data' : data.size.frames.pframe,
            'color' : 'go',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    if par.frametype_markers & 4: #I-frame markers
        to_plot = {
            'data' : data.size.frames.iframe,
            'color' : 'mo',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    #Draw size plot
    plot = plot_plugin.plot(params, x_val, y_val, None)
    if plot < 0:
        print("Error printing %s" % params.get('title', 'None'))
    else:
        plots.append(plot)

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
    high_val = data.ave_br.ave.uframe + 0.25 * data.ave_br.ave.uframe
    if high_val < data.ave_br.maxi.uframe:
        params['limit_min'] = 0
        params['limit_max'] = high_val
    if data.ave_br.maxi.uframe > par.bitrate_target:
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
        'data' : data.ave_br.frames.uframe,
        'color' : 'y-',
        'fill_color' : 'y',
        'fill_alpha' : 0.5
        }
    y_val.append(to_plot)
    #Create markers data (if needed)
    if par.frametype_markers & 1: #B-frame markers
        to_plot = {
            'data' : data.ave_br.frames.bframe,
            'color' : 'co',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    if par.frametype_markers & 2: #P-frame markers
        to_plot = {
            'data' : data.ave_br.frames.pframe,
            'color' : 'go',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    if par.frametype_markers & 4: #I-frame markers
        to_plot = {
            'data' : data.ave_br.frames.iframe,
            'color' : 'mo',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    #Draw Mplayer average plot
    plotted = plot_plugin.plot(params, x_val, y_val, None)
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
    if calc_bitrate.maxi.uframe > par.bitrate_target:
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
        'data' : calc_bitrate.frames.uframe,
        'color' : 'r-'
        }
    y_val.append(to_plot)
    #Create markers data (if needed)
    if par.frametype_markers & 1: #B-frame markers
        to_plot = {
            'data' : calc_bitrate.frames.bframe,
            'color' : 'co',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    if par.frametype_markers & 2: #P-frame markers
        to_plot = {
            'data' : calc_bitrate.frames.pframe,
            'color' : 'go',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    if par.frametype_markers & 4: #I-frame markers
        to_plot = {
            'data' : calc_bitrate.frames.iframe,
            'color' : 'mo',
            'alpha' : 0.5
            }
        y_val.append(to_plot)
    #Add linked text
    text = []
    text.append({
        'x_pos' : 1.0,
        'y_pos' : 1.01,
        'size' : 12,
        'alpha' : 0.8,
        'text' : 'Bitrate Max: %d (%d pcent overshoot)\nFrames above max bitrate: %d (%d pcent)' % (calc_bitrate.maxi.uframe,
                    br_over_pcent, br_fr_above_maxi, br_over_num)
        })
    #Draw custom bitrate plot
    plotted = plot_plugin.plot(params, x_val, y_val, text)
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
        save_file = path.splitext(par.stat_file)[0] + ".png"
        plt.savefig(save_file, format='png', dpi=100, bbox_inches='tight')

    #
    #Display
    #
    if par.display:
        plt.show()
    print(">>> Finished plotting %s" % par.stat_file)
    return 0

def plot_multiple_vid_stats(par):
    """
    Plot every scenarios
    """
    if not isinstance(par, FolderOfVideos):
        print("plot_multiple_vid_stats:%s is not %s" % (type(par), FolderOfVideos))
        return -1
    #Get every stat files in directory
    errors = 0
    for files in par.videos:
        filename = path.split(files.in_file)[1]
        print("Processing %s" % filename)
        if plot_single_vid_stats(files) < 0:
            errors += 1
    return errors

def plot_vid_stats(par):
    """
    Detects if it is a folder or file and plot stats
    """
    ret = -1
    if isinstance(par, FolderOfVideos):
        ret = plot_multiple_vid_stats(par)
    elif isinstance(par, VideoParameters):
        ret = plot_single_vid_stats(par)
    else:
        print("Object type not handled")
        return -1
    return ret


class testPlot(unittest.TestCase):
    """
    Unittest
    """
    def test_plot_vid_stats(self):
        """
        unittest for plot_vid_stats
        """
        self.failIf(plot_vid_stats(8) > 0)
        self.failIf(plot_vid_stats("Duh") > 0)

    def test_plot_multiple_vid_stats(self):
        """
        unittest for plot_multiple_vid_stats
        """
        self.failIf(plot_multiple_vid_stats(8) > 0)
        self.failIf(plot_multiple_vid_stats("Duh") > 0)

    def test_plot_single_vid_stats(self):
        """
        unittest for plot_single_vid_stats
        """
        self.failIf(plot_single_vid_stats(8) > 0)
        self.failIf(plot_single_vid_stats("Duh") > 0)

if __name__ == "__main__":
    unittest.main()
