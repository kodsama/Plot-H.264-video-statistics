#!/usr/bin/env python
# coding: utf-8
"""
Handles loading of specified plugins
"""
from os import path, walk, remove
from re import search
import unittest
import inject

#Contains the list of modules to load
PLUGINS_NAME = {}
#Check if the minimal conditions are present
GOOD_TO_GO = False
#Key so search for that is valid
PLUGIN_TYPES = '(get|parse|plot|algo)'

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

def plugins_binding(binder):
    """
    Inject binder configuration function
    """
    for key, plug in PLUGINS_NAME.items():
        if not isinstance(key, str) or not isinstance(plug, str):
            print("plugins_binding:%s is not %s or" % (type(key), str))
            print("                %s is not %s" % (type(plug), str))
            continue
        binder.bind(key, __import__(plug, fromlist=["*"]))
    return 0

def load_from_dict(plugin_dict, plugins_path="plugins"):
    """
    Loads plugins from a dictionnary.
    The key is the plugin type, value is the string to search
    For success, at least get, parse and plot must be loaded
    """
    global PLUGINS_NAME
    if not isinstance(plugin_dict, dict):
        print("load_from_dict:%s is not %s" % (type(plugin_dict), dict))
        return -1
    if not isinstance(plugins_path, str):
        print("load_from_dict:%s is not %s" % (type(plugins_path), str))
        return -1
    #Go through plugins to load
    plugins_loaded = 0
    for key, value in plugin_dict.items():
        if search(PLUGIN_TYPES, key) is not None:
            regex = ''.join([i for i in key if not i.isdigit()])
            regex = "%s.*%s" % (regex, str(value))
            plg = search_plugin(regex, plugins_path=plugins_path)
            if isinstance(plg, str):
                if not key in PLUGINS_NAME:
                    PLUGINS_NAME[key] = plg
                    plugins_loaded += 1
                else:
                    print("\'%s\' already is \'%s\'" % key, PLUGINS_NAME[key])
            else:
                print("plugin regex:%s not found in %s" %(regex, plugins_path))

    #Check that we loaded everything (or at list the needed ones)
    check_good_to_go()
    if not GOOD_TO_GO:
        print("load_from_dict: Missing plugin to go further")
        return -1
    elif plugins_loaded < len(plugin_dict):
        print("load_from_dict: Could not load some plugins")
        print("load_from_dict: get, parse, plot loaded, continue anyway")
    #Create shared injector and linked plugins
    inject.configure(plugins_binding)
    return 0

def check_good_to_go():
    """
    Check that we loaded at least the get, parse and plot plugin
    Return True if so, False otherwise (write this to variable too)
    """
    global GOOD_TO_GO
    if (not 'get' in PLUGINS_NAME or
        not 'parse' in PLUGINS_NAME or
        not 'plot' in PLUGINS_NAME):
        GOOD_TO_GO = False
    else:
        GOOD_TO_GO = True
    return GOOD_TO_GO

def search_plugin(plugin_regex, plugins_path="plugins"):
    """
    Load a plugin by its name, if more than one is found, returns None
    """
    res = None
    if not isinstance(plugin_regex, str):
        print("search_plugin:%s is not %s" % (type(plugin_regex), str))
        return res
    if not isinstance(plugins_path, str):
        print("search_plugin:%s is not %s" % (type(plugins_path), str))
        return res
    folder = path.join(path.dirname(path.abspath(__file__)), plugins_path)
    # check subfolders
    lst = list_files_in_dir(folder, ('py',))
    to_load = []
    for plugin in lst:
        filename = path.split(plugin)[1]
        if search(plugin_regex, filename) is not None:
            relative_path = "%s.%s" % (plugins_path, filename[:-3])
            to_load.append(relative_path)
    # Return the module if single
    if len(to_load) == 1:
        res = str(to_load[0])
    else:
        print("to_load: want to add %d plugins..." % len(to_load))
    return res


class TestPlugin(unittest.TestCase):
    """
    Unittest
    """
    def test_check_good_to_go(self):
        """
        unittest for check_good_to_go
        """
        global PLUGINS_NAME
        #Missing parameters
        filename = path.splitext(path.basename(__file__))[0]
        PLUGINS_NAME = {}
        PLUGINS_NAME['get'] = filename
        PLUGINS_NAME['parse'] = filename
        self.failIf(check_good_to_go() or GOOD_TO_GO)
        PLUGINS_NAME['nothing'] = filename
        self.failIf(check_good_to_go() or GOOD_TO_GO)
        #Have at least the 3 minimum plugins loaded
        PLUGINS_NAME['plot'] = filename
        self.failUnless(check_good_to_go() and GOOD_TO_GO)

    def search_plugin(self):
        """
        unittest for load_plugin
        """
        filename = path.splitext(path.basename(__file__))[0]
        #Stupid parameters
        self.failIf(isinstance(search_plugin(None), str))
        self.failIf(isinstance(search_plugin(8), str))
        self.failIf(isinstance(search_plugin(("str", "str")), str))
        self.failIf(isinstance(search_plugin("str", plugins_path=None), str))
        #Missing file
        self.failIf(isinstance(search_plugin("ThisFileCantExist"), str))
        #Find plugin
        self.failIf(not isinstance(search_plugin(filename), str))

    def test_load_from_dict(self):
        """
        unittest for load_from_dict
        For this test to work you need to have these modules as plugins:
        get_mplayer.py
        parse_mplayer.py
        plot_matplotlib.py
        """
        global PLUGINS_NAME
        #Stupid parameters
        self.failUnless(load_from_dict(None) < 0)
        self.failUnless(load_from_dict("string") < 0)
        self.failUnless(load_from_dict(8) < 0)
        self.failUnless(load_from_dict(("str", "str")) < 0)
        #Missing parameters
        PLUGINS_NAME = {} #Clear the plugins before trying again
        filename = path.splitext(path.basename(__file__))[0]
        test = {'get': filename, 'parse': filename}
        load_from_dict(test, plugins_path=None)
        self.failUnless(load_from_dict(test, plugins_path=None) < 0)
        inject.clear() #Clear injector before trying again
        test['nothing'] = filename
        self.failUnless(load_from_dict(test) < 0)
        inject.clear() #Clear injector before trying again
        #Have at least the 3 minimum plugins loaded
        test = {'get': "mplayer", 'parse': "mplayer", 'plot': "matplotlib"}
        self.failIf(load_from_dict(test) < 0)

    def test_list_files_in_dir(self):
        """
        unittest for list_files_in_dir
        """
        #Check success (parent should have python files)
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

    #Missing plugins_binding unittest (always returns 0 anyway)
    #Missing delete_files_in_dir unittest as it needs files to delete

if __name__ == "__main__":
    unittest.main()
