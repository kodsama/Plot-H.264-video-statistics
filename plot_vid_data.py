#!/usr/bin/env python
# coding: utf-8
"""
Python script that plots video data from mplayer
"""
import os
import argparse
import numpy
import matplotlib.pyplot as plt
import matplotlib.mlab as mlab
import matplotlib.cbook as cbook
from general_functions import list_files_in_dir

opts_separator = '|'
global fig
global plot_text

#------------------------------------------------------------------------------
# plot_vid_data
#------------------------------------------------------------------------------
def plot_vid_data(in_file, out_path, framerate, display, save):
    """
    Plot a single video data
    """
    global fig
    #
    #Check parameters
    #
    if in_file is None:
        print "in_file must be provided ! Stopping..."
        return -1
    if out_path is None:
        print "out_path must be provided ! Stopping..."
        return -1
    if framerate is None:
        print "framerate must be provided ! Stopping..."
        return -1
    if display is None:
        print "display must be provided ! Stopping..."
        return -1
    if save is None:
        print "save must be provided ! Stopping..."
        return -1
    if not os.path.isfile(in_file):
        print "Missing file ! Stopping..."
        return -1
    if not isinstance(framerate, int) or framerate < 1 or framerate > 120:
        print "framerate seems not coherent ! Stopping..."
        return -1
    if save and not os.path.exists(out_path):
        os.makedirs(out_path)

    print (">>> Starting plot of %s" % in_file)
    try:
        csv = mlab.csv2rec(in_file, comments='*', delimiter=' ')
    except IndexError:
        print "File seems empty ! Stopping..."
        return -1
    if csv is None:
        print "Error when opening file ! Stopping..."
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

    #Set calculation parameters
    maxi = 50000.0
    gop = 30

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
            if current_mplay_br > maxi:
                mplay_fr_above_maxi += 1
            #Average bitrate
            current_ave_br = float(line[ave_bitrate][:-7])
            ave_br.append(current_ave_br)
            if current_ave_br < ave_bitrate_min:
                ave_bitrate_min = current_ave_br
            if current_ave_br > ave_bitrate_max:
                ave_bitrate_max = current_ave_br
            if current_ave_br > maxi:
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


    filename = os.path.splitext(os.path.basename(in_file))[0]
    #
    #Create picture title and bitrate
    #
    test_str = []
    test_str.append("Video: %s" % filename)
    test_str.append("                     maximum bitrate:%s" % maxi)
    test_str.append("                     gop:%s" % gop)
    test_str.append("                     framerate:%s" % framerate)
    test_str = ''.join(test_str)

    #
    #Create instant bitrate data
    #
    x_val = range(1, frames)
    targ = maxi*0.95
    maxrate = [maxi for fr in x_val]
    targrate = [targ for fr in x_val]
    instant_bitrate = [0 for fr in x_val]
    br_max = 0
    br_min = 99999999

    goback = 0
    for fr in x_val[:-1]:
        if goback < framerate:
            if fr >= framerate:
                goback = framerate
            elif fr < framerate:
                goback = fr
        if goback <= 1:
            continue
        else:
            for prev in range (0, goback):
                instant_bitrate[fr] += size[fr-prev]
            instant_bitrate[fr] *= goback*8
            instant_bitrate[fr] /= goback*1024
            if instant_bitrate[fr] > maxi:
                br_fr_above_maxi += 1
            if instant_bitrate[fr] > br_max:
                br_max = instant_bitrate[fr]
            elif instant_bitrate[fr] < br_min:
                br_min = instant_bitrate[fr]

    instant_bitrate = numpy.array(instant_bitrate)
    br_over_pcent = (br_max - maxi)*100/maxi
    br_over_num = br_fr_above_maxi*100/frames
    mplay_over_pcent = (mplay_bitrate_max - maxi)*100/maxi
    mplay_over_num = mplay_fr_above_maxi*100/frames
    ave_over_pcent = (ave_bitrate_max - maxi)*100/maxi
    ave_over_num = ave_fr_above_maxi*100/frames
    #
    #Plot graphs
    #
    fig = plt.figure(figsize=(20.0, 16.0))
    fig.suptitle(test_str)

    #Plot QP values
    plot_qp = plt.subplot2grid((4, 2), (3, 1))
    plot_qp.plot(x_val, qp, 'm-')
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
    if mplay_bitrate_max > targ:
        plot_mplay_br.plot(x_val, maxrate, 'k-', alpha=0.6)
        plot_mplay_br.plot(x_val, targrate, 'm--', alpha=0.5)
    else:
        plot_mplay_br.set_ylim([mplay_bitrate_min, mplay_bitrate_max])
    plot_mplay_br.plot(x_val, mplay_br, 'r-')
    #plot_mplay_br.fill_between(x_val, mplay_br, where=mplay_br>=maxi,
                               #facecolor='red', interpolate=True, alpha=0.25)
    #plot_mplay_br.fill_between(x_val, mplay_br, where=mplay_br<maxi,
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
    plot_size.fill_between(x_val, size, facecolor='b', alpha=0.5)
    plot_size.set_title('Size of frames')
    plot_size.set_xlabel('Frame number')
    plot_size.set_ylabel('Size')

    #Plot Mplayer average bitrate
    plot_ave_br = plt.subplot2grid((4, 2), (2, 0), colspan=2, rowspan=1)
    if ave_bitrate_max > targ:
        plot_mplay_br.plot(x_val, maxrate, 'k-', alpha=0.6)
        plot_mplay_br.plot(x_val, targrate, 'm--', alpha=0.5)
    #else:
        #plot_ave_br.set_ylim([ave_bitrate_min, ave_bitrate_max])
    plot_ave_br.plot(x_val, ave_br, 'y-')
    plot_ave_br.fill_between(x_val, ave_br, facecolor='y', alpha=0.5)
    plot_ave_br.set_title('Average bitrate (from mplayer)')
    plot_ave_br.set_xlabel('Frame number')
    plot_ave_br.set_ylabel('bitrate')

    #Plot Bitrate frames
    plot_br = plt.subplot2grid((4, 2), (0, 0), colspan=2, rowspan=1)
    if br_max > targ:
        plot_mplay_br.plot(x_val, maxrate, 'k-', alpha=0.6)
        plot_mplay_br.plot(x_val, targrate, 'm--', alpha=0.5)
    else:
        plot_br.set_ylim([br_min, br_max])
    plot_br.plot(x_val, instant_bitrate, 'r-')
    #plot_br.fill_between(x_val, instant_bitrate, where=instant_bitrate>=maxi,
                         #facecolor='red', interpolate=True, alpha=0.25)
    #plot_br.fill_between(x_val, instant_bitrate, where=instant_bitrate<maxi,
                         #facecolor='green', alpha=0.2)
    ymin, ymax = plot_br.get_ylim()
    plot_br.set_title('Instant bitrate (calculated from image sizes)')
    plot_br.set_xlabel('Frame number')
    plot_br.set_ylabel('Bit rate (kbps)')
    br_over_pcent = (br_max - maxi)*100/maxi
    br_over_num = br_fr_above_maxi*100/frames
    plot_br.text(1.0, 1.01,
        ('Bitrate Max: %d (%d pcent overshoot)\nFrames above max bitrate: %d (%d pcent)' % (br_max, br_over_pcent, br_fr_above_maxi, br_over_num)),
        horizontalalignment='right', color='black', fontsize=12, alpha=0.8,
        transform=plot_br.transAxes)

    fig.tight_layout()
    fig.subplots_adjust(top=0.94)

    #
    #Save to png (after resize)
    #
    if save:
        if out_path[-1:] is not "/":
            out_path = "%s/" % out_path
        save_file = (out_path + os.path.splitext(os.path.basename(in_file))[0]
            + ".png")
        plt.savefig(save_file, format='png', dpi=100, bbox_inches='tight')

    #
    #Display
    #
    if display:
        fig.canvas.mpl_connect('button_press_event', pick_value)
        plt.show()
    print (">>> Finished plotting %s" % in_file)
    return 0

#------------------------------------------------------------------------------
# pick_value
# doc: http://matplotlib.org/users/event_handling.html
#------------------------------------------------------------------------------
def pick_value(event):
    global plot_text

    msg = "Clicked on: frame=%5d, value=%5d" %(event.xdata, event.ydata)
    plot_text = fig.text(0.5, 0.007, msg, fontsize=12,
                         horizontalalignment='center',
                         bbox={'facecolor':'red', 'alpha':1, 'pad':10})
    plt.show()
    print msg

#------------------------------------------------------------------------------
# plot_multiple_vid_data
#------------------------------------------------------------------------------
def plot_multiple_vid_data(in_path, out_path, framerate, display, save):
    """
    Plot every scenarios
    """
    #
    #Check parameters
    #
    if in_path is None:
        print "in_file must be provided ! Stopping..."
        return -1
    if out_path is None:
        print "out_path must be provided ! Stopping..."
        return -1
    if framerate is None:
        print "framerate must be provided ! Stopping..."
        return -1
    if display is None:
        print "display must be provided ! Stopping..."
        return -1
    if save is None:
        print "save must be provided ! Stopping..."
        return -1
    if save and not os.path.isdir(in_path):
        print "Missing path ! Stopping..."
        return -1
    if not isinstance(framerate, int) or framerate < 1 or framerate > 240:
        print "framerate seems not coherent ! Stopping..."
        return -1


    #Get every csv files in directory
    files = list_files_in_dir(in_path, ("log",))
    print files
    for f in files:
        fullpath = os.path.join(in_path, f)
        if plot_vid_data(fullpath, out_path, framerate, display, save) < 0:
            return -1

    return 0

#------------------------------------------------------------------------------
# main
#------------------------------------------------------------------------------
def main ():
    """
    Main function, call for command line
    """
    parser = argparse.ArgumentParser(description='Automated ploting using feeded video',
        formatter_class = lambda prog: argparse.HelpFormatter(prog,max_help_position = 30))
    #I/O options
    parser.add_argument('-i', '--input-path', type=str, required=True,
        dest='in_path', default=None, metavar='',
        help='input directory with .csv files to plot (default: % (default)s)')
    parser.add_argument('-o', '--output-path', type=str, required=False,
        dest='out_path', default=None,
        metavar='', help='output files path (default: % (default)s)')
    parser.add_argument('-f', '--fps', dest='framerate',
                        type=int, required=False,
                        default=25, help='framerate of the input video')
    parser.add_argument('-d', '--display', action='store_true', required=False,
        dest='display', default=False,
        help='display graphs or not (default: % (default)s)')
    parser.add_argument('-s', '--save', action='store_true', required=False,
        dest='save', default=False,
        help='save graphs to output directory or not (default: % (default)s)')

    args = vars(parser.parse_args())

    #Check arguments
    if args['out_path'][-1:] is not "/":
        args['out_path'] = "%s/" % (args['out_path'])
    if !args['display'] and !args['save']:
        print "You must at least choose one option"
        return -1
    if args['save'] and args['out_path'] == None:
        print "Please specify a output path"
        return -1

    #Start test scenario
    if os.path.isfile(args['in_path']):
        plot_vid_data(args['in_path'],
                     args['out_path'],
                     args['framerate'],
                     args['display'],
                     args['save'])
    elif os.path.isdir(args['in_path']):
        if args['in_path'][-1:] is not "/":
            args['in_path'] = "%s/" % (args['in_path'])
        plot_multiple_vid_data(args['in_path'],
                               args['out_path'],
                               args['framerate'],
                               args['display'],
                               args['save'])
    else:
        print "The input directory/file doesn't exist !"


if __name__ == '__main__':
    main()