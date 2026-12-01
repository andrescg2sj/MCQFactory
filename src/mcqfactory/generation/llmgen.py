from mcqfactory.exercises.serialize import SerializableSAMCQ
from mcqfactory.exercises.types import SingleAnswerMCQ
import csv
import json

from openai import OpenAI

from mcqfactory.utils.text.basic import escape
from mcqfactory.generation.textprocess import build_question
from mcqfactory.utils.utils import gen_timestamp, simple_fingerprint
from mcqfactory.generation.config import SYSTEM_ROLE

temas = ["variables","operaciones", "entrada/salida","tipos de datos","bucles","funciones","estructuras de control", "listas y strings"]

#DEFAULT_SYSTEM_ROLE = "Eres un asistente en un curso introductorio sobre programación y pensamiento computacional. El lenguaje de programación usado es Python"


class Backup:

    def __init__(self, path):
        self.filepath = path

    def store(self, key, content):
        timestamp = gen_timestamp()
        with open(self.filepath, "at") as file_out:
            csvwriter = csv.writer(file_out)
            csvwriter.writerow([timestamp, key,escape(content)])


class ChatBot:

    def __init__(self, system_role,model="gpt-3.5-turbo", temperature=0.7):

        self.system_role = system_role
        self.model = model
        self.temperature  = temperature   
                                       
        self.client = OpenAI()

        self.restart()

    def set_model(self, model_name):
        #TODO: check valid name?
        self.model = model_name

        
    def description(self):
        return {"system":self.system_role, "model":self.model, "temperature":self.temperature}

    def restart(self,system_role=None):
        if system_role:
            self.system_role = system_role

        self.messages = [
                {"role": "system", "content": self.system_role}
            ]

    def ask(self, prompt):

        self.messages.append( {"role":"user","content":prompt})
        answer = self.converse(self.messages)
        self.messages.append({"role":"assistant","content":answer})
        return answer
   
    def converse(self, messages,temp=None):
        #model = "gpt-3.5-turbo"

        if not temp:
            temp = self.temperature

        #TODO: Do we spend tokens if we reinitialize this?
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temp
        )

        # Token metrics:
        #tokens = completion.usage.total_tokens

        #TODO: What to do with the rest of choices?
        return completion.choices[0].message.content
 

    def dump_messages(self, file_out):
        json.dump(self.messages, file_out)

    def load_messages(self, file_in):
        self.messages = json.load(file_in)


class Generator:

    def __init__(self, chatbot=None):
        self.model_id = "1"
        #self.temperature = temperature
        if chatbot:
            self.chatbot =chatbot
        else:
            self.chatbot = ChatBot(SYSTEM_ROLE)
        self.prompt = None
        
        

    def build_prompt(self):
        #deprected
        tema = "estructuras de control"
        self.prompt = f"Escribe una pregunta de test para un curso introductorio de Python. Escribe primero la pregunta. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]"
        return self.prompt
    
    def generate_model_fingerprint(self):
        #desc = json.dumps({"temperature":self.temperature, "prompt":self.prompt})
        desc = json.dumps(self.description())
        return self.model_id +"-"+ simple_fingerprint(desc)
    
    def description(self):
        data = self.chatbot.description().copy()
        data["prompt"] = self.prompt
        return data

    def set_prompt(self, prompt):
        self.prompt = prompt

    
    def run_request(self):
        if not self.prompt:
            raise RuntimeError("Prompt is not set")
        #prompt = self.build_prompt()
        #model_stamp = self.store_model_stamp()

        #answer = request(self.prompt, self.temperature)
        answer = self.chatbot.ask(self.prompt)
        return answer


def store_json(data):
    with open("data/models/models.json", "at") as file_out:
        str_json = json.dumps(data)
        if file_out.tell() > 0:
            file_out.write(",")
            file_out.write(str_json+"\n")


class BUGenerator(Generator):

    def __init__(self,  store=None,chatbot=None):
        Generator.__init__(self,chatbot)
        if not store:
            store = "model-%s.csv" % gen_timestamp()
        self.backup = Backup(store)
        self.backup.store("setup",json.dumps(self.description()))

    def store_model_stamp(self):
        self.backup.store("temperature", "%.1f" % self.chatbot.temperature)
        self.backup.store("prompt", self.prompt)
        model_fgprint = self.generate_model_fingerprint()
        self.backup.store("model-fingerprint", model_fgprint)
    
    def set_prompt(self, prompt):
        super().set_prompt(prompt)
        self.store_model_stamp()

    def run_request(self):
        answer = super().run_request()
        self.backup.store("answer", answer)
        return answer

    def request(self, prompt):
        self.set_prompt(prompt)
        return self.run_request()

class MCQGenerator(BUGenerator):

    def __init__(self, chatbot=None, store=None):
        BUGenerator.__init__(self, chatbot=chatbot,store=store)
    


    def generate_mcq(self):
        answer = self.run_request()
        #self.backup.store("answer",answer)

        return SingleAnswerMCQ(self.generate_model_fingerprint(), build_question(answer))





if __name__ == "__main__":

    general_prompt = "Escribe una pregunta de test para un curso introductorio de Python. Escribe primero la pregunta. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]"

    gen = MCQGenerator()
    gen.set_prompt(general_prompt)
    #gen.build_prompt()
    samcq = gen.generate_mcq()
    ser_mcq = SerializableSAMCQ(samcq)
    with open("out/generated-questions.csv","at") as file_out:
        csvwriter = csv.writer(file_out)
        csvwriter.writerow(ser_mcq.data_row())

    pass    

