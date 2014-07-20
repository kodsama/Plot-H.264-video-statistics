#!/usr/bin/env python
# coding: utf-8
"""
Handles loading of specified plugins
"""
from os import path
from common import list_files_in_dir
from re import search
import unittest

class loadPlugins (object):

    def __init__(self):
        #Indicates if at least get, parse and plot plugins have been found
        self.good_to_go = False
        #Contains the plugins link
        self.plugins = {}

    def __init__(self, plugin_dict):
        #Indicates if at least get, parse and plot plugins have been found
        self.good_to_go = False
        #Contains the plugins link
        self.plugins = {}
        ret = self.load_from_dict(plugin_dict)

    def load_from_dict(self, plugin_dict):
        """
        Loads plugins from a dictionnary. 
        The key is the plugin type, value is the string to search
        For success, at least get, parse and plot must be loaded
        """
        if not isinstance(plugin_dict, dict):
            print("plugins__init__:%s is not %s" % (type(plugin_dict), dict))
            return -1
        #Go through plugins to load
        plugins_loaded = 0
        for key, value in list(plugin_dict.items()):
            if search('(get|parse|plot)', key) is not None:
                regex = ''.join([i for i in key if not i.isdigit()])
                regex = '%s.*%s' %(regex, str(value))
                plg = self.load_plugin(regex)
                if plg is not None and plg > 0:
                    self.plugins[key] = plg
                    plugins_loaded += 1

        #Check that we loaded everything (or at list the needed ones)
        self.check_good_to_go()
        if not self.good_to_go:
            print("plugins__init__: Missing plugin to go further")
            return -1
        elif plugins_loaded < len(plugin_dict):
            print("plugins__init__: Could not load some plugins")
            print("plugins__init__: get, parse, plot loaded, continue anyway")
        return 0

    def check_good_to_go(self):
        """
        Check that we loaded at least the get, parse and plot plugin
        Return True if so, False otherwise (write this to variable too)
        """
        if (not 'get' in self.plugins or
            not 'parse' in self.plugins or
            not 'plot' in self.plugins):
            self.good_to_go = False
            return False
        return True

    def load_plugin(self, plugin_regex):
        """
        Load a plugin by its name, if more than one is found, returns None
        """
        folder = path.join(path.dirname(path.abspath(__file__)), 'plugins')
        res = -1
        # check subfolders
        lst = list_files_in_dir(folder, ('py',))
        to_load = []
        for plugin in lst:
            filename = path.split(plugin)[1]
            if search(plugin_regex, filename) is not None:
                to_load.append(filename[:-3])
        # load the module
        if len(to_load) == 1:
            res = __import__(str(to_load), fromlist = ["*"])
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
