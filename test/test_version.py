
import unittest
import json
from mcqfactory._version import __version__

PACKAGE_FILE = "package.json"

class TestVersion(unittest.TestCase):

      def test_version(self):
        with open(PACKAGE_FILE) as input:
            pkg =  json.load(input)
        
        self.assertEqual(__version__, pkg["version"], "Version mismatch.")

