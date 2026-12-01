#llaserver
import mcqfactory.llm.gptr_config as gptr_config
import logging
if gptr_config.CHATBOT_CONFIG=="openai":
    from openai import OpenAI



def request(prompt, temperature=0):
    messages=[
            {"role": "system", "content": "You are an instructor in a course of programming and computational thinking. Unless otherwise specified, the programming language is Python."},
            {"role": "user", "content": prompt}
        ]
    logging.info("prompt:" + prompt)

    return converse(messages, temp=temperature)

def converse(messages,model="gpt-3.5-turbo",temp=0):
    #model = "gpt-3.5-turbo"


    if gptr_config.CHATBOT_CONFIG=="openai":

        #TODO: Do we spend tokens if we reinitialize this?
        client = OpenAI()
        completion = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temp
        )

        #TODO: What to do with the rest of choices?
        return completion.choices[0].message.content
    elif gptr_config.CHATBOT_CONFIG=="lowcost":
        client = LowCostChatGPT()

        #completion = client.get_chat_completions(model, messages)
        completions = client.get_chat_completions(model, messages)
        #print(completions.choices[0].message.content)
        if "choices" in completions:
            choices = completions["choices"]
            selection = choices[0]
            message = selection['message']
            content = message['content']

            return content
        elif "error" in completions:
            return completions["error"]["message"]

    else:
        logging.info("STUB REQUEST")
        content = "[NOT AI]:"+ random_answer()
        logging.info("answering")
        return content
         

    
