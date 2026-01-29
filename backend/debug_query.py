
import os
import sys
from langchain_core.messages import HumanMessage

# Add parent directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.main import get_graph

def debug_query():
    query = "Show me the top 5 customers by revenue"
    print(f"Running debug query: '{query}'")
    
    initial_state = {
        "messages": [HumanMessage(content=query)],
        "next": ""
    }
    
    try:
        # Run graph with higher recursion limit
        graph = get_graph()
        result = graph.invoke(initial_state, config={"recursion_limit": 25})
        
        print("\n--- Execution Finished ---")
        print(f"Final 'next' state: {result.get('next')}")
        
        messages = result.get("messages", [])
        print(f"Total messages: {len(messages)}")
        
        for i, msg in enumerate(messages):
            print(f"\nMessage {i}: type={type(msg).__name__}, name={getattr(msg, 'name', 'N/A')}")
            content = getattr(msg, 'content', '')
            # Truncate long content
            if len(content) > 500:
                print(f"Content: {content[:500]}...")
            else:
                print(f"Content: {content}")
                
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                 print(f"Tool Calls: {msg.tool_calls}")
                 
    except Exception as e:
        print(f"Execution crashed: {e}")

if __name__ == "__main__":
    debug_query()
