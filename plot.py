#!/usr/bin/env python
# coding: utf-8
"""
Python script that plots video data from mplayer
"""
from os import path
from numpy import average, amin, amax, count_nonzero, nan
from matplotlib import pyplot as plt
from matplotlib import mlab as mlab
from params import VideoParameters, FolderOfVideos

class PerFrameTypeData(object):
    """
    Contains the statistics per frame type
    """
    def __init__(self):
        self.a = [] #Data for all frame types
        self.i = [] #Data for I-frames only (contains 0 if not of that type)
        self.p = [] #Data for P-frames only (contains 0 if not of that type)
        self.b = [] #Data for B-frames only (contains 0 if not of that type)
        self.a_min = -1 #Minimum found for these values
        self.a_ave = -1  #Average found for these values
        self.a_max = -1 #Maximum found for these values
        self.i_min = -1 #Minimum found for I-frame values
        self.i_ave = -1  #Average found for I-frame values
        self.i_max = -1 #Maximum found for I-frame values
        self.p_min = -1 #Minimum found for P-frame values
        self.p_ave = -1  #Average found for P-frame values
        self.p_max = -1 #Maximum found for P-frame values
        self.b_min = -1 #Minimum found for B-frame values
        self.b_ave = -1  #Average found for B-frame values
        self.b_max = -1 #Maximum found for B-frame values

    def find_margins(self):
        """
        Finds min, max and average of available data
        """
        self.a_min = amin(self.a)
        self.a_ave = average(self.a)
        self.a_max = amax(self.a)
        self.i_min = amin(self.i)
        self.i_ave = average(self.i)
        self.i_max = amax(self.i)
        self.p_min = amin(self.p)
        self.p_ave = average(self.p)
        self.p_max = amax(self.p)
        self.b_min = amin(self.b)
        self.b_ave = average(self.b)
        self.b_max = amax(self.b)

    def val_between_thr(self, low_thr, high_thr):
        """
        Returns the number of values which are between thresholds
        """
        return count_nonzero((low_thr < self.a) & (self.a < high_thr))

class MplayerParser(object):
    """
    Contains everything (data + method) to handle mplayer vstat
    """
    def __init__(self):
        self.frames = 1
        self.qp = PerFrameTypeData()
        self.size = PerFrameTypeData()
        self.mplay_br = PerFrameTypeData()
        self.ave_br = PerFrameTypeData()

    def save_by_type(self, data, typ, datapertype):
        """
        Saves data in the corresponding array depending on its frame type
        """
        default = nan
        value = int(data)
        if typ == 'I':
            datapertype.a.append(value)
            datapertype.i.append(value)
            datapertype.p.append(default)
            datapertype.b.append(default)
        elif typ == 'P':
            datapertype.a.append(value)
            datapertype.i.append(default)
            datapertype.p.append(value)
            datapertype.b.append(default)
        elif typ == 'B':
            datapertype.a.append(value)
            datapertype.i.append(default)
            datapertype.p.append(default)
            datapertype.b.append(value)
        else:
            return -1
        return 0

    def compute_average(self, out, x, y, framerate, seconds, mult, div):
        """
        Compute average on seconds from data in y, output to out the results
        mult and div are scaling parameters
        Average is done on framerate * seconds values
        """
        goback = 0
        values = framerate * seconds
        for fr in x[:-1]:
            if fr < values:
                goback = fr
            elif fr == values:
                goback = values
            if goback <= 1:
                self.save_by_type(0, 'B', out) #Fill in missing data
                self.save_by_type(0, 'B', out) #Fill in missing data
                continue

            sec_ave = 0
            #Sum data
            for prev in range (0, goback):
                if y.a[fr-prev] != 'nan':
                    sec_ave += y.a[fr-prev]
            #Scale if requested
            sec_ave = (sec_ave * mult) / div
            #Get the per second average (accurate only when full window)
            sec_ave /= seconds

            #Simulate frame type
            if y.i[fr] is not nan:
                self.save_by_type(sec_ave, 'I', out)
            elif y.p[fr] is not nan:
                self.save_by_type(sec_ave, 'P', out)
            elif y.b[fr] is not nan:
                self.save_by_type(sec_ave, 'B', out)
        return 0

    def parse_vstat(self, stat_file):
        """
        Parse the vstat file and retrieve its data in data_out
        """
        #Data positions in the vstat file
        #frame_number = 1 #Unused for now
        qp_value = 3
        frame_size = 5
        #sum_size = 7 #Unused for now
        #frame_time = 9 #Unused for now
        mplay_bitrate = 11
        ave_bitrate = 13
        frame_type = 15

        #Open file
        try:
            csv = mlab.csv2rec(stat_file, comments='*', delimiter=' ')
        except IndexError:
            print "File seems empty !"
            return -1
        except OSError:
            print "File doesn't exist !"
            return -1
        if csv is None:
            print "Error when opening file !"
            return -1

        self.frames = 1
        #Parse file
        for line in csv:
            try:
                #Frame type
                fr_type = line[frame_type]
                #QP
                current_qp = int(line[qp_value])
                if (current_qp > 1 and current_qp < 51):
                    self.save_by_type(current_qp, fr_type, self.qp)
                else:
                    print "QP isn't sane, skipping frame"
                    break
                #Frame size
                current_frame_size = int(line[frame_size])
                self.save_by_type(current_frame_size, fr_type, self.size)
                #Mplayer bitrate
                current_mplay_br = float(line[mplay_bitrate][:-7])
                self.save_by_type(current_mplay_br, fr_type, self.mplay_br)
                #Average bitrate
                current_ave_br = float(line[ave_bitrate][:-7])
                self.save_by_type(current_ave_br, fr_type, self.ave_br)
                self.frames += 1

            except AttributeError:
                print "WARNING: Unexpected data after frame %d" % self.frames
                break

        #Get stats about retrieved data
        self.qp.find_margins()
        self.size.find_margins()
        self.mplay_br.find_margins()
        self.ave_br.find_margins()

class PlotStats(object):
    """
    Contains the plotting definitions
    """

    def __init__(self):
        """
        Initialize the parameters and fills it in
        """
        self.fig = None
        self.plot_text = None
        self.plots = []

    def plot_vid_stats(self, par):
        """
        Detects if it is a folder or file and plot stats
        """
        ret = -1
        if isinstance(par, FolderOfVideos):
            ret = self.plot_multiple_vid_stats(par)
        elif isinstance(par, VideoParameters):
            ret = self.plot_single_vid_stats(par)
        else:
            print "Object type not handled"
            return -1
        return ret

    def plot_graph(self, params, x_val, y_val, texts):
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
            print "Please provide a dictionnary as parameter"
            return -1

        #Create plot
        if not params.get('x_pos') or not params.get('y_pos'):
            print "Please provide coordinates"
            return -1
        if (not isinstance(params.get('x_pos'), tuple) or
            not isinstance(params.get('y_pos'), tuple)):
            print "Please provide correct coordinates"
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
            print "Expected a list ! not a %s" % type(y_val)
            return -1
        #Plot everything we want
        for val in y_val:
            if not isinstance(val, dict):
                print "Expected a dictionary ! not a %s" % type(val)
                continue
            if len(val.get('data', 0)) != len(x_val):
                print "Invalid val size (x:%d, y:%d)" % (len(x_val), len(val))
                continue

            #Create plot
            graph.plot(x_val, val.get('data'),
                       val.get('color', 'k'),
                       alpha=val.get('alpha', '1.0'))
            #Add filling ?
            if (val.get('fill_color') or val.get('fill_alpha')):
                graph.fill_between(x_val, val.get('data'),
                                   facecolor=val.get('fill_color', 'k'),
                                   alpha=val.get('fill_alpha', 1.0))
        #Add texts
        if texts is not None and isinstance(texts, list):
            for txt in texts:
                if not isinstance(txt, dict):
                    print "Expected a dictionary ! not a %s" % type(txt)
                    continue
                if txt.get('text') and len(txt.get('text')) > 0:
                    graph.text(txt.get('x_pos', 1.0), txt.get('y_pos', 1.0),
                        txt.get('text'),
                        horizontalalignment=txt.get('align','right'),
                        color=txt.get('align','black'),
                        fontsize=txt.get('size',10),
                        alpha=txt.get('alpha',1.0),
                        transform=graph.transAxes)
                else:
                    print "this string doesn't contain any text ?!"
        return graph

    def plot_single_vid_stats(self, par):
        """
        Plot a single video stats data
        """
        #Check that we are good to go
        try:
            par.check_if_good_to_plot()
        except:
            print "Error checking if good to plot, is object VideoParameters ?"
            return -1
        if not par.good_to_plot:
            print "Missing parameters to plot video"
            return -1

        #
        #Parse vstat file
        #
        print (">>> Starting plot of %s" % par.stat_file)
        data = MplayerParser()
        data.parse_vstat(par.stat_file)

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
        x_val = range(1, data.frames)
        targ = par.bitrate_target*0.95
        maxrate = [par.bitrate_target for fr in x_val]
        targrate = [targ for fr in x_val]
        calc_bitrate = PerFrameTypeData()

        data.compute_average(calc_bitrate, x_val, data.size,
                             par.framerate, par.window, 8, 1024)

        calc_bitrate.find_margins()
        br_fr_above_maxi = calc_bitrate.val_between_thr(0, par.bitrate_target)
        mplay_fr_over_max = data.mplay_br.val_between_thr(0, par.bitrate_target)

        br_over_pcent = (calc_bitrate.a_max - par.bitrate_target) * 100
        br_over_pcent /= par.bitrate_target
        br_over_num = br_fr_above_maxi * 100 / data.frames
        mplay_over_pcent = (data.mplay_br.a_max - par.bitrate_target) * 100
        mplay_over_pcent /= par.bitrate_target
        mplay_over_num = mplay_fr_over_max * 100 / data.frames

        #
        #Plot graphs
        #
        self.fig = plt.figure(figsize=(20.0, 16.0))
        self.fig.suptitle(test_str)

        #Create QP values data
        y_val = []
        params = {
            'x_pos' : (4, 2),
            'y_pos' : (3, 1),
            'title' : 'QP values',
            'x_label' : 'Frame number',
            'y_label' : 'QP values',
            'lim_min' : data.qp.a_min-0.5,
            'lim_max' : data.qp.a_max+0.5,
            'grid' : True
            }
        to_plot = {'data' : data.qp.a, 'color' : 'b-', 'alpha' : 1.0}
        y_val.append(to_plot)
        #Create markers data (if needed)
        if par.frametype_markers & 1: #B-frame markers
            to_plot = {'data' : data.qp.b, 'color' : 'mo', 'alpha' : 0.5}
            y_val.append(to_plot)
        if par.frametype_markers & 2: #P-frame markers
            to_plot = {'data' : data.qp.p, 'color' : 'go', 'alpha' : 0.5}
            y_val.append(to_plot)
        if par.frametype_markers & 4: #I-frame markers
            to_plot = {'data' : data.qp.i, 'color' : 'co', 'alpha' : 0.5}
            y_val.append(to_plot)
        #Add linked text
        text = []
        text.append({
            'x_pos' : 1.0,
            'y_pos' : 1.01,
            'size' : 12,
            'alpha' : 0.8,
            'text' : 'QP average: %d' % (data.qp.a_ave)
            })
        #Draw QP plot
        plot = self.plot_graph(params, x_val, y_val, text)
        if self.plots < 0:
            print "Error printing %s" % params.get('title', 'None')
        else:
            self.plots.append(plot)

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
        if data.mplay_br.a_max > par.bitrate_target:
            to_plot = {'data' : maxrate, 'color' : 'k-', 'alpha' : 0.6}
            y_val.append(to_plot)
            to_plot = {'data' : targrate, 'color' : 'm--', 'alpha' : 0.5}
            y_val.append(to_plot)
        to_plot = {'data' : data.mplay_br.a, 'color' : 'r-'}
        y_val.append(to_plot)
        #Create markers data (if needed)
        if par.frametype_markers & 1: #B-frame markers
            to_plot = {'data' : data.mplay_br.b, 'color' : 'mo', 'alpha' : 0.5}
            y_val.append(to_plot)
        if par.frametype_markers & 2: #P-frame markers
            to_plot = {'data' : data.mplay_br.p, 'color' : 'go', 'alpha' : 0.5}
            y_val.append(to_plot)
        if par.frametype_markers & 4: #I-frame markers
            to_plot = {'data' : data.mplay_br.i, 'color' : 'co', 'alpha' : 0.5}
            y_val.append(to_plot)
        #Add linked text
        text = []
        text.append({
            'x_pos' : 1.0,
            'y_pos' : 1.01,
            'size' : 12,
            'alpha' : 0.8,
            'text' : 'Bitrate Max: %d (%d pcent overshoot)\nFrames above max bitrate: %d (%d pcent)' % (data.mplay_br.a_max,
                     mplay_over_pcent, mplay_fr_over_max, mplay_over_num)
            })
        #Draw Mplayer provided bitrate plot
        plot = self.plot_graph(params, x_val, y_val, text)
        if self.plots < 0:
            print "Error printing %s" % params.get('title', 'None')
        else:
            self.plots.append(plot)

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
        to_plot = {
            'data' : data.size.a,
            'color' : 'b-',
            'fill_color' : 'b',
            'fill_alpha' : 0.5
            }
        y_val.append(to_plot)
        #Create markers data (if needed)
        if par.frametype_markers & 1: #B-frame markers
            to_plot = {'data' : data.size.b, 'color' : 'mo', 'alpha' : 0.5}
            y_val.append(to_plot)
        if par.frametype_markers & 2: #P-frame markers
            to_plot = {'data' : data.size.p, 'color' : 'go', 'alpha' : 0.5}
            y_val.append(to_plot)
        if par.frametype_markers & 4: #I-frame markers
            to_plot = {'data' : data.size.i, 'color' : 'co', 'alpha' : 0.5}
            y_val.append(to_plot)
        #Draw size plot
        plot = self.plot_graph(params, x_val, y_val, None)
        if self.plots < 0:
            print "Error printing %s" % params.get('title', 'None')
        else:
            self.plots.append(plot)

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
        high_val = data.ave_br.a_ave + 0.25 * data.ave_br.a_ave
        if high_val < data.ave_br.a_max:
            params['limit_min'] = 0
            params['limit_max'] = high_val
        if data.ave_br.a_max > par.bitrate_target:
            to_plot = {'data' : maxrate, 'color' : 'k-', 'alpha' : 0.6}
            y_val.append(to_plot)
            to_plot = {'data' : targrate, 'color' : 'm--', 'alpha' : 0.5}
            y_val.append(to_plot)
        to_plot = {
            'data' : data.ave_br.a,
            'color' : 'y-',
            'fill_color' : 'y',
            'fill_alpha' : 0.5
            }
        y_val.append(to_plot)
        #Create markers data (if needed)
        if par.frametype_markers & 1: #B-frame markers
            to_plot = {'data' : data.ave_br.b, 'color' : 'mo', 'alpha' : 0.5}
            y_val.append(to_plot)
        if par.frametype_markers & 2: #P-frame markers
            to_plot = {'data' : data.ave_br.p, 'color' : 'go', 'alpha' : 0.5}
            y_val.append(to_plot)
        if par.frametype_markers & 4: #I-frame markers
            to_plot = {'data' : data.ave_br.i, 'color' : 'co', 'alpha' : 0.5}
            y_val.append(to_plot)
        #Draw Mplayer average plot
        plot = self.plot_graph(params, x_val, y_val, None)
        if self.plots < 0:
            print "Error printing %s" % params.get('title', 'None')
        else:
            self.plots.append(plot)

        #Plot custom bitrate frames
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
        if calc_bitrate.a_max > par.bitrate_target:
            to_plot = {'data' : maxrate, 'color' : 'k-', 'alpha' : 0.6}
            y_val.append(to_plot)
            to_plot = {'data' : targrate, 'color' : 'm--', 'alpha' : 0.5}
            y_val.append(to_plot)
        to_plot = {'data' : calc_bitrate.a, 'color' : 'r-'}
        y_val.append(to_plot)
        #Create markers data (if needed)
        if par.frametype_markers & 1: #B-frame markers
            to_plot = {'data' : calc_bitrate.b, 'color' : 'mo', 'alpha' : 0.5}
            y_val.append(to_plot)
        if par.frametype_markers & 2: #P-frame markers
            to_plot = {'data' : calc_bitrate.p, 'color' : 'go', 'alpha' : 0.5}
            y_val.append(to_plot)
        if par.frametype_markers & 4: #I-frame markers
            to_plot = {'data' : calc_bitrate.i, 'color' : 'co', 'alpha' : 0.5}
            y_val.append(to_plot)
        #Add linked text
        text = []
        text.append({
            'x_pos' : 1.0,
            'y_pos' : 1.01,
            'size' : 12,
            'alpha' : 0.8,
            'text' : 'Bitrate Max: %d (%d pcent overshoot)\nFrames above max bitrate: %d (%d pcent)' % (calc_bitrate.a_max,
                     br_over_pcent, br_fr_above_maxi, br_over_num)
            })
        #Draw custom bitrate plot
        plot = self.plot_graph(params, x_val, y_val, text)
        if self.plots < 0:
            print "Error printing %s" % params.get('title', 'None')
        else:
            self.plots.append(plot)

        self.fig.tight_layout()
        self.fig.subplots_adjust(top=0.94)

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
        print (">>> Finished plotting %s" % par.stat_file)
        return 0

    def plot_multiple_vid_stats(self, par):
        """
        Plot every scenarios
        """
        #Get every stat files in directory
        errors = 0
        for files in par.videos:
            filename = path.split(files.in_file)[1]
            print "Processing %s" % filename
            if self.plot_single_vid_stats(files) < 0:
                errors += 1
        return errors

if __name__ == "__main__":
    print "This part is not meant to be called directly"
