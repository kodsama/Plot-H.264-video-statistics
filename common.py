#!/usr/bin/env python
# coding: utf-8
"""
Functions used by other parts of the project
"""
from os import path, walk, remove
from glob import glob
from time import ctime

def list_files_in_dir(root_path, filetypes):
    """
    List files in directory and subdirectory of path and return them as list
    root_path is a string of the path to walk into
    filetypes is a list of the files filetypes (without dot)
    """
    #Do some check on arguments
    if (root_path is None or
        filetypes is None or
        not path.isdir(root_path) or
        not isinstance(filetypes, (list, tuple))
        ):
        print "ERROR: Arguments provided don't seem coherent"
        return -1
    #format strings
    filetypes = [i if not i.startswith('.') else i[1:] for i in filetypes]

    total_list = []
    for path_found, subdirs, files in walk(root_path, topdown=True):
        for name in files:
            if path.splitext(name)[1][1:] in filetypes:
                total_list.append(path.join(path_found, name))
    return total_list

def delete_files_in_dir(root_path, filetypes):
    """
    Delete every files with the extension listed in ext from path
    root_path is a string of the path to walk into
    filetypes is a list of the files filetypes (without dot)
    """
    #Get every csv files in directory
    files = list_files_in_dir(root_path, filetypes)
    for f in files:
        fullpath = path.join(root_path, f)
        try:
            remove(fullpath)
        except OSError:
            pass
    return

def newest_file_in_path(root_path, file_reg):
    """
    Returns the path of the newest version of a file in root_path
    The file is searched using the file_reg regular expression
    """
    got_file = None
    for fname in glob(path.join(root_path, file_reg)):
        if got_file is None:
            got_file = path.join(root_path, fname)
        else:
            dup_file = path.join(root_path, fname)
            time_file = ctime(path.getmtime(dup_file))
            time_vstat = ctime(path.getmtime(got_file))
            if time_file > time_vstat:
                #Replace old file by newest
                got_file = path.join(root_path, fname)
    return got_file

def true_or_flase(arg):
    """
    Converts string into boolean
    """
    #Do some check on arguments
    if arg is not str:
        print "ERROR: true_or_flase : unexpected data type"
        return -1
    value = str(arg).upper()
    if value == 'FALSE'[:len(value)]:
        return False
    else:
        return True

if __name__ == "__main__":
    print "This part is not meant to be called directly"

