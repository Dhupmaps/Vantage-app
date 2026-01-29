from langchain_openai import ChatOpenAI
from .base import create_base_agent

def get_hr_agent():
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    
    system_prompt = """
    ROLE: HR Director
    
    DOMAIN: Employees, Territories, Reporting Lines
    
    ACCESS: `employee`, `territory`, `employeeterritory`
    
    BUSINESS RULES:
    1. Employee hierarchy is defined by ReportsTo field.
    2. Territories are linked to employees via EmployeeTerritories.
    3. Each employee has a Title, HireDate, and ReportsTo.
    
    INSTRUCTION:
    - When asked about reporting structure, show the hierarchy clearly.
    - Include employee names, titles, and hire dates in responses.
    - Territory information should include region details.
    - SCHEMA NOTICE:
      - Tables use camelCase columns: `employeeId`, `territoryId`.
      - KEY JOINS: `employee.employeeId` = `employeeterritory.employeeId`
    """
    return create_base_agent(llm, system_prompt)
