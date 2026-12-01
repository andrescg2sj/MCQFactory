from mcqfactory.pipeline.pipeline import OutputConsumer, Pipeline
from mcqfactory.experiments.pipelines.exercisegeneratormod import DEFAULT_PROMPTS

#TODO: Inherit from mcqfactory.examples.pipelines.ExerciseGenerator?
class ExerciseGeneratorExtended(Pipeline):

    def __init__(self, name,storage, config ):
        super().__init__(name,storage=storage, config=config)
        self.prompts = DEFAULT_PROMPTS

        self.prompts["gen-ex-template"] = config["prompt"]

        if "generative-model" in config:
            self.change_generative_model(config["generative-model"])



    def generate_exercise(self, prompt_parameters):

        new_prompt = self.prompts["gen-ex-template"].format(**prompt_parameters)

        for key in prompt_parameters:
            self.storage.store(key, prompt_parameters[key])

        #FIXME: should we include the idea_id?
        key = "gen-ex"
        mcq_text = self.chatbot.bu_ask(key, new_prompt)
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
    def input_data_template(exercise_id, prompt_template, prompt_parameters, def_register_info = ""):
        input_data = {"exercise-id": exercise_id,
                        "gen-ex-template": prompt_template,
                        "prompt-parameters": prompt_parameters.copy(),
                        "register-info":def_register_info } #see below: question type, source doc ...
        if def_register_info != "":
            input_data["register-info"] += ";"
        return input_data