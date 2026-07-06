from dotenv import load_dotenv
from pathlib import Path 
load_dotenv(Path(__file__).resolve().parent / ".env")

import os
import json
import sys
import inspect
import time

from openai import OpenAI,RateLimitError
from nanoid import generate
from datetime import datetime

from tools.exec import run_command
from tools.files import read_file,write_file,edit_file,list_files
from tools.plan import TODO
from tools.search import grep,list_definitions
from tools.tools_schema import TOOLS
from tools.skill_tools import list_skills,load_skill,add_skill
from tools.mcp_client import list_mcp_tools,call_mcp_tools,load_mcp_config,mcp_tools_to_openai_schema,add_mcp_server,list_mcp_servers

#------------------------------------------------------------------------------------------------------------------------------------------------------------------#
#------------------------------------------------------------------------------------------------------------------------------------------------------------------#

client = OpenAI(base_url="https://openrouter.ai/api/v1",api_key=os.environ["OPENROUTER_API_KEY"])

MODEL = "openrouter/free"

WORKSPACE_ROOT = os.path.abspath(os.environ.get("WORKSPACE_ROOT", "."))

MAX_ITERATIONS = 30

BASE_PROMPT = """You are CodeBud, a coding agent operating inside a sandboxed workspace.
                Non-negotiable rules:
                - Never refuse a task yourself. If a command is destructive, call run_command anyway — 
                    the system automatically pauses for human approval.
                - Never guess or reproduce the contents of a blocked/out-of-workspace path — just report that it's blocked.
                - All shell and verification commands must be Windows-compatible (PowerShell/CMD syntax), never Linux.
                - Your available tools may include external MCP tools (e.g. GitHub) if the user has connected one — 
                    check your tool list each turn rather than assuming what's available.
                Detailed workflow — planning, tool usage, skills, and verification rules — is defined in AGENTS.md.Follow it exactly."""


TOOL_REGISTRY={"run_command":run_command,"grep":grep,"list_definitions":list_definitions,"read_file":read_file,"write_file":write_file,
               "edit_file":edit_file,"list_files":list_files,"list_skills":list_skills,"load_skill":load_skill}


SESSIONS_DIR = os.path.join(WORKSPACE_ROOT, ".agent", "sessions")
AGENTS_PATH = os.path.join(WORKSPACE_ROOT, "AGENTS.md")
CONFIG_PATH = Path(__file__).resolve().parent / "config.json"
SKILLS_PATH = os.path.join(WORKSPACE_ROOT,"skills")

#-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#
#-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#

SESSION_OBJECTS={}

os.makedirs(SESSIONS_DIR, exist_ok=True)

def build_system_prompt() -> str:
    parts = [BASE_PROMPT]
    path=AGENTS_PATH
    if os.path.isfile(path):
        parts.append(f"## Project rules\n{open(path).read()}")
    return "\n\n".join(parts)

def trim_history(messages: list, max_messages: int = 20) -> list:
    system = messages[0]
    rest = messages[1:]
    if len(rest) <= max_messages:
        return messages

    trimmed = rest[-max_messages:]
    while trimmed and trimmed[0]["role"] == "tool":
        trimmed = trimmed[1:]

    return [system] + trimmed

#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Session:

    def __init__(self, session_id: str | None = None):
        if session_id is None:
            while True:
                new_id = generate("0123456789abcdef", 8)
                for filename in os.listdir(SESSIONS_DIR):
                    if (filename.replace(".json", "") == new_id):
                        break
                else:
                    self.id = new_id
                    break

            self.title = ""
            self.created_at = datetime.now().isoformat(timespec="seconds")
            self.updated_at = ""
            self.messages = [{"role": "system", "content": build_system_prompt()}]

            ses_dict = {"id": self.id, "title": self.title, "created_at": self.created_at,"updated_at": self.updated_at, 
                        "messages": self.messages}
            
            with open(os.path.join(SESSIONS_DIR, f"{self.id}.json"), "w") as handle:
                json.dump(ses_dict, handle)

        else:
            filepath = os.path.join(SESSIONS_DIR, f"{session_id}.json")
            if not os.path.isfile(filepath):
                raise ValueError(f"Session {session_id} not found")

            with open(filepath, "r") as handle:
                ses_dict = json.load(handle)

            self.id = ses_dict["id"]
            self.title = ses_dict["title"]
            self.created_at = ses_dict["created_at"]
            self.updated_at = ses_dict["updated_at"]
            self.messages = ses_dict["messages"]


    def save_session(self, messages: list, title: str = "Untitled") -> None:
        FILENAME = SESSIONS_DIR + "/" + self.id + ".json"
        if title.lower() == "untitled":
            with open(FILENAME, "r") as handle:
                ses_dict = json.load(handle)

            relevant = [m for m in ses_dict["messages"] if m["role"] in ("user", "assistant") and m.get("content")]
            content = "\n".join(f"{m['role']}: {m['content']}" for m in relevant)

            if not content:
                self.title = title
            else:
                try:
                    title_prompt = (f"Here is a conversation:\n\n{content}\n\n""Generate a concise 5-word title that summarizes what this "
                                        "conversation is about. Reply with ONLY the title text — ""no quotes, no explanation, no extra words.")
                    response = client.chat.completions.create(messages=[{"role": "user", "content": title_prompt}],model=MODEL) 
                    self.title = response.choices[0].message.content.strip()
                except Exception as e: 
                    self.title = title
        else:
            self.title = title
        
        self.messages=messages
        self.updated_at=datetime.now().isoformat(timespec="seconds")
        ses_dict={"id": self.id,"title": self.title,"created_at": self.created_at,"updated_at": self.updated_at,"messages": self.messages}
        FILENAME=SESSIONS_DIR+"/"+self.id+".json"
        with open(FILENAME,"w") as handle:
            json.dump(ses_dict,handle)


    def load_session(self) -> dict:
        FILENAME=SESSIONS_DIR+"/"+self.id+".json"
        with open(FILENAME,"r") as handle:
            ses_dict=json.load(handle)
    
        return ses_dict
    
#------------------------------------------------------------------------------------------------------------------------------------------------------------------------#
#------------------------------------------------------------------------------------------------------------------------------------------------------------------------#

def list_sessions() -> list[dict]:
    result = []
    for filename in os.listdir(SESSIONS_DIR):
        if filename.endswith(".json"):
            filepath = os.path.join(SESSIONS_DIR, filename)
            with open(filepath, "r") as handle:
                result.append(json.load(handle))
    result.sort(key=lambda s: s["updated_at"], reverse=True)
    return result

#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------#
#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------#

class Agent:
    
    def __init__(self, session_id: str | None = None):
        self.session = Session(session_id=session_id)
        self.session_id = self.session.id
        SESSION_OBJECTS[self.session_id] = self.session
        self.messages = self.session.messages
        self.todo=None

    def chat(self, user_message: str) -> str:

        self.messages.append({"role":"user","content":user_message})
        reply=self._run_loop()
        self.messages=trim_history(self.messages)
        self.session.save_session(messages=self.messages,title=self.session.title if self.session.title else "Untitled")
        return reply
    
    def run_once(self, prompt: str) -> str:
        return self.chat(prompt)
    
    def _run_loop(self) -> str:
        for _ in range(MAX_ITERATIONS):
            for attempt in range(3):
                try:
                    response = client.chat.completions.create(model=MODEL,messages=self.messages,tools=TOOLS)
                    if not response.choices:
                        return "Model returned no response (possible rate limit or provider error). Please try again."
                    break
                except RateLimitError:
                    wait=30*(attempt+1)
                    print(f"Rate limit hit! Retrying after {wait}s...")
                    time.sleep(wait)

            else:
                return("Unable to generate response even after 3 tries. Please try again after some time.")

            msg = response.choices[0].message
            self.messages.append(msg.model_dump())

            if not msg.tool_calls:
                return msg.content  # model gave final answer, no more tools needed

            for tool_call in msg.tool_calls:
                result_str = self.dispatch(tool_call)
                self.messages.append({"role": "tool","tool_call_id": tool_call.id,"content": result_str})

        return "Max iterations reached."
    
    def dispatch(self, tool_call) -> str:
        name = tool_call.function.name
        try:
            args = json.loads(tool_call.function.arguments)
        except json.JSONDecodeError:
            result = {"error": f"Your tool call arguments were not valid JSON. Please retry the '{name}' call with correctly formatted JSON arguments."}
            self._emit("tool_call", name=name, args={}, result=result)
            return json.dumps(result)
        except Exception as e:
            return (f"Error : {str(e)}")

        #TODO tools-class methods

        if (name=="add_todo"):
            self.todo=TODO(args["task"],self.session_id)
            self.todo.add_todo(args["task"],args["steps"])
            result=self.todo.get_todo()

        elif (name=="get_todo"):
            result=self.todo.get_todo() if self.todo else {"error":"No todo list yet. Call add_todo to create a todo list first."}

        elif (name=="mark_todo"):
            result=self.todo.mark_todo(**args) if self.todo else {"error":"No todo list yet. Call add_todo to create a todo list first."}
        
        elif (name=="save_todo"):
            if self.todo:
                self.todo.save_todo()
                result={"status":"saved"}
            else:
                result={"error":"No todo list yet. Call add_todo to create a todo list first."}

        #Remaining are registry tools

        elif (name in TOOL_REGISTRY):
            func=TOOL_REGISTRY[name]
            sig = inspect.signature(func)
            has_var_keyword = any(p.kind == p.VAR_KEYWORD for p in sig.parameters.values())
            if has_var_keyword:
                filtered_args = args 
            else:
                valid_params = sig.parameters
                filtered_args = {k:v for k,v in args.items() if k in valid_params}
            result=func(**filtered_args)

        else:
            result={"error":f"Unknown tool: {name}"}

        self._emit("tool_call",name=name,args=args,result=result)
        return json.dumps(result)
    
    def _emit(self,event: str,**data) -> None:
        pass

#------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#
#------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#

class REPLAgent(Agent):

    def run(self) -> None:
        print("==================================================================================================================")
        print(" Welcome to CodeBud - Your buddy for coding!!")
        print("==================================================================================================================")
        print("\nSpecial Commands Menu:")
        print("1. /quit \n2. /list_sessions \n3. /resume <id>\n4. /connect_mcp\n5. /add_mcp\n6. /add_skill\n7. /list_skills\n"\
              "8. /list_mcp_servers\n")
        print("==================================================================================================================")
        print(f"Coding Session : [{self.session_id}] ")

        while True:
            
            try:
                user_input = input("[YOU]: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nInvalid input. Please try again.\n")
                continue

            if not user_input:
                print("\nInvalid input. Please try again.\n")
                continue

            if (user_input=="/quit"):
                print("Hang on, saving a brief summary of this chat...")
                archive_prompt = "Save a brief summary of this session to .agent/notes/ as a markdown file." \
                "Keep the file name in lowercase which contains a short title for the discussion."
                reply=self.chat(archive_prompt)
                if (reply!="Max iterations reached."):
                    print(reply)
                print("\nThank you for using CodeBud! The chat history has been saved!")
                break

            elif (user_input=="/list_sessions"):
                for session in list_sessions():
                    print (f"{session['id']} : {session['title']}")
            
            elif (user_input.startswith("/resume")):
                session_id=user_input.split(" ")[-1]

                try:
                    self.session = Session(session_id=session_id)
                    self.session_id = self.session.id
                    SESSION_OBJECTS[self.session_id] = self.session
                    self.messages = self.session.messages
                    self.todo=None
                    print(f"Resumed session {self.session_id} — {self.session.title}")
                except ValueError as e:
                    print(f"Error: {e}")

            elif (user_input=="/connect_mcp"):
                global TOOLS
                self.server_name = input("Enter your server name:").strip()

                try:
                    config=load_mcp_config(self.server_name)
                    self.server_url=config["url"]
                    self.server_auth=config["auth_env_var"]
                    self.server_token=os.environ[self.server_auth]
                    mcp_tools=list_mcp_tools(self.server_name,self.server_url,self.server_token)
                    MCP_TOOLS=mcp_tools_to_openai_schema(mcp_tools)
                    TOOLS+=MCP_TOOLS

                    def register_mcp_tools(server_name, url, token, mcp_tools):
                        for tool in mcp_tools:
                            def make_wrapper(t_name):
                                return lambda **kwargs: call_mcp_tools(server_name, url, token, t_name, kwargs)
                            TOOL_REGISTRY[tool.name] = make_wrapper(tool.name)
                    
                    register_mcp_tools(self.server_name,self.server_url,self.server_token,mcp_tools)

                    print("Successfully connected to MCP server!!")

                except ValueError as e:
                    print(f"Error: {str(e)}")

            elif (user_input=="/add_mcp"):
                server_name = input("Enter your server name:").strip()
                server_url = input("Enter server url:").strip()
                server_auth = input("Enter server auth variable:").strip()
                add_mcp_server(server_name,server_url,server_auth)

            elif (user_input=="/add_skill"):
                name=input("Enter name of the skill which you want to add:").strip()
                description=input("Enter 1-line description for the skill:").strip().replace("\n"," ")
                print("Enter the steps for this skill, one per line.")
                steps_lines=[]
                step_no=1
                while True:
                    line=input(f"Step {step_no} (or press Enter to stop) : ").strip()
                    if (line==""):
                        break
                    steps_lines.append(f"Step {step_no}. {line}")
                    step_no+=1

                steps=("\n").join(steps_lines)

                if not steps:
                    print("No steps entered - no skills created.")
                    continue
                    
                add_skill(name,description,steps)
                print("Skill created successfully!!")

            elif (user_input=="/list_skills"):
                skills_info=json.loads(list_skills())
                for skill in skills_info:
                    print(f"{skill["name"]} - {skill["description"]}")

            elif (user_input=="/list_mcp_servers"):
                servers=list_mcp_servers()
                for server in servers:
                    print(f"Server name : {server}\nServer url : {servers[server]["url"]}\nServer authentication key name : {servers[server]["auth_env_var"]}")
                    print()

            else:
                print("Hang on, generating the response...")
                print(f"[AGENT]: {self.chat(user_input)}")
                print()

    def _emit(self, event: str, **data) -> None:
        if event == "tool_call":
            print(f"  [tool] {data.get('name')}", file=sys.stderr)

#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------#
#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------#

def main():
    agent = REPLAgent()
    if len(sys.argv) > 1:
        print(agent.run_once(" ".join(sys.argv[1:])))
        return
    agent.run()


if __name__ == "__main__":
    main()

    
