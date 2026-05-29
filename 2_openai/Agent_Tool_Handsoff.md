# Multi-Agent Orchestration System with OpenAI Agents SDK

This project demonstrates a production-ready Multi-Agent system using the **OpenAI Agents SDK** and **Python Asyncio**. It features a central routing hub that handles dynamic agent **Handoffs** alongside specialized **Function Tools** to execute real-time external actions.

## 📌 Architecture Overview

1. **Main_Router**: The frontline entry point. It evaluates user intent and leverages **Handoff Tools** (`agent.as_tool()`) to seamlessly transfer conversation control to the correct domain expert.
2. **USA_Agent**: A specialized agent handling queries about the United States.
3. **India_Agent**: A specialized agent handling queries about India. It is uniquely equipped with a **Function Tool** (`@function_tool`) to pull live regional data.

```text
               ┌────────────────┐
               │   User Query   │
               └───────┬────────┘
                       │
                       ▼
             ┌────────────────────┐
             │    Main_Router     │
             └─┬────────────────┬─┘
               │                │
      (Handoff Tool)       (Handoff Tool)
               │                │
               ▼                ▼
       ┌──────────────┐  ┌──────────────┐
       │  USA_Agent   │  │ India_Agent  │
       └──────────────┘  └──────┬───────┘
                                │
                         (Function Tool)
                                │
                                ▼
                     ┌────────────────────┐
                     │ fetch_india_weather│
                     └────────────────────┘
```

---

## 🛠️ Installation & Setup

1. **Install Dependencies**
   Install the necessary libraries including `nest_asyncio` for environment compatibility (e.g., Jupyter Notebooks):
   ```bash
   pip install openai-agents python-dotenv nest_asyncio
   ```

2. **Configure Environment Variables**
   Create a `.env` file in your root folder:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

---

## 💻 Full System Implementation (`main.py`)

```python
import asyncio
import os
import nest_asyncio
from dotenv import load_dotenv
from agents import Agent, Runner, function_tool

# Initialize environment configuration
load_dotenv()
nest_asyncio.apply()

# =====================================================================
# 1. DEFINE FUNCTION TOOLS (Deterministic Logic / Real-Time Data Lookup)
# =====================================================================
@function_tool
def fetch_india_weather(city_name: str) -> str:
    """
    Fetches real-time weather details for any city located inside India.
    Use this tool whenever the user specifically asks about temperatures or weather in India.
    """
    # Normalized lookup mapping simulating a live API/Database request
    mock_weather_db = {
        "new delhi": "42°C, Sunny with clear skies. Heatwave alert active.",
        "mumbai": "31°C, Humid with light monsoon showers incoming.",
        "bengaluru": "24°C, Pleasant breeze with scattered clouds."
    }
    
    city_key = city_name.strip().lower()
    return mock_weather_db.get(
        city_key, 
        f"Weather data for '{city_name}' is currently unavailable in the Indian region database."
    )

# =====================================================================
# 2. DEFINE SYSTEM SPECIALIST AGENTS
# =====================================================================
india_expert = Agent(
    name="India_Agent",
    instructions=(
        "You are an expert AI agent specialized in everything related to India. "
        "Answer questions accurately using Indian cultural and political context. "
        "If asked about weather or temperatures in an Indian city, always use the 'fetch_india_weather' tool."
    ),
    model="gpt-4o-mini",
    tools=[fetch_india_weather]  # Attaching the function tool to this agent
)

usa_expert = Agent(
    name="USA_Agent",
    instructions=(
        "You are an expert AI agent specialized in everything related to the United States of America. "
        "Answer questions accurately using American historical and geographic context."
    ),
    model="gpt-4o-mini"
)

# =====================================================================
# 3. CONVERT AGENTS TO HANDOFF TOOLS FOR THE ROUTER
# =====================================================================
description_text = "Call this tool immediately if the user is asking about"

handoff_to_india = india_expert.as_tool(
    tool_name="handoff_to_india_agent",
    tool_description=f"{description_text} India, Bollywood, Indian cities, cricket, or regional weather."
)

handoff_to_usa = usa_expert.as_tool(
    tool_name="handoff_to_usa_agent",
    tool_description=f"{description_text} the USA, Hollywood, American states, history, or baseball."
)

# =====================================================================
# 4. INITIALIZE FRONT-END ROUTER AGENT
# =====================================================================
main_router = Agent(
    name="Main_Router",
    instructions=(
        "You are the master routing agent. Evaluate the user's prompt. "
        "Execute the appropriate handoff tool based on the country referenced. "
        "Do not attempt to answer the user's question yourself."
    ),
    tools=[handoff_to_india, handoff_to_usa],
    model="gpt-4o-mini"
)

# =====================================================================
# 5. ORCHESTRATION PIPELINE RUNNER
# =====================================================================
async def execute_query(user_prompt: str) -> None:
    print(f"\n🚀 [USER INPUT]: \"{user_prompt}\"")
    print("=" * 60)
    
    # The Runner natively handles the handshake switching logic
    result = await Runner.run(starting_agent=main_router, input=user_prompt)
    
    print(f"📦 [FINAL RESPONSE]:\n{result.final_output}\n")

async def main():
    # Scenario A: Triggers pure Agent Handoff to USA Expert
    await execute_query("How many states make up the United States?")
    
    # Scenario B: Triggers Agent Handoff -> India Expert -> Internal Function Tool Exec
    await execute_query("What is the current temperature condition in New Delhi right now?")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🔍 How It Works under the Hood

### The Handoff Logic (`Agent.as_tool()`)
When you pass a query like *"How many states make up the United States?"*, the `Main_Router` realizes it cannot answer the question itself but finds `handoff_to_usa_agent`. It triggers the tool, which shifts the entire execution context over to `USA_Agent`.

### The Function Tool Logic (`@function_tool`)
When a query like *"What is the weather in New Delhi?"* arrives, a multi-step sequence occurs:
1. `Main_Router` hands off execution context directly to the `India_Agent`.
2. `India_Agent` reads the prompt, reviews its tools list, and executes the local Python function `fetch_india_weather(city_name="New Delhi")`.
3. The function returns raw text (`"42°C, Sunny..."`) back to the `India_Agent`.
4. `India_Agent` reads that data and summarizes it into a natural, conversational response for the end-user.
