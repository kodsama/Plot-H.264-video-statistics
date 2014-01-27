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

#------------------------------------------------------------------------------
# plot_vid_data
#------------------------------------------------------------------------------
def plot_vid_data(in_file, out_path, display, save):
    """
    Plot a single video data
    """
    return 0
    #
    #Check parameters
    #
    if in_file is None:
        print "in_file must be provided ! Stopping..."
        return -1
    elif in_file is False:
        print "in_file shouldn't be false ! Stopping..."
        return -1
    if out_path is None:
        print "out_path must be provided ! Stopping..."
        return -1
    elif out_path is False:
        print "out_path shouldn't be false ! Stopping..."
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
    if not os.path.exists(out_path):
        os.makedirs(out_path)

    print (">>>>> Processing %s" % in_file)
    try:
        csv = mlab.csv2rec(in_file, comments='*', delimiter='\t')
    except IndexError:
        print "File seems empty ! Stopping..."
        return -1
    if csv is None:
        print "Error when opening file ! Stopping..."
        return -1
    #
    #Separate frames data
    #
    skip_tot = 0
    skip_ave = 0
    qp_ave = 0
    frames = 0
    frames_tot = 0
    skip = []
    size = []
    qp = []
    mad = []
    for fr in csv:
        try:
            if fr[0].isdigit():
                #Value is from a frame
                if (fr[3] > 1 and fr[3] < 51):
                    #QP seem sane
                    qp.append(int(fr[3]))
                    try:        #Avoid first value error
                        if (fr[5] < 50 * mad[-1]) and (fr[5] > 0):
                            #MAD seem sane
                            mad.append(int(fr[5]))
                        elif mad[-1] > 0:
                            mad.append(mad[-1])
                        else:
                            mad.append(0)
                    except:
                        mad.append(fr[5])
                    try:        #Avoid first value error
                        if (fr[2] < 1000 * size[-1]) and (fr[2] > 100):
                            #Size seem sane
                            size.append(int(fr[2]))
                        elif size[-1] > 100:
                            size.append(size[-1])
                        else:
                            size.append(0)
                    except:
                        size.append(fr[2])
                    skip.append(int(fr[0]))
                    skip_tot += int(fr[0])
                    qp_ave += int(fr[3])
                    frames += 1
                    frames_tot += 1 + int(fr[0])
            else:
                #end of frames in file
                break
        except AttributeError:
            print "WARNING: Unexpected data after frame %d" % frames
            if frames == 0:
                return -1
            break
    qp_ave /= frames
    skip_ave = skip_tot*100 / frames_tot
    frames_above_max = 0

    #
    #Get test options from filename
    #
    filename = os.path.splitext(os.path.basename(in_file))[0]
    filename = filename.split(opts_separator) #Split filename in a list
    test = []
    for c in filename:
        test.append(c.split(":"))


    #
    #Create picture title and bitrate
    #
    framerate = "-1"
    qpmax = 40
    qpmin = 14
    skipmax = 3
    qpmin_table = [14, 14, 15, 15, 16, 16, 17, 17, 18, 18,
                   19, 19, 20, 20, 21, 21, 21, 22, 22, 23,
                   23, 24, 24, 25, 25, 26, 26, 27, 27, 28,
                   28, 28, 28, 28, 29, 29, 29, 29, 30, 30,
                   30, 30, 31, 31, 31, 31, 31, 32, 32, 32,
                   32, 33, 33, 33, 33, 34, 34, 34, 34, 34,
                   35, 35, 35, 35, 36, 36, 36, 36, 37, 37,
                   37, 37, 38, 38, 38, 38, 38, 39, 39, 39,
                   39, 40, 40, 40, 40, 41, 41, 41, 41, 41,
                   42, 42, 42, 42, 43, 43, 43, 43, 44, 44,
                   44]

    #Generate title
    test_str = "Video: %s (%s)" % (test[0][0], test[1][0])
    if test[2][0] != '-1':
        test_str += "                     maximum bitrate:%s" % test[2][0]
    if test[3][1] != '-1':
        test_str += "                     gop:%s" % test[3][1]
    if test[4][1] != '-1':
        test_str += "                     priority:%s" % test[4][1]
        if test[4][1] == 'framerate':
            qpmax = 42
            skipmax = 1
        elif test[4][1] == 'quality':
            qpmax = 38
            skipmax = 8
    if test[5][1] != "-1":
        test_str += "                     framerate:%s" % test[5][1]
        framerate = test[5][1]
    if test[6][1] != '-1':
        test_str += "                     compression:%s" % test[6][1]
        qpmin = qpmin_table[int(test[6][1])]
    if test[7][1] != 'None':
        test_str += "                     h264 profile:%s" % test[7][1]

    x_val = range(1, len(skip) + 1)
    if framerate == "-1":
        test_str += "\nBitrate based on 30fps video, may not be accurate"
    #
    #Create bitrate data
    #
    if test[2][0] == "vbr":
        maxi = 50000
    else:
        maxi = int(test[2][0][:-4])
    targ = maxi*0.95
    maxrate = [maxi for fr in x_val]
    targrate = [targ for fr in x_val]
    bitrate = [0 for fr in x_val]
    framerate = int(framerate)
    br_max = 0
    br_min = maxi
    if framerate < 0 :
        print ("WARNING: No framerate provided, bitrate is based on "
            + "30fps and may not be accurate")
        framerate = 30
    goback = 0
    for fr in x_val[:-1]:
        skipped = 0
        if goback < framerate:
            if fr >= framerate:
                goback = framerate
            elif fr < framerate:
                goback = fr
        if goback <= 1:
            continue
        else:
            for prev in range (0, goback):
                bitrate[fr] += size[fr-prev]
                skipped += skip[fr-prev]
            bitrate[fr] *= goback
            bitrate[fr] /= ((goback + skipped)*1024)
            if bitrate[fr] > maxi:
                frames_above_max += 1
            if bitrate[fr] > br_max:
                br_max = bitrate[fr]
            elif bitrate[fr] < br_min:
                br_min = bitrate[fr]

    bitrate = numpy.array(bitrate)
    skip = numpy.array(skip)
    #
    #Plot graphs
    #
    fig = plt.figure(figsize=(20.0, 16.0))
    fig.suptitle(test_str)

    #Plot QP values
    plot_qp = plt.subplot2grid((4, 2), (2, 0), colspan=2, rowspan=1)
    plot_qp.plot(x_val, qp, 'm-')
    plot_qp.set_ylim([qpmin-1, qpmax+1])
    plot_qp.set_title('QP values')
    plot_qp.set_xlabel('Frame number')
    plot_qp.set_ylabel('QP value')
    ymin, ymax = plot_qp.get_ylim()
    plot_qp.text(1.0, 1.01, 'QP average: %d' % (qp_ave),
        horizontalalignment='right', color='black', fontsize=12, alpha=0.8,
        transform=plot_qp.transAxes)

    #Plot skipped frames
    plot_skip = plt.subplot2grid((4, 2), (1, 0), colspan=2, rowspan=1)
    #plot_skip.hist(skip, bins=50, normed=1, histtype='stepfilled')
    plot_skip.plot(x_val, skip, 'k-')
    plot_skip.fill_between(x_val, skip, facecolor='black', interpolate=True,
        alpha=0.25)
    plot_skip.set_ylim([0, skipmax+1])
    plot_skip.set_title('Skipped frames')
    plot_skip.set_xlabel('Frame number')
    plot_skip.set_ylabel('Skipped frames')
    #ymin, ymax = plot_skip.get_ylim()
    plot_skip.text(1.0, 1.01,
        ('Number of skipped frames: %d\nskipped average:%d pcent'
        % (skip_tot, skip_ave)),
        horizontalalignment='right', color='black', fontsize=12, alpha=0.8,
        transform=plot_skip.transAxes)

    #Plot Size
    plot_size = plt.subplot2grid((4, 2), (3, 0))
    #sizeLog = [math.log(i) for i in size ]
    #plot_size.semilogy(x_val, sizeLog, 'b-')
    #Replace first value (always big) for display (still counted in bitrate)
    size[0] = size [1]
    plot_size.plot(x_val, size, 'b-')
    plot_size.fill_between(x_val, size, facecolor='b', alpha=0.5)
    plot_size.set_title('Size of frames')
    plot_size.set_xlabel('Frame number')
    plot_size.set_ylabel('Size')

    #Plot MAD values
    plot_mad = plt.subplot2grid((4, 2), (3, 1))
    plot_mad.plot(x_val, mad, 'y-')
    plot_mad.fill_between(x_val, mad, facecolor='y', alpha=0.5)
    plot_mad.set_title('MAD values')
    plot_mad.set_xlabel('Frame number')
    plot_mad.set_ylabel('MAD value')

    #Plot Bitrate frames
    plot_br = plt.subplot2grid((4, 2), (0, 0), colspan=2, rowspan=1)
    plot_br.plot(x_val, maxrate, 'k-', alpha=0.6)
    plot_br.plot(x_val, targrate, 'm--', alpha=0.5)
    plot_br.plot(x_val, bitrate, 'r-')
    plot_br.fill_between(x_val, bitrate, where=bitrate>=maxi, facecolor='red',
        interpolate=True, alpha=0.25)
    plot_br.fill_between(x_val, bitrate, where=bitrate<maxi, facecolor='green',
        alpha=0.2)
    plot_br.fill_between(x_val, maxi/4, where=skip>0, facecolor='black', alpha=0.2)
    ymin, ymax = plot_br.get_ylim()
    plot_br.set_title('Bitrate and maximum rate')
    plot_br.set_xlabel('Frame number')
    plot_br.set_ylabel('Bit rate (kbps)')
    over_pcent = (br_max - maxi)*100/maxi
    over_num = frames_above_max*100/frames
    plot_br.text(1.0, 1.01,
        ('Bitrate Max: %d (%d pcent overshoot)\nFrames above max bitrate: %d (%d pcent)' % (br_max, over_pcent, frames_above_max, over_num)),
        horizontalalignment='right', color='black', fontsize=12, alpha=0.8,
        transform=plot_br.transAxes)

    fig.tight_layout()
    fig.subplots_adjust(top=0.94)

    #
    #Save to png (after resize)
    #
    if out_path[-1:] is not "/":
        out_path = "%s/" % out_path
    if save:
        save_file = (out_path + os.path.splitext(os.path.basename(in_file))[0]
            + ".png")
        plt.savefig(save_file, format='png', dpi=100, bbox_inches='tight')

    #fig1 = plt.figure(figsize=(20.0, 16.0))
    ##Plot QP values histogram
    #plt.subplot2grid((1, 2), (1, 0))
    #plt.hist(qp, bins=50, normed=0, histtype='stepfilled')
    ##plt.xlabel('Frame number')
    #plt.ylabel('QP')

    ##Plot skipped frames histogram
    #plt.subplot2grid((1, 2), (1, 1))
    #plt.hist(skip, bins=50, normed=0, histtype='stepfilled')
    #plt.xlabel('Frame number')
    #plt.ylabel('Skipped frames in a row')

    #
    #Display
    #
    if display:
        plt.show()
    print (">>>>> Finished %s" % in_file)
    return 0

#------------------------------------------------------------------------------
# plot_multiple_vid_data
#------------------------------------------------------------------------------
def plot_multiple_vid_data(*options):
    """
    Plot every scenarios
    """
    opt = options[0]
    if (
        opt.has_key('out_path') and
        opt.has_key('in_path') and
        opt.has_key('display') and
        opt.has_key('save')
    ):
        print "All arguments are present"
    else:
        print "Missing arguments ! Stopping..."
        return -1

    #Get every csv files in directory
    files = list_files_in_dir(opt['in_path'], ("csv",))
    print files

    #for f in files:
        #fullpath = os.path.join(opt['in_path'], f)
        #plot_vid_data(fullpath, opt['out_path'], opt['display'], opt['save'])
    return 0

#------------------------------------------------------------------------------
# main
#------------------------------------------------------------------------------
if __name__ == '__main__':

    args = {}
    parser = argparse.ArgumentParser(description='Automated ploting using feeded video',
        formatter_class = lambda prog: argparse.HelpFormatter(prog,max_help_position = 30))
    #I/O options
    parser.add_argument('-i', '--input-path', type=str, required=True,
        dest='in_path', default='none', metavar='',
        help='input directory with .csv files to plot (default: % (default)s)')
    parser.add_argument('-o', '--output-path', type=str, required=True,
        dest='out_path', default=os.path.dirname(os.path.realpath(__file__)),
        metavar='', help='output files path (default: % (default)s)')
    parser.add_argument('-d', '--display', action='store_true', required=False,
        dest='display', default=False,
        help='display graphs or not (default: % (default)s)')
    parser.add_argument('-s', '--save', action='store_true', required=False,
        dest='save', default=False,
        help='save graphs to output directory or not (default: % (default)s)')
    args.update(vars(parser.parse_args())) #Args to dictionnary

    if args['out_path'][-1:] is not "/":
        args['out_path'] = "%s/" % (args['out_path'])

    #Start test scenario
    if os.path.isfile(args['in_path']):
        plot_vid_data(args['in_path'],
                     args['out_path'],
                     args['display'],
                     args['save'])
    else:
        if args['in_path'][-1:] is not "/":
            args['in_path'] = "%s/" % (args['in_path'])
        if os.path.exists(args['in_path']):
            plot_multiple_vid_data(args)
        else:
            print "The input directory doesn't exist !"
