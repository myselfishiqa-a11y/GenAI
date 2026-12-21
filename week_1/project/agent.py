from config import MODELS
import os
from openai import OpenAI , RateLimitError , APIConnectionError , APIStatusError
import time


MAX_CONVOS=10


class ChatAgent:

    def __init__(self,model:str,system_prompt:str):
        self.model=model
        self.used_models=[self.model] #the first time when declared
        self.system_prompt=system_prompt
        self.last_usage=None
        self.client=OpenAI(base_url="https://openrouter.ai/api/v1",api_key=os.environ["OPENROUTER_API_KEY"],timeout=30)
        self.messages=[{"role":"system","content":system_prompt}]
    

    def trim_history(self):
        #keeps the system message and last MAX_CONVOS pairs of conversations.
        # 1 pair=1 user prompt+1 model response
        system_msg=self.messages[0]
        conversation=self.messages[1:]
        conversation=conversation[2:]
        
        self.messages=[system_msg]+conversation

        print("Oldest conversation pair trimmed successfully!")


    def summarise_convo(self):

        if (len(self.messages)<=1):
            print("No conversation history available to summarise!")
            return
        
        system_msg=self.messages[0]
        conversation=self.messages[1:]
        summary_prompt="Summarise the conversation so far in 3 to 5 lines. Include all the key facts,names and decisions so that " \
           "context remains preserved."
        summary_messages=conversation+[{"role":"user","content":summary_prompt}]
   
        print("Summarising chat history until now, please wait for a moment...")
   
        #try to generate summary upto 3 times
        for attempt in range(3):
            try:
                response=self.client.chat.completions.create(model=self.model,messages=summary_messages)
                summary=response.choices[0].message.content
                break
   
            except RateLimitError:
                wait_time=30*(attempt+1)
                print(f"\nRate limit hit! Retrying summarisation after {wait_time}s...\n")
                time.sleep(wait_time)

            except APIStatusError as e:
                print(f"\nAPI Error ({e.status_code}): {e.message}\nPlease retry later.")
                return
            
            except APIConnectionError:
                print("\nConnection error.Please retry later.")
                return
           
        else:
            print("\nCouldn't summarise after 3 tries.Please try again after some time!\n")
            return
           
        self.messages=[system_msg]+[{"role":"assistant","content":"Conversation summary\n"+summary}]
   
        print("\nChat history summarised successfully!\n")


    def manage_convo(self):
        if (len(self.messages)>=2*MAX_CONVOS+1):
            self.summarise_convo()
            if (len(self.messages)>2): #couldn't summmarise
                self.trim_history()


    def chat(self,prompt:str):
        #Guard: if two or more consecutive messages from user,append them all into the last message so that model
        #doesn't hallucinate or behave wierdly
        if (prompt.strip()):
            if (self.messages!=[] and self.messages[-1]["role"]=="user"):
                self.messages[-1]["content"]+="\n"+prompt
            else:
                self.messages.append({"role":"user","content":prompt})
        
        
        #Retry upto 3 times on rate limit
        for attempt in range(3):
            try:
                response=self.client.chat.completions.create(model=self.model,messages=self.messages,stream=True,
                            stream_options={"include_usage":True})
                break

            except RateLimitError:
                wait_time=30*(attempt+1)
                print(f"\nRate limit hit! Retrying after {wait_time}s...\n")
                time.sleep(wait_time)

            except APIStatusError as e:
                print(f"\nAPI Error ({e.status_code}): {e.message}\nRetrying with fallback model.")
                self.fall_back()
                return

            except APIConnectionError:
                print("\nConnection error. Retrying with fallback model.")
                self.fall_back()
                return
            
        else:
            print("\nCouldn't generate response after 3 tries. Retrying with a fallback model\n")
            self.fall_back()
            return

        print()
        print("[AGENT]:")
        full_reply=""
        for chunk in response:

            if (chunk.choices):
                token=chunk.choices[0].delta.content
                if (token):
                    print(token,end="",flush=True)
                    full_reply+=token
            
            if (hasattr(chunk,"usage") and chunk.usage):
                self.last_usage=chunk.usage
        print("\n")

        if (not full_reply): # empty reply
            print("No reply generated, retrying with a fallback model...")
            self.fall_back()
            return
        
        self.messages.append({"role":"assistant","content":full_reply})
        self.used_models=[]
        self.manage_convo()
        return
    

    def reset(self):
        self.messages=[{"role":"system","content":self.system_prompt}]
        self.last_usage=None
        print("\nChat history has been reset!\n")


    def show_usage(self):
        if (self.last_usage):
            u=self.last_usage
            print(f"\nTokens used for prompt : {u.prompt_tokens}\n",
                  f"Tokens used for response : {u.completion_tokens}\n",
                  f"Total tokens used : {u.total_tokens}\n")

        else:
            print("\nNo tokens used till now!\n")


    def undo_last_convo_pair(self):

        if (len(self.messages)==1): # no messages till now
            print("No messages till now!")

        elif (len(self.messages)==2 and self.messages[1]["content"].startswith("Conversation summary")): # chat history has been summarised
            print("Can't undo a conversation already included in Chat Summary!")

        else:
            if (self.messages[-1]["role"]=="assistant"):
                self.messages=self.messages[0:len(self.messages)-2]
                print("Last pair of conversation undone successfully!")
            else:
                self.messages=self.messages[0:len(self.messages)-1]
                print("Last unpaired user message undone successfully!")


    def retry(self):

        if (len(self.messages)==1): # no messages till now
            print("No messages till now. Nothing to retry!")

        elif (len(self.messages)==2 and self.messages[1]["content"].startswith("Conversation summary")): # chat history has been summarised
            print("Chat History is already summarised. Nothing to retry!")

        else:
            if (self.messages[-1]["role"]=="assistant"):
                self.messages.pop()
            prompt=self.messages[-1]["content"]
            self.messages.pop() # removing user_prompt too
            self.chat(prompt)


    def switch_model(self,new_model:str):
        self.model=new_model


    def fall_back(self):  

        if self.model not in self.used_models:
            self.used_models.append(self.model)      

        for model in MODELS.values():
            if (model not in self.used_models):
                print(f"Switching to {model}...")
                self.switch_model(model)
                self.used_models.append(model)
                break

        else:
            print("No more fallback models available. Please retry after a couple of minutes.")
            self.messages.pop()
            self.used_models=[]
            return

        prompt=self.messages[-1]["content"]
        self.messages.pop() # removing user_prompt
        self.chat(prompt)