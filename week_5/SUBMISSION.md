# **CODEBUD PROJECT DESCRIPTION**



## ***Objectives :***



##### Developing week-4 project Code Scout into an agent which has its own skills which it accesses as per need, the agent can connect to any MCP server which the user wants it to and work with tools from that server which it has never seen before. Additionally, a creative feature allows the user to write the configuration of a new MCP server without exiting the program, i.e. while talking to CodeBud itself.



### ***Project:***



##### I started this week's project by first creating a skills/ folder and defining few skills into it on my own. Then I modified the instructions given to the agent telling it to use the functions related to skills defined in skill\_tools.py inside tools/ folder. After that I created a config.json file and added GITHUB server's configuration to it. Then I integrated my agent with mcp and made a file mcp\_client.py inside tools/ folder containing all the functions related to mcp. Then I again modified AGENTS.md adding extra info and instructions about usage of MCP tools.



#### ***Deep Dive into Skills:***



|S.No.|Function name|Parameters|Description|
|-|-|-|-|
|1|list\_skills|None|Called by the model firstly without doing anything else-gives the name of the skill along with a one-line description so that the model gets an idea when to use a particular skill.|
|2|load\_skill|skill\_name: str|Called by the model after it decides to use a particular skill-gives the complete detail of SKILLS.md.|
|3|add\_skill()|skill\_name: str<br />description: str<br />steps: str|Called by the program to add a user-defined skill into skills/ folder without even the user exiting the program.The skill\_name and one-line description are used for writing the frontmatter and steps which are taken as input are formatted according to a uniform format and then written into the file as body of the skill.|



##### **Something more about these functions:**

* ###### These functions are written in a file skill\_tools.py which stays in tools/ folder.
* ###### Also, their schemas are created and added into tools\_schema of last week. They are also added into TOOL\_REGISTRY.
* ###### Schema for add\_skill is not created because it is to be used by the program only.
* ###### Rest tools are the only skill-related tools known to the model.
* ###### Explicit instructions have been given to the model to call list\_skills first thing in a chat.



#### ***Deep Dive into MCP:***



|S.No.|Function name|Parameters|Description|
|-|-|-|-|
|1|load\_mcp\_config|server\_name: str|Called by the program before connecting to an MCP server as directed by the user - gives a dictionary containing url and token for the server\_name which is taken as input from the user and passed into the function.|
|2|list\_mcp\_tools|server\_name: str<br />url: str<br />token: str|Called by the program to fetch the list of available tools from the connected MCP server. Returns tool objects with name, description, and inputSchema — used both for building the OpenAI-schema (via mcp\_tools\_to\_openai\_schema) and for registration (via register\_mcp\_tools)|
|3|call\_mcp\_tools|server\_name: str<br />url: str<br />token: str<br />tool\_name: str<br />tool\_args: dict<br />|Called by the model to use a specific MCP tool whose arguments are known to the model through the schema it has been provided.Called by the dispatch() function in the program which routes every tool call to its correct place, along with its args. It is also a synchronous wrapper function for async function call\_mcp\_tools.|
|4|add\_mcp\_server|server\_name: str<br />url: str<br />auth\_env\_var: str|Called by the program to add a new user-defined mcp server to config.json, without even the user exiting the program. Takes all the three parameters from user and writes them into config.json in the standard format.|
|5|mcp\_tools\_to\_openai\_schema|mcp\_tools: list|Called by the program to convert all mcp tools of the connected server into a uniform tool schema which is used for other tools. This amkes it easier for the model to understand and for the dispatch() function to route all the tool calls in the same manner.|
|6|register\_mcp\_tools|server\_name<br />url<br />token<br />mcp\_tools|Called by the program to register all the mcp tools into TOOL\_REGISTRY so that dispatch() function can work the same way for MCP tools as for other tools. It contains another nested make\_wrapper() function which creates a wrapper for every mcp tool call and the wrapper function is added into TOOL\_REGISTRY.|



##### **Something more about these functions:**

* ###### token is never taken directly from the user or hardcoded in the program. The auth\_env\_var variable is a key taken from the user which is used to extract the actual token from .env using os.environ\[] function. This value is stored in token variable. So the user will have to create a .env and store their Access token there.
* ###### These functions are contained in the mcp\_client.py which is in the tools/ folder.
* ###### None of these functions are added in the tools\_schema because they are for program use only and do not need to be known by the model.
* ###### The MCP tools required to be known by the model are added to the tools\_schema by the program.
* ###### The model can use these MCP tools just like any other tool.





### ***Design Decisions taken by me:***



* ##### I have added many crash prevention measures in my program which come useful in case the model ignores important instructions or for handling any unforeseen errors.For example, I have explicitly mentioned that the model MUST call add\_todo function before planning anything, but sometimes during testing, the model called save\_todo before add\_todo, so I added a safety check which returns an error message to the model if add\_todo is None.
* ##### I have created an attractive interface in REPLAgent showcasing an elaborate menu to the user from which they can easily choose a command or type their own prompt.
* ##### Tool calling is shown explicitly on the screen so that user can feel engaged and see the real time progress rather than stare at a blank screen. However, the tool calls are not shown as part of the chat - they are printed via sys.stderr.
* ##### I have implemented graceful handling of RateLimitErrors - if the program cannot fetch response from the model in 3 attempts, it displays an error message to the user and asks them to try again after some time. The program continues to run gracefully, where, in the meantime, user can access other features such as /connect_mcp, /list_skills, /list_sessions etc.
* ##### Altogether, I created a very clean and abstract project where all the file tools, web tools, search tools, todo tools, skill functions and mcp functions are stored away in different helper files, all living in tools/ folder. Apart from this, I have a tools\_schema.py file which contains the schema of all the tools which are necessary for the model to know.

##### 

### ***Extra Creative Features of my Project:***



* ##### I incorporated add\_mcp and add\_skill functions within the program itself so that user can add a custom skill or mcp server witgout having to leave the program and accessing the files outside the program like config.json or SKILL.md.
* ##### I created a new constant\_vars.py file containing all the constant variables used in various helper functions like plan.py, exec.py etc and the variables are directly imported from constant\_vars.py to these functions.
* ##### I created an additional BLOCKED\_FILES list and checked if the path sent by the agent lies in this while resolving the path, to prevent the agent from accessing my .env and config.json files.
* ##### I have incorporated all the MCP tools into TOOLS_REGISTRY itself via a function register_mcp_tools so that the dispatch() function doesn't have to match different types of tools in different ways.
* ##### I have maintained all the features from the previous week's project including a very important feature - of saving session history every time the user quits the program. Every time the user tries to quit a program, the agent is instructed to note down the summary of the ongoing conversation and save it in a file in notes/ folder.


#####

### ***My Project Structure:***

##### 

##### week\_5/project/

##### |

##### |-- agent.py                 (Core: Agent, REPLAgent, Session, dispatch(), \_run\_loop())

##### |

##### |-- AGENTS.md                (Detailed workflow rules: planning, tools, skills, MCP)

##### |-- config.json              (MCP server registry -> name, url, auth\_env\_var)

##### |-- .env / .env.example      (Secrets - API keys, tokens - never committed)

##### |--.gitignore		     (Contains .env,pycache,.agent,target\_repo)

##### |

##### |-- tools/                   (Utility functions, registered in TOOL\_REGISTRY)

##### |     |-- exec.py            (run\_command, classify\_command)

##### |     |-- files.py           (read\_file, write\_file, edit\_file, list\_files)

##### |     |-- search.py          (grep, list\_definitions)

##### |     |-- plan.py            (TODO class - add/get/mark/save)

##### |     |-- skill\_tools.py     (list\_skills, load\_skill)

##### |     |-- mcp\_client.py      (MCP connection, tool discovery, tool execution)

##### |     |-- tools\_schema.py    (OpenAI-format schema for built-in tools)

##### |

##### |-- skills/                  (Markdown procedures - progressive disclosure)

##### |     |-- commit/SKILL.md

##### |     |-- review/SKILL.md

##### |

##### |-- .agent/                  (Runtime state, gitignored)

##### |     |-- sessions/          (Saved conversation sessions - JSON)

##### |     |-- todos.json         (Active todo lists per session)

##### |

##### |-- target\_repo/             (Sandboxed workspace agent operates on - Flask clone)

##### |

##### |-- constant\_vars.py	     (Contains the variables to be used in helper files inside tools/ folder which are imported from 				here to the helper files.)





#### ***One cool thing CodeBud can do:***



##### **One-line task :** I've made some changes in the target repo, please commit them.

##### 

##### **What happens :** 

###### The agent calls list\_skills, identifies the commit skill,loads its SKILL.md, runs the test suite (pytest) before touching git, stages only the specific changed file(never git add -A), writes a conventional commit message, and commits.

##### 

##### **How to replicate :** 

1. ###### Requirements: skills/commit/SKILL.md must exist; .env needs OPENROUTER\_API\_KEY

###### 2\. Make an edit inside target\_repo (e.g. add a line to README.md)

###### 3\. Run agent.py, type: "I've made some changes in target\_repo, please    commit them."

###### 4\. Approve the git add and git commit prompts when shown

###### 5\. "Done" looks like: a real commit hash returned, confirmed via 'git log --oneline -1'



#### ***How I tested my agent:***



###### I tested the agent through manual REPL sessions covering:



* ###### Skills discovery and execution (list\_skills -> load\_skill -> plan follows skill steps)
* ###### MCP connection, tool discovery, and tool execution (both zero-argument tools like get\_me and parameterized tools like list\_issues)
* ###### End-to-end commit and review workflows against a real cloned repo (target\_repo)
* ###### Error/edge cases: invalid repo names, malformed JSON from the model, empty todo files



###### Testing surfaced several bugs that were fixed through defensive coding rather than prompt changes alone.





#### ***Something which surprised me:***



* ##### Free-tier smaller models show inconsistent tool-calling behavior — skipping mandatory steps, hallucinating connection state, etc., which required defensive coding (crash-proofing dispatch) rather than relying purely on prompt engineering.
* ##### I did not want to mention the same constant variables in various helper files inside tools/ folder, so I tried to import the variables from agent.py to the helper files but it created a circular import error because I was already importing some tools from helper files to agent.py. To mitigate this, I decided to create a new file named constant\_vars.py which contains all the constant variables which are used in helper files.
* ##### My dispatch() function used to clean up the arguments passed with a tol call according to the actual valid parameter for that tool. This was implemented to avoid crashes in case a model hallucinates and sends some imaginary arguments with the tool call.However, with the MCP tools this thing failed because my wrapper function sent only one thing : {"kwargs" : <parameter>} which, when passed through the filtering step, results in empty dictionary of arguments because none of the valid parameter names matches "kwargs". I resolved this issue by checking if the 
* ##### While testing, I noticed that since my .env and config.json files live in my workspace root, the agent can access that and accidentally write my API key to an MCP server. So I created a BLCKED\_FILE list and included these files into it. Then I added a check while resolving the path provided by the agent. If the path came as a blocked file, I rejected it.

##### 

##### 

##### 

