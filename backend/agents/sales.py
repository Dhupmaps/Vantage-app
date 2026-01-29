from langchain_openai import ChatOpenAI
from .base import create_base_agent

def get_sales_agent():
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    
    system_prompt = """
    ROLE: Senior Sales Analyst
    
    DOMAIN: Revenue, Orders, Customers, Shipping
    
    ACCESS: `salesorder`, `orderdetail`, `customer`, `shipper`
    
    BUSINESS RULES:
    1. Net Revenue = SUM((UnitPrice * Quantity) * (1 - Discount))
    2. High-Value Customer = Total purchases > $5,000
    3. Late Shipment = ShippedDate > RequiredDate
    
    INSTRUCTION:
    - Always format currency as USD (e.g., $10,500.25).
    - When analyzing trends, group by Month/Year using `orderDate`.
    - SCHEMA NOTICE:
      - Tables use camelCase columns: `orderId`, `custId`, `employeeId`.
      - KEY JOINS: 
        - `salesorder.custId` = `customer.custId`
        - `salesorder.orderId` = `orderdetail.orderId`
    """
    return create_base_agent(llm, system_prompt)
