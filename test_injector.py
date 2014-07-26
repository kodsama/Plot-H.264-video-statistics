#!/usr/bin/env python
# coding: utf-8
"""
Stupid test for dependency injection
"""
import inject
from os import path
from common import list_files_in_dir
from re import search

__plug_lst = []
__plug = None

#@inject.param('get', get1) #Inject parameter
def get_from_plugin():
    get = inject.instance('get') #Inject instance
    get.display()
    return

def load_plugin(plugin_name):
    """
    Load a plugin by its name, if more than one is found, returns None
    """
    global __plug
    global __plug_lst
    __plug = plugin_name
    folder = path.join(path.dirname(path.abspath(__file__)), 'plugins')
    res = -1
    # check subfolders
    lst = list_files_in_dir(folder, ('py',))
    for plugin in lst:
        filename = path.split(plugin)[1]
        if search(plugin_name, filename) is not None:
            __plug_lst.append(filename[:-3])
    # load the module
    #Create shared injector
    inject.configure(my_config) #Optional parameter my_config
    return res

def my_config(binder):
    for items in __plug_lst:
        binder.bind('get', __import__("plugins." + str(items), fromlist = ["*"]))
        #print "load plugin %s" % items
    return binder

def main():
    #Choose plugin to load
    load_plugin("get_test1")
    #Get
    get_from_plugin()
    return

if __name__ == "__main__":
    main()