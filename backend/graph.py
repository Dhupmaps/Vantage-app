import functools
import operator
import json
from typing import Annotated, List, TypedDict
from langchain_core.messages import BaseMessage, AIMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import StateGraph, END
from .agents import get_sales_agent, get_inventory_agent, get_hr_agent, get_forecast_agent

# State Definition
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], operator.add]
    next: str

def agent_node(state, agent, name):
    result = agent.invoke({"messages": state["messages"]})
    return {"messages": [AIMessage(content=result["output"], name=name)]}

def build_graph():
    # Initialize Agents
    sales = get_sales_agent()
    inventory = get_inventory_agent()
    hr = get_hr_agent()
    forecast = get_forecast_agent()
    
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    
    members = ["Sales_Analyst", "Inventory_Manager", "HR_Director", "Forecast_Analyst"]
    
    # Advanced Routing Prompt
    system_prompt = (
        "You are the Vantage System Supervisor. "
        "Your goal is to route the user request to the correct specialist."
        "\n\n"
        "SPECIALISTS:\n"
        "- Sales_Analyst: Revenue, orders, customers.\n"
        "- Inventory_Manager: Products, stock, suppliers.\n"
        "- HR_Director: Employees, territories, reporting lines.\n"
        "- Forecast_Analyst: Future-looking questions (next week/month/quarter), forecasts, projections.\n"
        "\n"
        "PROTOCOL:\n"
        "1. Select the next worker to act.\n"
        "2. If the worker has answered the question completely, select FINISH."
    )
    
    options = ["FINISH"] + members
    
    # Create tool definition for routing
    from langchain_core.pydantic_v1 import BaseModel, Field
    from typing import Literal

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="messages"),
        ("system", "Given the conversation above, who should act next? or FINISH?"),
    ]).partial(options=str(options), members=", ".join(members))

    def supervisor_chain(state):
        result = prompt.invoke(state)
        # Use bind_tools instead of bind_functions
        # Note: We use a simple dict for tool definition to avoid Pydantic Literal issues at runtime if options are dynamic
        tool_def = {
            "type": "function",
            "function": {
                "name": "route",
                "description": "Select the next role.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "next": {
                            "type": "string",
                            "enum": options,
                            "description": "The next role to act."
                        }
                    },
                    "required": ["next"],
                },
            },
        }
        
        response = llm.bind_tools([tool_def], tool_choice="route").invoke(result.messages)
        
        # Parse tool calls
        tool_calls = response.tool_calls
        if tool_calls:
            next_action = tool_calls[0]["args"]["next"]
        else:
            # Fallback if no tool call
            next_action = "FINISH"
        return {"next": next_action, "messages": state["messages"]}

    workflow = StateGraph(AgentState)
    workflow.add_node("Supervisor", supervisor_chain)
    workflow.add_node("Sales_Analyst", functools.partial(agent_node, agent=sales, name="Sales_Analyst"))
    workflow.add_node("Inventory_Manager", functools.partial(agent_node, agent=inventory, name="Inventory_Manager"))
    workflow.add_node("HR_Director", functools.partial(agent_node, agent=hr, name="HR_Director"))
    workflow.add_node("Forecast_Analyst", functools.partial(agent_node, agent=forecast, name="Forecast_Analyst"))

    for member in members:
        workflow.add_edge(member, "Supervisor")

    def route_next(state):
        next_action = state.get("next", "FINISH")
        # Map the action to the correct node or END
        if next_action == "FINISH":
            return END
        return next_action

    workflow.add_conditional_edges(
        "Supervisor",
        route_next,
        {
            "Sales_Analyst": "Sales_Analyst",
            "Inventory_Manager": "Inventory_Manager",
            "HR_Director": "HR_Director",
            "Forecast_Analyst": "Forecast_Analyst",
            END: END
        }
    )
    workflow.set_entry_point("Supervisor")

    return workflow.compile()
