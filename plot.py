#!/usr/bin/env python
# coding: utf-8
"""
Python script that plots video data from mplayer
"""
from os import path
from numpy import average, amin, amax, count_nonzero, nan
from matplotlib import pyplot as plt
from matplotlib import mlab as mlab
from common import list_files_in_dir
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

        print (">>> Starting plot of %s" % par.stat_file)
        try:
            csv = mlab.csv2rec(par.stat_file, comments='*', delimiter=' ')
        except IndexError:
            print "File seems empty !"
            return -1
        except OSError:
            print "File doesn't exist !"
            return -1
        if csv is None:
            print "Error when opening file !"
            return -1
        #
        #Separate frames data
        #

        #List parts of the vstat file
        frame_number = 1
        qp_value = 3
        frame_size = 5
        sum_size = 7
        frame_time = 9
        mplay_bitrate = 11
        ave_bitrate = 13
        frame_type = 15

        frames = 1
        qp = PerFrameTypeData()
        size = PerFrameTypeData()
        time = PerFrameTypeData()
        mplay_br = PerFrameTypeData()
        ave_br = PerFrameTypeData()

        br_fr_above_maxi = 0
        mplay_fr_over_max = 0
        ave_fr_over_max = 0

        for line in csv:
            try:
                #Frame type
                fr_type = line[frame_type]
                #QP
                current_qp = int(line[qp_value])
                if (current_qp > 1 and current_qp < 51):
                    self.save_by_type(current_qp, fr_type, qp)
                else:
                    print "QP isn't sane, skipping frame"
                    break
                #Frame size
                current_frame_size = int(line[frame_size])
                self.save_by_type(current_frame_size, fr_type, size)
                #Time
                current_time = float(line[frame_time])
                self.save_by_type(current_time, fr_type, time)
                #Mplayer bitrate
                current_mplay_br = float(line[mplay_bitrate][:-7])
                self.save_by_type(current_mplay_br, fr_type, mplay_br)
                #Average bitrate
                current_ave_br = float(line[ave_bitrate][:-7])
                self.save_by_type(current_ave_br, fr_type, ave_br)
                frames += 1

            except AttributeError:
                print "WARNING: Unexpected data after frame %d" % frames
                if frames == 0:
                    return -1
                break

        #Get stats about retrieved data
        qp.find_margins()
        size.find_margins()
        time.find_margins()
        mplay_br.find_margins()
        ave_br.find_margins()
        mplay_fr_over_max = mplay_br.val_between_thr(0, par.bitrate_target)
        ave_fr_over_max = ave_br.val_between_thr(0, par.bitrate_target)

        filename = path.splitext(path.basename(par.stat_file))[0]
        #
        #Create picture title and bitrate
        #
        test_str = []
        test_str.append("Video: %s" % filename)
        test_str.append("                     maximum bitrate:%s" % par.bitrate_target)
        test_str.append("                     gop:%s" % par.gop_size)
        test_str.append("                     framerate:%s" % par.framerate)
        test_str = ''.join(test_str)

        #
        #Create instant bitrate data
        #
        x_val = range(1, frames)
        targ = par.bitrate_target*0.95
        maxrate = [par.bitrate_target for fr in x_val]
        targrate = [targ for fr in x_val]
        calc_bitrate = PerFrameTypeData()

        self.compute_average(calc_bitrate, x_val, size,
                             par.framerate, par.window, 8, 1024)

        calc_bitrate.find_margins()
        br_fr_above_maxi = calc_bitrate.val_between_thr(0, par.bitrate_target)

        br_over_pcent = (calc_bitrate.a_max - par.bitrate_target) * 100
        br_over_pcent /= par.bitrate_target
        br_over_num = br_fr_above_maxi * 100 / frames
        mplay_over_pcent = (mplay_br.a_max - par.bitrate_target) * 100
        mplay_over_pcent /= par.bitrate_target
        mplay_over_num = mplay_fr_over_max * 100 / frames

        #
        #Plot graphs
        #
        self.fig = plt.figure(figsize=(20.0, 16.0))
        self.fig.suptitle(test_str)

        #Plot QP values
        plot_qp = plt.subplot2grid((4, 2), (3, 1))
        #Markers
        if par.frametype_markers & 4: #I-frame markers
            plot_qp.plot(x_val, qp.i, 'co')
        if par.frametype_markers & 2: #P-frame markers
            plot_qp.plot(x_val, qp.p, 'go')
        if par.frametype_markers & 1: #B-frame markers
            plot_qp.plot(x_val, qp.b, 'mo')
        plot_qp.plot(x_val, qp.a, 'b-')
        plot_qp.grid()
        plot_qp.set_ylim([qp.a_min-0.5, qp.a_max+0.5])
        plot_qp.set_title('QP values')
        plot_qp.set_xlabel('Frame number')
        plot_qp.set_ylabel('QP value')
        plot_qp.text(1.0, 1.01, 'QP average: %d' % (qp.a_ave),
            horizontalalignment='right', color='black', fontsize=12, alpha=0.8,
            transform=plot_qp.transAxes)

        #Plot mplayer provided bitrate
        plot_mplay_br = plt.subplot2grid((4, 2), (1, 0), colspan=2, rowspan=1)
        if mplay_br.a_max > par.bitrate_target:
            plot_mplay_br.plot(x_val, maxrate, 'k-', alpha=0.6)
            plot_mplay_br.plot(x_val, targrate, 'm--', alpha=0.5)
        else:
            plot_mplay_br.set_ylim([mplay_br.a_min, mplay_br.a_max])
        if par.frametype_markers & 4: #I-frame markers
            plot_mplay_br.plot(x_val, mplay_br.i, 'co')
        if par.frametype_markers & 2: #P-frame markers
            plot_mplay_br.plot(x_val, mplay_br.p, 'go')
        if par.frametype_markers & 1: #B-frame markers
            plot_mplay_br.plot(x_val, mplay_br.b, 'mo')
        plot_mplay_br.plot(x_val, mplay_br.a, 'r-')
        plot_mplay_br.grid()
        #plot_mplay_br.fill_between(x_val, mplay_br.a, where=mplay_br>=par.bitrate_target,
                                #facecolor='red', interpolate=True, alpha=0.25)
        #plot_mplay_br.fill_between(x_val, mplay_br.a, where=mplay_br<par.bitrate_target,
                                #facecolor='green', alpha=0.2)
        plot_mplay_br.set_title('Instant bitrate (from mplayer)')
        plot_mplay_br.set_xlabel('Frame number')
        plot_mplay_br.set_ylabel('Bit rate (kbps)')
        plot_mplay_br.text(1.0, 1.01,
            ('Bitrate Max: %d (%d pcent overshoot)\nFrames above max bitrate: %d (%d pcent)' % (mplay_br.a_max,
            mplay_over_pcent, mplay_fr_over_max, mplay_over_num)),
            horizontalalignment='right', color='black', fontsize=12, alpha=0.8,
            transform=plot_mplay_br.transAxes)

        #Plot Size
        plot_size = plt.subplot2grid((4, 2), (3, 0))
        #plot_size.set_ylim([size.a_min, size.a_max])
        if par.frametype_markers & 4: #I-frame markers
            plot_size.plot(x_val, size.i, 'co')
        if par.frametype_markers & 2: #P-frame markers
            plot_size.plot(x_val, size.p, 'go')
        if par.frametype_markers & 1: #B-frame markers
            plot_size.plot(x_val, size.b, 'mo')
        plot_size.plot(x_val, size.a, 'b-')
        plot_size.grid()
        plot_size.fill_between(x_val, size.a, facecolor='b', alpha=0.5)
        plot_size.set_title('Size of frames')
        plot_size.set_xlabel('Frame number')
        plot_size.set_ylabel('Size')

        #Plot Mplayer average bitrate
        plot_ave_br = plt.subplot2grid((4, 2), (2, 0), colspan=2, rowspan=1)
        high_val = ave_br.a_ave + 0.25 * ave_br.a_ave
        if high_val > ave_br.a_max:
            high_val = ave_br.a_max
        plot_ave_br.plot(x_val, maxrate, 'k-', alpha=0.6)
        plot_ave_br.plot(x_val, targrate, 'm--', alpha=0.5)
        if ave_br.a_max < par.bitrate_target:
            high_val = ave_br.a_max
        plot_ave_br.set_ylim([ave_br.a_min, high_val])
        if par.frametype_markers & 4: #I-frame markers
            plot_ave_br.plot(x_val, ave_br.i, 'co')
        if par.frametype_markers & 2: #P-frame markers
            plot_ave_br.plot(x_val, ave_br.p, 'go')
        if par.frametype_markers & 1: #B-frame markers
            plot_ave_br.plot(x_val, ave_br.b, 'mo')
        plot_ave_br.plot(x_val, ave_br.a, 'y-')
        plot_ave_br.grid()
        plot_ave_br.fill_between(x_val, ave_br.a, facecolor='y', alpha=0.5)
        plot_ave_br.set_title('Average bitrate (from mplayer)')
        plot_ave_br.set_xlabel('Frame number')
        plot_ave_br.set_ylabel('bitrate')

        #Plot Bitrate frames
        plot_br = plt.subplot2grid((4, 2), (0, 0), colspan=2, rowspan=1)
        if calc_bitrate.a_max > par.bitrate_target:
            plot_br.plot(x_val, maxrate, 'k-', alpha=0.6)
            plot_br.plot(x_val, targrate, 'm--', alpha=0.5)
        else:
            plot_br.set_ylim([calc_bitrate.a_min, calc_bitrate.a_max])
        if par.frametype_markers & 4: #I-frame markers
            plot_br.plot(x_val, calc_bitrate.i, 'co')
        if par.frametype_markers & 2: #P-frame markers
            plot_br.plot(x_val, calc_bitrate.p, 'go')
        if par.frametype_markers & 1: #B-frame markers
            plot_br.plot(x_val, calc_bitrate.b, 'mo')
        plot_br.plot(x_val, calc_bitrate.a, 'r-')
        plot_br.grid()
        #plot_br.fill_between(x_val, calc_bitrate.a, where=calc_bitrate>=par.bitrate_target,
                            #facecolor='red', interpolate=True, alpha=0.25)
        #plot_br.fill_between(x_val, calc_bitrate.a, where=calc_bitrate<par.bitrate_target,
                            #facecolor='green', alpha=0.2)
        plot_br.set_title('Instant bitrate (calculated from image sizes)')
        plot_br.set_xlabel('Frame number')
        plot_br.set_ylabel('Bit rate (kbps)')
        br_over_pcent = (calc_bitrate.a_max - par.bitrate_target) * 100
        br_over_pcent /= par.bitrate_target
        br_over_num = br_fr_above_maxi*100/frames
        plot_br.text(1.0, 1.01,
            ('Bitrate Max: %d (%d pcent overshoot)\nFrames above max bitrate: %d (%d pcent)' % (calc_bitrate.a_max,
            br_over_pcent, br_fr_above_maxi, br_over_num)),
            horizontalalignment='right', color='black', fontsize=12, alpha=0.8,
            transform=plot_br.transAxes)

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
            #self.fig.canvas.mpl_connect('button_press_event', self.pick_value)
            plt.show()
        print (">>> Finished plotting %s" % par.stat_file)
        return 0

    def pick_value(self, event):
        """
        Handles pick event
        doc: http://matplotlib.org/users/event_handling.html
        """
        try:
            msg = "Clicked on: frame=%5d, value=%5d" % (event.xdata, event.ydata)
            self.plot_text = self.fig.text(0.5, 0.007, msg, fontsize=12,
                                horizontalalignment='center',
                                bbox={'facecolor':'red', 'alpha':1, 'pad':10})
            plt.show()
        except TypeError:
            pass

    def plot_multiple_vid_stats(self, par):
        """
        Plot every scenarios
        """
        #Get every stat files in directory
        if par.out_path is not None:
            out_dir = par.out_path
        else:
            out_dir = path.dirname(path.realpath(__file__))
        files = list_files_in_dir(out_dir, ("stats",))
        print "Found %d file(s) to plot." % len(files)
        errors = 0
        for f in files:
            fullpath = path.join(par.in_path, f)
            par.set_stat_file(fullpath)
            par.set_in_file(fullpath)
            if self.plot_single_vid_stats(par) < 0:
                errors += 1
        return errors

if __name__ == "__main__":
    print "This part is not meant to be called directly"
