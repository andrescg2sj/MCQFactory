

from mcqfactory.pipeline.pipeline import OutputConsumer, Pipeline


class ChainLink:

    def __init__(self, key : str, template : str):
        self.key = key
        self.template = template


#TODO: Inherit from mcqfactory.examples.pipelines.ExerciseGenerator?
class ExerciseGeneratorChain(Pipeline):

    def __init__(self, name,storage, config):
        super().__init__(name,storage=storage, config=config)
        
        self.chain = [ChainLink(v["key"], v["template"]) for v in config["chain"]]



    def run_chain(self, prompt_parameters):
        last_answer = ""
        for chlink in self.chain:
            key = chlink.key
            prompt_parameters["last_answer"] = last_answer
            prompt = chlink.template.format(**prompt_parameters)
            last_answer = self.chatbot.bu_ask(key, prompt)
        
        return last_answer



    def generate_exercise(self, prompt_parameters):


        for key in prompt_parameters:
            self.storage.store(key, prompt_parameters[key])

        mcq_text = self.run_chain(prompt_parameters)
        return mcq_text

    def run(self, input_data, output: OutputConsumer):
        #self.generate_questions_from_slide(input_data["source-id"], input_data["slide-text"],output)
        mcq_text = self.generate_exercise(input_data["prompt-parameters"])

        register = "exercise-id:%s,register-info:%s" % (input_data["exercise-id"],input_data["register-info"])

        #TODO
        metadata = {"prompt-parameters": input_data["prompt-parameters"],
                    "pipeline": self.name, "register": register, "type": "full-exercise"}

        output.consume(mcq_text, metadata)


    @staticmethod
    def input_data_template(exercise_id, prompt_parameters, def_register_info = ""):
        input_data = {"exercise-id": exercise_id,
                        "prompt-parameters": prompt_parameters.copy(),
                        "register-info":def_register_info } #see below: question type, source doc ...
        if def_register_info != "":
            input_data["register-info"] += ";"
        return input_data