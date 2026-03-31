import sys
import os
import glob
import unittest
import importlib.util

OUR_PATTERN = 'our_*.py'

def main():
    os.environ['UNIT_TEST'] = '1'
    sys.path.insert(0, os.path.abspath('.'))
    start_dir = os.path.join(os.path.abspath('.'), 'tests')
    pattern = os.path.join(start_dir, OUR_PATTERN)
    suite = unittest.TestSuite()
    for path in glob.glob(pattern):
        module_name = 'our_tests_' + os.path.splitext(os.path.basename(path))[0]
        spec = importlib.util.spec_from_file_location(module_name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(mod))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)

if __name__ == '__main__':
    main()
