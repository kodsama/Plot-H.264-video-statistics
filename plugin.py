#!/usr/bin/env python
# coding: utf-8
"""
Handles loading of specified plugins
"""
from os import path
from common import list_files_in_dir
from re import search
import unittest
import inject

__plugins_name = {}
__good_to_go = False

def plugins_binding(binder):
    for key, plug in __plugins_name.items():
        if not isinstance(key, str) or not isinstance(plug, str):
            print("plugins_binding:%s is not %s or" % (type(key), str))
            print("                %s is not %s" % (type(plug), str))
            continue
        plugin = "%s.%s" % ("plugins", plug)
        print ("load plugin %s:%s" % (plug, plugin)) #TEST
        binder.bind(key, __import__(plugin, fromlist = ["*"]))
    return 0

def load_from_dict(plugin_dict):
    """
    Loads plugins from a dictionnary. 
    The key is the plugin type, value is the string to search
    For success, at least get, parse and plot must be loaded
    """
    global __plugins_name
    if not isinstance(plugin_dict, dict):
        print("plugins__init__:%s is not %s" % (type(plugin_dict), dict))
        return -1
    #Go through plugins to load
    plugins_loaded = 0
    for key, value in plugin_dict.items():
        if search('(get|parse|plot)', key) is not None:
            regex = ''.join([i for i in key if not i.isdigit()])
            regex = '%s.*%s' %(regex, str(value))
            plg = search_plugin(regex)
            if isinstance(plg, str):
                if not key in __plugins_name:
                    __plugins_name[key] = plg
                    plugins_loaded += 1
                    print("\'%s\' plugin to add as \'%s\'" %(__plugins_name[key], key)) #TEST
                else:
                    print("\'%s\' already exists as \'%s\'" %(key, __plugins_name[key]))

    #Check that we loaded everything (or at list the needed ones)
    check_good_to_go()
    if not __good_to_go:
        print("plugins__init__: Missing plugin to go further")
        return -1
    elif plugins_loaded < len(plugin_dict):
        print("plugins__init__: Could not load some plugins")
        print("plugins__init__: get, parse, plot loaded, continue anyway")
    #Create shared injector and linked plugins
    inject.configure(plugins_binding)
    return 0

def check_good_to_go():
    """
    Check that we loaded at least the get, parse and plot plugin
    Return True if so, False otherwise (write this to variable too)
    """
    global __good_to_go
    if (not 'get' in __plugins_name or
        not 'parse' in __plugins_name or
        not 'plot' in __plugins_name):
        __good_to_go = False
        return False
    else:
        __good_to_go = True
    return True

def search_plugin(plugin_regex):
    """
    Load a plugin by its name, if more than one is found, returns None
    """
    folder = path.join(path.dirname(path.abspath(__file__)), 'plugins')
    res = None
    # check subfolders
    lst = list_files_in_dir(folder, ('py',))
    to_load = []
    for plugin in lst:
        filename = path.split(plugin)[1]
        if search(plugin_regex, filename) is not None:
            to_load.append(filename[:-3])
    # Return the module if single
    if len(to_load) == 1:
        res = str(to_load[0])
    else:
        print("to_load: want to add %d plugins..." % len(to_load))
    return res


class testPlugin(unittest.TestCase):
    """
    Unittest
    """
    def test_load_from_dict(self):
        """
        unittest for load_from_dict
        """
        #TODO

    def test_check_good_to_go(self):
        """
        unittest for check_good_to_go
        """
        #TODO

    def test_load_plugin(self):
        """
        unittest for load_plugin
        """
        #TODO

if __name__ == "__main__":
    unittest.main()
