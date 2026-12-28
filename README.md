# IT Support Agent

A standalone command-line IT support demo built with LangChain and OpenRouter.
It gives a chat model access to a small simulated server inventory and lets
the model retrieve server status and logs or request a service restart.

The implementation in `it_support_agent.py` is a simulator: it does not connect
to real servers and does not change their state.

## Features

- Interactive terminal chat
- OpenRouter chat model integration
- Tool calling for server status, logs, and restarts
- Operator approval prompt before every restart
- Simulated inventory for eight server nodes

## Requirements

- Python 3
- An OpenRouter API key
- Packages in `requirements.txt`

## Setup

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Create `.env` from the example and set the API key:

```bash
cp .env.example .env
```

Configure:

```dotenv
OPENROUTER_API_KEY=your-openrouter-api-key
OPENROUTER_CHAT_MODEL=openrouter/free
```

`OPENROUTER_CHAT_MODEL` is optional and defaults to `openrouter/free`.

## Run

```bash
python it_support_agent.py
```

Type an IT support request at the `You:` prompt. Enter `quit`, `exit`, or `q`
to stop the program.

Example requests:

- "Check the status of rest-api-02."
- "Get the logs for portal-02."
- "Restart the service on rest-api-02."

The CLI allows up to two questions. It prints a tracking ID before each model
tool-processing pass.

## Available tools

The chat model can request these tools:

| Tool | Parameters | Behavior |
| --- | --- | --- |
| `get_server_stats` | `server_id` | Returns CPU, memory, application status, role, and services |
| `get_server_logs` | `server_id` | Returns the simulated log entries for a server |
| `restart_service` | `server_id` | Prompts the operator for approval, then returns a simulated success message |

Unknown server IDs return no stats or an empty log list. The restart tool does
not validate or update the server inventory.

Restart requests require an explicit `y` or `yes` response:

```text
Approve simulated restart_service(server_id=rest-api-02)? [y/N]
```

## Simulated server inventory

| Server ID | Role | CPU | Memory | App status | Services |
| --- | --- | ---: | ---: | --- | --- |
| `haproxy-01` | haproxy | 22.4% | 48.1% | healthy | haproxy, nginx |
| `haproxy-02` | haproxy | 31.7% | 52.3% | healthy | haproxy, nginx |
| `rest-api-01` | rest-api | 41.2% | 63.0% | healthy | rest-api |
| `rest-api-02` | rest-api | 88.6% | 79.4% | degraded | rest-api |
| `rest-api-03` | rest-api | 37.5% | 58.2% | healthy | rest-api |
| `portal-01` | portal | 29.1% | 54.8% | healthy | portal |
| `portal-02` | portal | 73.8% | 84.2% | degraded | portal |
| `db-01` | database | 51.3% | 69.7% | healthy | database |
