#!/usr/bin/env python
# coding: utf-8
"""
Stupid test for dependency injection
"""
import inject
from os import path
from common import list_files_in_dir
from re import search
import plugin

__plug_lst = []
__plug = None

#@inject.param('get', get1) #Inject parameter
def get_from_plugin():
    get = inject.instance('get') #Inject instance
    get.display()
    return

def main():
    plugs = {'get': "mplayer", 'parse': "mplayer", 'plot': "matplotlib"}
    plugin.load_from_dict(plugs)
    return

if __name__ == "__main__":
    main()