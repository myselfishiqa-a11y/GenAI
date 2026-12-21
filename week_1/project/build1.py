import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(base_url="https://openrouter.ai/api/v1",api_key=os.environ["OPENROUTER_API_KEY"])

def call_model(prompt1: str,prompt2: str) -> str:
    response = client.chat.completions.create(model="openrouter/free",messages=[{"role" : "system", "content" : "You are a friendly"
                " assistant.Give brief and crisp answers."},{"role" : "user", "content" : prompt1},{"role" : "user", "content" : prompt2}])

    #The response object contains a unique id,the model which handled our request,timestamp of when the response was generated,finish 
    #reason,token usage etc.

    #print("Full response object:\n", response)          
    #print("\n\n")

    #response.usage contains the tokens used by the user for the prompt as well as the tokens used by the model to generate response

    #print("Usage:\n", response.usage)                   
    #print("\n\n")

    return response.choices[0].message.content

if __name__ == "__main__":
    prompt1=input("Enter your first prompt for the AI model:")
    prompt2=input("Enter second prompt:")
    print(call_model(prompt1,prompt2))