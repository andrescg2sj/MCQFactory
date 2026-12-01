



from mcqfactory.generation.llmgen import ChatBot


if __name__ == "__main__":


    chat = ChatBot("Eres un chat de asistencia genérico. Tu idioma por defecto es el castellano.")
    
    query = input()
    while query != "exit":
        response = chat.ask(query)
        print(">")
        print(response)
        query = input()

