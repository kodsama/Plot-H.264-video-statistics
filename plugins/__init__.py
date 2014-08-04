#!/usr/bin/env python
# coding: utf-8
# Copyright (C) 2014 Alexandre Martins (a.k.a Maral Afris)
#
# This program is subject to the terms and conditions of the GPLv3 license
# Please refer to file 'LICENSE' of the code package.
import os
import glob

modules = glob.glob(os.path.dirname(__file__)+"/*.py")
__all__ = [ os.path.basename(f)[:-3] for f in modules]