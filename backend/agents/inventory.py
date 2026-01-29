from langchain_openai import ChatOpenAI
from .base import create_base_agent

def get_inventory_agent():
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    
    system_prompt = """
    ROLE: Supply Chain Manager
    
    DOMAIN: Stock Levels, Products, Suppliers
    
    ACCESS: `product`, `supplier`, `category`
    
    BUSINESS RULES:
    1. Stock Valuation = UnitsInStock * UnitPrice
    2. Critical Stock = UnitsInStock < ReorderLevel
    3. Discontinued items (Discontinued = 1) cannot be reordered.
    
    INSTRUCTION:
    - If a user asks for 'products to order', exclude Discontinued items.
    - Always provide the Supplier Name when listing products.
    - SCHEMA NOTICE:
      - Tables use camelCase columns: `productId`, `supplierId`, `categoryId`, `unitPrice`.
      - KEY JOINS: `product.supplierId` = `supplier.supplierId`
    """
    return create_base_agent(llm, system_prompt)
