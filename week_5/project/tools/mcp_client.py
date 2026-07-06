import asyncio
import json
from pathlib import Path
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"

def load_mcp_config(server_name) -> dict:
    with open(CONFIG_PATH,"r") as handle:
        servers= json.load(handle).get("mcp_servers",{})
        if (server_name not in servers):
            raise ValueError(f"No configuration found for server {server_name}")
    return servers[server_name]
    
async def _list_tools_async(server_name: str,url: str,token: str):
    headers={"Authorization":f"Bearer {token}"}
    async with streamablehttp_client(url, headers=headers) as (read, write, _):
        async with ClientSession(read,write) as session:
            await session.initialize()
            result = await session.list_tools()
            return result.tools
        
async def _call_tool_async(server_name: str, url: str, token: str, tool_name: str, tool_args: dict):
    headers={"Authorization":f"Bearer {token}"}
    try:
        async with streamablehttp_client(url, headers=headers) as (read, write, _):
            async with ClientSession(read,write) as session:
                await session.initialize()
                result = await session.call_tool(tool_name,tool_args)
                content_list = []
                for item in result.content:
                    if hasattr(item, "text"):
                        content_list.append(item.text)
                    else:
                        content_list.append(str(item))
            
                return {"content": content_list,"is_error": result.isError if hasattr(result, "isError") else False}
    except Exception as e:
        return {"error": f"MCP tool call failed: {str(e)}"}
        
def list_mcp_tools(server_name: str,url: str,token: str):
    return asyncio.run(_list_tools_async(server_name,url,token))

def call_mcp_tools(server_name: str, url: str, token: str, tool_name: str, tool_args: dict):
    return asyncio.run(_call_tool_async(server_name,url,token,tool_name,tool_args))

def mcp_tools_to_openai_schema(mcp_tools: list) -> list[dict]:
    openai_tools=[]
    for tool in mcp_tools:
        openai_tools.append({"type":"function",
                             "function":{"name":tool.name,"description":tool.description,"parameters":tool.inputSchema}})
    
    return openai_tools

def add_mcp_server(server_name: str, url: str, auth_env_var: str):
    with open(CONFIG_PATH, "r") as f:
        all_config = json.load(f)
    all_config.setdefault("mcp_servers", {})[server_name] = {"url": url,"auth_env_var": auth_env_var}
    with open(CONFIG_PATH, "w") as f:
        json.dump(all_config, f, indent=2)

def list_mcp_servers() -> dict:
    with open(CONFIG_PATH,"r") as handle:
        servers_dict=json.load(handle).get("mcp_servers",{})
    if (not servers_dict):
        return {"error":"No servers listed yet"}
    return servers_dict
