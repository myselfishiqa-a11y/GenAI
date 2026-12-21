from models import MODELS

PERSONALITIES = {"1": "Talkative","2": "Sarcastic","3": "Friendly","4": "Educator","5": "Formal","6": "Pick your own"}

def pick_model()->str:
    
    print("Here is a list of available models:\n")
    for sno,model in MODELS.items():
        print(f"{sno} : {model}")
    print()

    #Taking model_no as input and validating it
    while True:
        try:
            model_no=int(input("\nPlease choose a model and enter its serial number:\n").strip())
            return MODELS[model_no]
        except (ValueError,KeyError):
            print("\nInvalid model number. Please try again!\n")

def pick_personality():
    
    print("\nHere is a list of available personalities:\n")
    for sno,personality in PERSONALITIES.items():
        print (f"{sno} : {personality}")
    print()

    #Taking personality_no as input and validating it
    while True:
        choice=input("\nPlease choose a personality and enter its serial number:\n").strip()

        if (choice=="6"):
            custom=input("\nType your desired personality in a few words:").strip()
            if (custom):
                return custom
            print("\nPersonality can't be empty.\n")

        elif (choice in PERSONALITIES):
            return (PERSONALITIES[choice])
        
        else:
            print("\nInvalid personality number.Please try again.\n")

def print_commands_menu():
    print("\nSpecial Commands:\n\n"
          "/help    - Show all commands\n"
          "/tokens  - Show tokens used so far\n"
          "/undo    - Remove the last pair of conversation\n"
          "/retry   - Generate the last reply again\n"
          "/model   - Switch to a different model\n"
          "/compact - Summarise the chat history into one message\n"
          "/reset   - Delete the chat history\n"
          "/exit    - Exit the program\n")
