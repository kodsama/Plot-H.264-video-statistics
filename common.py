#!/usr/bin/env python
# coding: utf-8
"""
Functions used by other parts of the project
"""
from os import path, walk, remove, sep
from sys import path as syspath
import unittest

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
        return -1
    value = str(arg).upper()
    if value == 'FALSE'[:len(value)]:
        return False
    else:
        return True

def loadModules(string_to_search):
    syspath.append(path.join(path.dirname(path.abspath(__file__)), 'plugins'))
    res = {}
    # check subfolders
    lst = list_files_in_dir('plugins', ('py',))
    to_load = []
    print lst
    for plugin in lst:
        filename = path.split(plugin)[1]
        if path.isfile(plugin) and plugin.find(string_to_search) > 0:
            to_load.append(filename[:-3])
    # load the modules
    print to_load
    for load in to_load:
        res[load] = __import__(load, fromlist = ["*"])
    return res

class testCommon(unittest.TestCase):
    """
    Unittest
    """
    def test_list_files_in_dir(self):
        """
        unittest for list_files_in_dir
        """
        #Check success (parent shoudl have python files)
        folder = path.dirname(path.realpath(__file__))
        res = list_files_in_dir(folder, ('py',))
        self.failUnless(isinstance(res, list))
        #Check stupid parameters
        res = list_files_in_dir(10, ('py',))
        self.failIf(isinstance(res, list))
        res = list_files_in_dir(folder, 10)
        self.failIf(isinstance(res, list))
        #Check empty list
        res = list_files_in_dir(folder, ('zodkdufbzj',))
        self.failUnless(isinstance(res, list))

    def test_true_or_false(self):
        """
        unittest for true_or_false
        """
        self.failUnless(true_or_false('True'))
        self.failIf(true_or_false('False'))
        self.failUnless(true_or_false(10) < 0)

if __name__ == "__main__":
    unittest.main()
