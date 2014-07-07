#!/usr/bin/env python
# coding: utf-8
"""
Python script that plots video data from mplayer
"""
from os import path, makedirs
from numpy import array, mean
from matplotlib import pyplot as plt
from matplotlib import mlab as mlab
from matplotlib import cbook as cbook
from common import list_files_in_dir
from params import VideoParameters, FolderOfVideos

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
        qp_ave = 0
        qp = []
        size = []
        time = []
        mplay_br = []
        ave_br = []
        fr_type = []

        #Set graph margins
        qp_min = 51
        qp_max = 0
        size_min = 99999999
        size_max = 0
        mplay_bitrate_min = 99999999
        mplay_bitrate_max = 0
        ave_bitrate_min = 99999999
        ave_bitrate_max = 0
        br_fr_above_maxi = 0
        mplay_fr_above_maxi = 0
        ave_fr_above_maxi = 0

        for line in csv:
            try:
                #QP
                current_qp = int(line[qp_value])
                if (current_qp > 1 and current_qp < 51):
                    qp.append(current_qp)
                    if current_qp < qp_min:
                        qp_min = current_qp
                    if current_qp > qp_max:
                        qp_max = current_qp
                else:
                    print "QP isn't sane, skipping frame"
                    break
                #Frame size
                current_size = int(line[frame_size])
                size.append(current_size)
                if current_size < size_min:
                    size_min = current_size
                if current_size > size_max:
                    size_max = current_size
                #Time
                time.append(float(line[frame_time]))
                #Mplayer bitrate
                current_mplay_br = float(line[mplay_bitrate][:-7])
                mplay_br.append(current_mplay_br)
                if current_mplay_br < mplay_bitrate_min:
                    mplay_bitrate_min = current_mplay_br
                if current_mplay_br > mplay_bitrate_max:
                    mplay_bitrate_max = current_mplay_br
                if current_mplay_br > par.bitrate_target:
                    mplay_fr_above_maxi += 1
                #Average bitrate
                current_ave_br = float(line[ave_bitrate][:-7])
                ave_br.append(current_ave_br)
                if current_ave_br < ave_bitrate_min:
                    ave_bitrate_min = current_ave_br
                if current_ave_br > ave_bitrate_max:
                    ave_bitrate_max = current_ave_br
                if current_ave_br > par.bitrate_target:
                    ave_fr_above_maxi += 1
                #Frame type
                if line[frame_type] == 'I':
                    fr_type.append(1)
                elif line[frame_type] == 'P':
                    fr_type.append(0)
                else:   #Unexpected
                    fr_type.append(-1)

                qp_ave += int(line[qp_value])
                frames += 1

            except AttributeError:
                print "WARNING: Unexpected data after frame %d" % frames
                if frames == 0:
                    return -1
                break
        qp_ave /= frames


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
        instant_bitrate = [0 for fr in x_val]
        br_max = 0
        br_min = 99999999

        goback = 0
        for fr in x_val[:-1]:
            if goback < par.framerate:
                if fr >= par.framerate:
                    goback = par.framerate
                elif fr < par.framerate:
                    goback = fr
            if goback <= 1:
                continue
            else:
                for prev in range (0, goback):
                    instant_bitrate[fr] += size[fr-prev]
                instant_bitrate[fr] *= goback*8
                instant_bitrate[fr] /= goback*1024
                if instant_bitrate[fr] > par.bitrate_target:
                    br_fr_above_maxi += 1
                if instant_bitrate[fr] > br_max:
                    br_max = instant_bitrate[fr]
                elif instant_bitrate[fr] < br_min:
                    br_min = instant_bitrate[fr]

        instant_bitrate = array(instant_bitrate)
        br_over_pcent = (br_max - par.bitrate_target)*100/par.bitrate_target
        br_over_num = br_fr_above_maxi*100/frames
        mplay_over_pcent = (mplay_bitrate_max - par.bitrate_target)*100/par.bitrate_target
        mplay_over_num = mplay_fr_above_maxi*100/frames
        ave_over_pcent = (ave_bitrate_max - par.bitrate_target)*100/par.bitrate_target
        ave_over_num = ave_fr_above_maxi*100/frames
        #
        #Plot graphs
        #
        self.fig = plt.figure(figsize=(20.0, 16.0))
        self.fig.suptitle(test_str)

        #Plot QP values
        plot_qp = plt.subplot2grid((4, 2), (3, 1))
        plot_qp.plot(x_val, qp, 'm-')
        plot_qp.grid()
        plot_qp.set_ylim([qp_min-1, qp_max+1])
        plot_qp.set_title('QP values')
        plot_qp.set_xlabel('Frame number')
        plot_qp.set_ylabel('QP value')
        ymin, ymax = plot_qp.get_ylim()
        plot_qp.text(1.0, 1.01, 'QP average: %d' % (qp_ave),
            horizontalalignment='right', color='black', fontsize=12, alpha=0.8,
            transform=plot_qp.transAxes)

        #Plot mplayer provided bitrate
        plot_mplay_br = plt.subplot2grid((4, 2), (1, 0), colspan=2, rowspan=1)
        if mplay_bitrate_max > par.bitrate_target:
            plot_mplay_br.plot(x_val, maxrate, 'k-', alpha=0.6)
            plot_mplay_br.plot(x_val, targrate, 'm--', alpha=0.5)
        else:
            plot_mplay_br.set_ylim([mplay_bitrate_min, mplay_bitrate_max])
        plot_mplay_br.plot(x_val, mplay_br, 'r-')
        plot_mplay_br.grid()
        #plot_mplay_br.fill_between(x_val, mplay_br, where=mplay_br>=par.bitrate_target,
                                #facecolor='red', interpolate=True, alpha=0.25)
        #plot_mplay_br.fill_between(x_val, mplay_br, where=mplay_br<par.bitrate_target,
                                #facecolor='green', alpha=0.2)
        ymin, ymax = plot_mplay_br.get_ylim()
        plot_mplay_br.set_title('Instant bitrate (from mplayer)')
        plot_mplay_br.set_xlabel('Frame number')
        plot_mplay_br.set_ylabel('Bit rate (kbps)')
        plot_mplay_br.text(1.0, 1.01,
            ('Bitrate Max: %d (%d pcent overshoot)\nFrames above max bitrate: %d (%d pcent)' % (mplay_bitrate_max, mplay_over_pcent, mplay_fr_above_maxi, mplay_over_num)),
            horizontalalignment='right', color='black', fontsize=12, alpha=0.8,
            transform=plot_mplay_br.transAxes)

        #Plot Size
        plot_size = plt.subplot2grid((4, 2), (3, 0))
        #plot_size.set_ylim([size_min, size_max])
        plot_size.plot(x_val, size, 'b-')
        plot_size.grid()
        plot_size.fill_between(x_val, size, facecolor='b', alpha=0.5)
        plot_size.set_title('Size of frames')
        plot_size.set_xlabel('Frame number')
        plot_size.set_ylabel('Size')

        #Plot Mplayer average bitrate
        plot_ave_br = plt.subplot2grid((4, 2), (2, 0), colspan=2, rowspan=1)
        high_val = mean(ave_br) + 0.25 * mean(ave_br)
        if high_val > ave_bitrate_max:
            high_val = ave_bitrate_max
        plot_ave_br.plot(x_val, maxrate, 'k-', alpha=0.6)
        plot_ave_br.plot(x_val, targrate, 'm--', alpha=0.5)
        if ave_bitrate_max < par.bitrate_target:
            high_val = ave_bitrate_max
        plot_ave_br.set_ylim([ave_bitrate_min, high_val])
        plot_ave_br.plot(x_val, ave_br, 'y-')
        plot_ave_br.grid()
        plot_ave_br.fill_between(x_val, ave_br, facecolor='y', alpha=0.5)
        plot_ave_br.set_title('Average bitrate (from mplayer)')
        plot_ave_br.set_xlabel('Frame number')
        plot_ave_br.set_ylabel('bitrate')

        #Plot Bitrate frames
        plot_br = plt.subplot2grid((4, 2), (0, 0), colspan=2, rowspan=1)
        if br_max > par.bitrate_target:
            plot_br.plot(x_val, maxrate, 'k-', alpha=0.6)
            plot_br.plot(x_val, targrate, 'm--', alpha=0.5)
        else:
            plot_br.set_ylim([br_min, br_max])
        plot_br.plot(x_val, instant_bitrate, 'r-')
        plot_br.grid()
        #plot_br.fill_between(x_val, instant_bitrate, where=instant_bitrate>=par.bitrate_target,
                            #facecolor='red', interpolate=True, alpha=0.25)
        #plot_br.fill_between(x_val, instant_bitrate, where=instant_bitrate<par.bitrate_target,
                            #facecolor='green', alpha=0.2)
        ymin, ymax = plot_br.get_ylim()
        plot_br.set_title('Instant bitrate (calculated from image sizes)')
        plot_br.set_xlabel('Frame number')
        plot_br.set_ylabel('Bit rate (kbps)')
        br_over_pcent = (br_max - par.bitrate_target)*100/par.bitrate_target
        br_over_num = br_fr_above_maxi*100/frames
        plot_br.text(1.0, 1.01,
            ('Bitrate Max: %d (%d pcent overshoot)\nFrames above max bitrate: %d (%d pcent)' % (br_max, br_over_pcent, br_fr_above_maxi, br_over_num)),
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
            self.fig.canvas.mpl_connect('button_press_event', self.pick_value)
            plt.show()
        print (">>> Finished plotting %s" % par.stat_file)
        return 0

    def pick_value(self, event):
        """
        Handles pick event
        doc: http://matplotlib.org/users/event_handling.html
        """
        try:
            msg = "Clicked on: frame=%5d, value=%5d" %(event.xdata, event.ydata)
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