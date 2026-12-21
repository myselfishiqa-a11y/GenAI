from agent import ChatAgent
from config import pick_model,pick_personality,print_commands_menu
from dotenv import load_dotenv

load_dotenv()


def main():

    print(
    "\n\t========================================\n"
    "\t          Welcome to ChatAgent!\n"
    "\t========================================\n"
    "\n\tYour personal AI assistant, built by you, for you."
    "\n\tAsk questions, explore ideas, and let's get chatting!\n")
    
    MODEL=pick_model()
    PERSONALITY=pick_personality()

    PERSONALITY_PROMPT=f"Your personality: {PERSONALITY}. Stay in this style while helping the user."
    agent=ChatAgent(model=MODEL,system_prompt=PERSONALITY_PROMPT)
    agent.model="fake/model:free"
    
    print(f"\nUsing : {MODEL}\n")

    print_commands_menu()
    
    while True:
        prompt=input("\nEnter your prompt or any of the special commands:\n[YOU]:").strip()

        if (not prompt):
            continue

        if (prompt=="/help"):
            print_commands_menu()

        elif (prompt=="/tokens"):
            agent.show_usage()

        elif (prompt=="/undo"):
            agent.undo_last_convo_pair()

        elif (prompt=="/retry"):
            print("Generating response, please wait...")
            agent.retry()

        elif (prompt=="/model"):
            agent.switch_model(pick_model())
            print(f"Now using : {agent.model}\n")

        elif (prompt=="/compact"):
            print("Generating response, please wait...")
            agent.summarise_convo()

        elif (prompt=="/reset"):
            approval=input("Are you sure you want to reset the chat history? This will delete all the memory of the agent in this chat(Y/N):").strip()
            if (approval.lower()=="y"):
                agent.reset()
            else:
                continue

        elif (prompt=="/exit"):
            print("Thanks for using ChatAgent!! Have a nice day!")
            break
        
        else:
            print("Generating response, please wait...")
            agent.chat(prompt)

if (__name__=="__main__"):    
    main()