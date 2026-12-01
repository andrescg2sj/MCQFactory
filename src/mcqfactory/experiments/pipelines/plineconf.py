
"""
Pipeline configuration profiles.
"""

import xml.etree.ElementTree as ET
import json
import os

from mcqfactory.experiments.content import DEFAULT_IDEA_COLUMN, load_ideas

# These default profiles apply mostly to docgensetup.py


DOC_PLINE_CONFIG_1 = {"prompt":"""Escribe una MCQ extremadamente difícil que involucre la siguiente idea: 
{idea}
                                         
La pregunta debe referirse a un bloque de código. El código no debe ser sólo ilustrativo, sino que debe ser esencial para entender la pregunta. El código no debe tener comentarios ni nombres que faciliten la comprensión de su funcionamiento.

{question_type}
                                  
El formato en que debes escribir la pregunta es el siguiente: Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    
A continuación puedes encontrar ejemplos de ejercicios. La pregunta puede ser parecida a alguno de ellos. En cualquier caso, la pregunta debe ofrecer todo el contexto necesario para ser resuelta. 

EJERCICIOS:                                   
{example}
    """,
    "name": "doc-egmod1-legacy",
    "generative-model": "gpt-4o-mini"}
PLINE_CONFIG_DIF = {"prompt":"""Escribe una MCQ extremadamente difícil que involucre la siguiente idea: 
{idea}
                                         
La pregunta debe referirse a un bloque de código. El código no debe ser sólo ilustrativo, sino que debe ser esencial para entender la pregunta. El código no debe tener comentarios ni nombres que faciliten la comprensión de su funcionamiento.

{question_type}
                                  
El formato en que debes escribir la pregunta es el siguiente: Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """,
    "name": "egmod-dif1-legacy",
    "generative-model": "gpt-4o-mini"}
PLINE_CONFIG_DIF_2 = {"prompt":"""Escribe una MCQ difícil que involucre la siguiente idea: 
{idea}
                                         
La pregunta debe referirse a un bloque de código. El código no debe ser sólo ilustrativo, sino que debe ser esencial para entender la pregunta. El código no debe tener comentarios ni nombres que faciliten la comprensión de su funcionamiento.

{question_type}
                      
Insisto en que el ejercicio debe ser difícil, pudiendo alcanzar una dificultad extrema.  
                                  
El formato en que debes escribir la pregunta es el siguiente: Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """,
    "name": "egmod-dif2-legacy",
    "generative-model": "gpt-4o-mini"}


#load from file
PLINECONF_PATH = "data/plineconfs"

class Reference:

    def __init__(self, target):
        self.target = target

def process_parameters(param_root: ET):
    parameters = {}
    for param in param_root:
        if param.tag != "parameter":
            #raise an xml formatting error
            raise ValueError("Invalid XML format: expected <parameter> tag, found <", param.tag, "> tag instead.")

        name = param.attrib["name"]
        if "import" in param.attrib:
            parameters[name] = Reference(param.attrib["import"])
        else:
            parameters[name] = {}
            for value in param:
                parameters[name][value.attrib["key"]] = "" if value.text is None else value.text.strip()
    return parameters

def process_chain(param_root: ET):
    chain = []
    for child in param_root:
        if child.tag != "prompt":
            #raise an xml formatting error
            raise ValueError("Invalid XML format: expected <prompt> tag, found <", child.tag, "> tag instead.")
        key = child.attrib["key"]
        template = child.text
        chain.append({"key": key, "template": template})
    return chain

def process_xml(root: ET):

 
    profile = {child.tag: child.text for child in root}

    for child in root:
        if child.tag == "parameters":
            pass

            #Read parameter tags
            profile["parameters"] = process_parameters(child)


        elif child.tag == "chain":
            profile["chain"] = process_chain(child)



        if "import" in child.attrib:
            profile[child.tag] = Reference(child.attrib["import"])
        elif "path" in child.attrib:
            if child.tag == "content":
                print("loading concepts")
                column = DEFAULT_IDEA_COLUMN
                if "column" in child.attrib:
                    if child.attrib["column"].isdigit():
                        column = int(child.attrib["column"])+1
                        profile[child.tag] = list(load_ideas(child.attrib["path"],column_index=column))
                    else:
                        column = child.attrib["column"]
                        profile[child.tag] = list(load_ideas(child.attrib["path"],column_name=column))
                else:
                    profile[child.tag] = list(load_ideas(child.attrib["path"],column_index=column))

            else:
                print(f"Waring! path attribute not supported for tag {child.tag}")

    return profile


def load_xml_plineconf(path=None, content=None):
    if path is None and content is None:
        raise ValueError("Either path or content must be provided.")
    if content is not None:
        root = ET.fromstring(content)
        return process_xml(root)
    if path is not None:
        tree = ET.parse(path)
        
        return process_xml(tree.getroot())


def check_and_resolve_import(tag : str, plineconf : dict, pline_dict: dict):
    if tag in plineconf and isinstance(plineconf[tag],Reference):
        ref = plineconf[tag].target
        referenced_pc = pline_dict[ref]
        if not tag in referenced_pc:
            raise KeyError(f"Could not import tag {tag} from referenced file: {ref}")
        plineconf[tag] = referenced_pc[tag]
        


def process_imports(pline_dict : dict):
    #resolve imports
    for key in pline_dict:
        plineconf = pline_dict[key]
        check_and_resolve_import("prompt", plineconf, pline_dict)
        check_and_resolve_import("system-prompt", plineconf, pline_dict)


        if "parameters" in plineconf:
            for param in plineconf["parameters"]:
                if isinstance(plineconf["parameters"][param],Reference):
                    ref = plineconf["parameters"][param].target
                    referenced_pc = pline_dict[ref]
                    plineconf["parameters"][param] = referenced_pc["parameters"][param]



def load_xml_plineconf_with_imports(path=None, content=None):
    profile = load_xml_plineconf(path=path, content=content)
    profiles = {profile["name"]: profile}
    process_imports(profiles)


def load_plineconfs():
    #default profiles
    default_plines = [DOC_PLINE_CONFIG_1,
               PLINE_CONFIG_DIF,
               PLINE_CONFIG_DIF_2]

    pline_dict = {}
    pline_dict = {p["name"]: p for p in default_plines}

    if os.path.exists(PLINECONF_PATH):
        for filename in os.listdir(PLINECONF_PATH):
            if filename.endswith(".json"):
                filepath = os.path.join(PLINECONF_PATH, filename)

                with open(filepath, "rt") as file_in:
                    profile = json.load(file_in)
                    if profile["name"] in pline_dict:
                        print("Warning: profile", profile["name"], "already exists. Overwriting.")
                    pline_dict[profile["name"]] = profile
                    print("Loaded profile:", profile["name"])
            elif filename.endswith(".xml"):
                filepath = os.path.join(PLINECONF_PATH, filename)
                print("Loading XML profile from", filepath)

                profile = load_xml_plineconf(filepath)
                if "prompt" in profile and isinstance(profile["prompt"], str):
                    profile["prompt"] = profile["prompt"].strip()
                if profile["name"] in pline_dict:
                    print("Warning: profile", profile["name"], "already exists. Overwriting.")
                pline_dict[profile["name"]] = profile
                print("Loaded profile:", profile["name"])

        process_imports(pline_dict)
        

    return pline_dict


