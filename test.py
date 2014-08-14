#!/usr/bin/env python
# coding: utf-8
# Copyright (C) 2014 Alexandre Martins (a.k.a Maral Afris)
#
# This program is subject to the terms and conditions of the GPLv3 license
# Please refer to file 'LICENSE' of the code package.
"""
Handles unittest
"""
import glob
import unittest

#List files
test_files = [x for x in glob.glob('*.py') if x.find("__") < 0]
test_plugins = [x for x in glob.glob('plugins/*.py') if x.find("__") < 0]
#Get plugins name
test_files = [st[0:len(st)-3] for st in test_files if st.find("test") < 0]
test_plugins = [st[0:len(st)-3].replace('/', '.') for st in test_plugins]
#Create test suite
suites = [unittest.defaultTestLoader.loadTestsFromName(st) for st
          in test_files]
suites += [unittest.defaultTestLoader.loadTestsFromName(st) for st
          in test_plugins]
testSuite = unittest.TestSuite(suites)
#Run
text_runner = unittest.TextTestRunner().run(testSuite)