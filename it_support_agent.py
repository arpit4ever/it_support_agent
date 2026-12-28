import os
import sys
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage, AIMessage

def main() -> None:

    main_nodes = {
        "haproxy-01": {
            "role": "haproxy",
            "cpu_percent": 22.4,
            "memory_percent": 48.1,
            "app_status": "healthy",
            "services": ("haproxy", "nginx")
        },
        "haproxy-02": {
            "role": "haproxy",
            "cpu_percent": 31.7,
            "memory_percent": 52.3,
            "app_status": "healthy",
            "services": ("haproxy", "nginx")
        },
        "rest-api-01": {"role": "rest-api", "cpu_percent": 41.2, "memory_percent": 63.0, "app_status": "healthy", "services": ("rest-api")},
        "rest-api-02": {"role": "rest-api", "cpu_percent": 88.6, "memory_percent": 79.4, "app_status": "degraded", "services": ("rest-api")},
        "rest-api-03": {"role": "rest-api", "cpu_percent": 37.5, "memory_percent": 58.2, "app_status": "healthy", "services": ("rest-api")},
        "portal-01": {"role": "portal", "cpu_percent": 29.1, "memory_percent": 54.8, "app_status": "healthy", "services": ("portal")},
        "portal-02": {"role": "portal", "cpu_percent": 73.8, "memory_percent": 84.2, "app_status": "degraded", "services": ("portal")},
        "db-01": {"role": "database", "cpu_percent": 51.3, "memory_percent": 69.7, "app_status": "healthy", "services": ("database")}
    }

    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or api_key == "enter-key-here":
        raise SystemExit(
            "Set OPENROUTER_API_KEY in .env before starting the agent."
        )

    llm = ChatOpenAI(
        temperature=0.0,
        model=os.getenv("OPENROUTER_CHAT_MODEL", "openrouter/free"),
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
    )
    llm_with_tools = llm.bind(tools=tools_schemas)
    print("IT Support Agent initialized successfully.")
    print("Describe an issue, or enter 'quit' to exit.")
    loops = 1
    max_loops = 2
    while loops <= max_loops:
        tracking_id = 1

        messages = []
        messages.append(SystemMessage(content=system_prompt))

        query = input("\nYou: ").strip()
        if query.lower() in {"quit", "exit", "q"}:
            print("Goodbye.")
            return
        if not query:
            continue

        messages.append(HumanMessage(content=query))
        while True:
            print(f"-"*20 + f" Tracking ID: {tracking_id} " + f"-"*20)
            tracking_id += 1
            response = llm_with_tools.invoke(messages)

            if not hasattr(response, "tool_calls") or not response.tool_calls:
                print(f"No tool calls detected in the response")
                print(f"\nAssistant: {str(response.content)}")

            # if hasattr(response, "tool_calls") and response.tool_calls:
            if response.tool_calls:
                print(f"Tool calls detected in the response")
                print(f"Number of tool calls: {len(response.tool_calls)}")
                for tool_call in response.tool_calls:
                    print(f"\nAssistant: {str(tool_call)}")
                    if tool_call["name"] == "restart_service":
                        print(f"Requesting operator approval for restart_service(server_id={tool_call['args']['server_id']})")
                        if not request_operator_approval(tool_call['args']['server_id']):
                            print("Operator did not approve the restart.")
                            continue
                        print(f"Restarting service on server_id={tool_call['args']['server_id']}")
                        tools_response = restart_service(tool_call['args']['server_id'])
                        print(f"Service restarted on server_id={tool_call['args']['server_id']}")
                    elif tool_call["name"] == "get_server_stats":
                        print(f"Retrieving server stats for server_id={tool_call['args']['server_id']}")
                        tools_response = get_server_stats(tool_call['args']['server_id'])
                        print(f"Server stats: {tools_response}")
                    elif tool_call["name"] == "get_server_logs":
                        print(f"Retrieving server logs for server_id={tool_call['args']['server_id']}")
                        tools_response = get_server_logs(tool_call['args']['server_id'])
                        print(f"Server logs: {tools_response}")
                    else:
                        print(f"Unknown tool call: {tool_call['name']}")
                    #TODO: Fix tools response to break properly
                    messages.append(AIMessage(content=str(tools_response))) 

            else:
                print(f"No tool calls detected in the response")
                break

        # End of the loop iteration, increment loops and check if we should continue
        loops += 1
        if loops == max_loops + 1:
            print("Maximum number of questions reached.")
            break

# System-prompt
system_prompt = (
    "You are an IT support agent. You can restart services, check server stats, and retrieve server logs. "
    "If service is down or unhealthy, restart it after obtaining operator approval. "
    "Always verify the service status after restarting it."
    "Always request operator approval before restarting a service."
    "DO NOT respond outside the scope of IT support."
)

# Tools 
def restart_service(server_id: str) -> str:
    """
    Restart the specified service on the given server.
    Returns a message indicating the result of the restart.
    """
    # TODO: Implement update to nodes app_status.
    # self.main_nodes[server_id]["app_status"] = "healthy"
    return f"Service restarted on server_id={server_id}"

def get_server_stats(server_id: str) -> str:
    """
    Retrieve the statistics for the specified server.
    Returns a ServerNode object containing CPU, memory, app status, and services.
    """
    nodes = {
        "haproxy-01": {
            "role": "haproxy",
            "cpu_percent": 22.4,
            "memory_percent": 48.1,
            "app_status": "healthy",
            "services": ("haproxy", "nginx")
        },
        "haproxy-02": {
            "role": "haproxy",
            "cpu_percent": 31.7,
            "memory_percent": 52.3,
            "app_status": "healthy",
            "services": ("haproxy", "nginx")
        },
        "rest-api-01": {"role": "rest-api", "cpu_percent": 41.2, "memory_percent": 63.0, "app_status": "healthy", "services": ("rest-api")},
        "rest-api-02": {"role": "rest-api", "cpu_percent": 88.6, "memory_percent": 79.4, "app_status": "degraded", "services": ("rest-api")},
        "rest-api-03": {"role": "rest-api", "cpu_percent": 37.5, "memory_percent": 58.2, "app_status": "healthy", "services": ("rest-api")},
        "portal-01": {"role": "portal", "cpu_percent": 29.1, "memory_percent": 54.8, "app_status": "healthy", "services": ("portal")},
        "portal-02": {"role": "portal", "cpu_percent": 73.8, "memory_percent": 84.2, "app_status": "degraded", "services": ("portal")},
        "db-01": {"role": "database", "cpu_percent": 51.3, "memory_percent": 69.7, "app_status": "healthy", "services": ("database")}
    }
    return nodes.get(server_id, None)

def get_server_logs(server_id: str) -> list[str]:
    """
    Retrieve the logs for the specified server.
    Returns a list of log entries.
    """    
    logs = {
        "haproxy-01": ["INFO backend api_pool: 3/3 servers UP", "INFO nginx: worker started"],
        "haproxy-02": ["INFO backend api_pool: 3/3 servers UP", "INFO nginx: worker started"],
        "rest-api-01": ["INFO GET /health 200", "INFO request completed in 42ms"],
        "rest-api-02": ["ERROR GET /orders 503 upstream timeout", "ERROR database pool exhausted"],
        "rest-api-03": ["INFO GET /health 200", "INFO request completed in 38ms"],
        "portal-01": ["INFO GET / 200", "INFO static assets served"],
        "portal-02": ["ERROR GET /dashboard 500", "ERROR upstream API connection timed out"],
        "db-01": ["INFO database ready", "INFO replication lag: 0ms"],
    }
    return logs.get(server_id, [])

def request_operator_approval(server_id: str) -> bool:
    answer = input(
        f"Approve simulated restart_service(server_id={server_id})? [y/N] "
    ).strip().lower()
    return answer in {"y", "yes"}


# tools schemas
tools_schemas = [
    {
        "type" : "function",
        "function": {
            "name": "restart_service",
            "description": "Restart a service on a server",
            "parameters": {
                "type": "object",
                "properties": {
                    "server_id": {
                        "type": "string", 
                        "required": True, 
                        "description": "The ID of the server"}
                },
                "required": ["server_id"]
            }
        }
    },
    {
        "type" : "function",
        "function": {
            "name": "get_server_stats",
            "description": "Check the status of a service on a server",
            "parameters": {
                "type": "object",
                "properties": {
                    "server_id": {
                        "type": "string",
                        "required": True,
                        "description": "The ID of the server"}
                },
                "required": ["server_id"]
            }
        }
    },
    {
        "type" : "function",
        "function": {
            "name": "get_server_logs",
            "description": "Get the logs of a service on a server",
            "parameters": {
                "type": "object",
                "properties": {
                    "server_id": {
                        "type": "string",
                        "required": True,
                        "description": "The ID of the server"}
                },
                "required": ["server_id"]
            }
        }
    }
]


if __name__ == "__main__":
    main()

