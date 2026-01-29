from langchain.agents import create_openai_tools_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

from ..tools import get_sql_tools

def create_base_agent(llm, system_prompt: str):
    """
    Factory function to create a standardized, tool-equipped agent.
    """
    tools = get_sql_tools()
    
    # Enhanced prompt structure for consistency
    full_prompt = (
        f"{system_prompt}\n\n"
        "You have access to a SQL database. "
        "Use the tools provided to answer the question. "
        "If you cannot answer, admit it. Do not hallucinate data.\n"
        "SAFEGUARD: You must ALWAYS use `LIMIT 5` for any queries returning multiple rows.\n"
        "Do not `SELECT *` without a limit."
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", full_prompt),
        MessagesPlaceholder(variable_name="messages"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])
    
    agent = create_openai_tools_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
