#!/usr/bin/env python
# coding: utf-8
"""
Functions used by other parts of the project
"""
from os import path, walk, remove

def list_files_in_dir(root_path, filetypes):
    """
    List files in directory and subdirectory of path and return them as list
    root_path is a string of the path to walk into
    filetypes is a list of the files filetypes (without dot)
    """
    #Do some check on arguments
    if root_path is None or filetypes is None:
        print("root_path or arguments is None, shouldn't happend")
        return -1
    elif not isinstance(root_path, str):
        print("expected a %s, not a %s" % (str, type(root_path)))
        return -1
    elif not path.isdir(root_path):
        print("%s is not a directory" % root_path)
        return -1
    elif not isinstance(filetypes, (list, tuple)):
        print("expected a %s or %s, not a %s" % (list, tuple, type(filetypes)))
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

def true_or_false(arg):
    """
    Converts string into boolean
    """
    #Do some check on arguments
    if not isinstance(arg, str):
        print("expected a %s, not a %s" % (str, type(arg)))
    value = str(arg).upper()
    if value == 'FALSE'[:len(value)]:
        return False
    else:
        return True

if __name__ == "__main__":
    print("This part is not meant to be called directly")

