from mcqfactory.generation.llmgen import ChatBot
from mcqfactory.postproc.processlabels import labels_as_dict, load_labels
from mcqfactory.generation.config import SYSTEM_ROLE


def process_comments(comments):

    prompt = f"""A continuación se adjunta una lista de observaciones correspondientes a enunciados de ejercicios de programación. Resume los errores más frecuentes que se indican en estos comentarios:

                """
    for cmt in comments:
        if cmt.strip() != "":
            prompt  += "- "+ cmt + "\n"

    print("---ask---")
    print(prompt)
    chatbot = ChatBot(system_role=SYSTEM_ROLE)
    answer = chatbot.ask(prompt)
    print("---answer----")
    print(answer)


def highlight_common():

    labels_list = load_labels("data/examples/exgen/server/user1.json")
    labels_dict = labels_as_dict(labels_list)

    prompt = f"""A continuación se adjunta una lista de observaciones correspondientes a enunciados de ejercicios de programación. Cada observación \
va precedida del número de ejercicio. Devuelve agrupados los números de ejercicios que tengan comentarios parecidos:

"""

    for labels in labels_list:
        if labels["comments"].strip() != "":
            prompt += "%s. %s" % (labels["id"], labels["comments"]) + "\n"

    print("---ask---")
    print(prompt)
    chatbot = ChatBot(system_role=SYSTEM_ROLE)
    answer = chatbot.ask(prompt)
    print("---answer----")
    print(answer)