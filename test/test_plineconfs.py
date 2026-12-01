
from mcqfactory.experiments.pipelines.plineconf import load_plineconfs

from mcqfactory.experiments.pipelines.plineconf import load_xml_plineconf
import tempfile
import os
import unittest



class TestProfiles(unittest.TestCase):

    def test_chain(self):
        profile = load_xml_plineconf(path ="data/plineconfs/chain01.xml")

    def test_load_xml_profile(self):

        xml_content = """<profile>
<name>test-profile</name>
<prompt>This is a test prompt.</prompt>
<generative-model>gpt-4o-mini</generative-model>
</profile>"""
        profile = load_xml_plineconf(content=xml_content)
        self.assertEqual(profile["name"], "test-profile")
        self.assertEqual(profile["prompt"], "This is a test prompt.")
        self.assertEqual(profile["generative-model"], "gpt-4o-mini")

        profile = load_xml_plineconf(path ="data/plineconfs/egmod-dif10.xml")
        self.assertEqual(profile["name"], "egmod-dif10")
        self.assertIn("El formato en que debes escribir la pregunta", profile["prompt"])
        self.assertEqual(profile["generative-model"], "gpt-4o-mini")

        confs_path = "data/plineconfs/"
        for filename in os.listdir(confs_path):
            path = os.path.join(confs_path, filename)
            profile = load_xml_plineconf(path)
            if "parameters" in profile:
                self.assertEqual(type(profile["parameters"]), dict, "Parameter element should contain a dictionary: "+filename)
            



    def test_load_profiles(self):
        profiles = load_plineconfs()



        self.assertIn("doc-egmod1-legacy", profiles)
        self.assertIn("egmod-dif1-legacy", profiles)
        self.assertIn("egmod-dif2-legacy", profiles)
        self.assertIn("egmod-dif10", profiles)
        self.assertIsInstance(profiles["egmod-dif1-legacy"], dict)
        self.assertIsInstance(profiles["egmod-dif2-legacy"], dict)
        self.assertIn("prompt", profiles["egmod-dif1-legacy"])

        #test import
        self.assertEqual(profiles["egmod-dif10"]["prompt"], profiles["egmod-dif11"]["prompt"])
        self.assertEqual(type(profiles["egmod-dif12"]["content"]), list, "egmod-dif12 has an unexpected type of content")




    def test_load_parameters(self):
        conf = load_xml_plineconf(path ="data/plineconfs/egmod-dif14.xml")
        self.assertIn("parameters", conf)
        self.assertIsInstance(conf["parameters"], dict)
        self.assertIn("question_type", conf["parameters"])
        values = conf["parameters"]["question_type"]
        for key in values:
            self.assertIsInstance(values[key], str)
        #self.assertEqual(first_value, "")
         
