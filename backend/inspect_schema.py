
import os
import sys
from sqlalchemy import inspect

# Add parent directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database import get_db

def inspect_schema():
    print("Inspecting schema...")
    try:
        db = get_db()
        inspector = inspect(db._engine)
        
        with open("backend/schema_info.txt", "w") as f:
            for table in ["salesorder", "customer", "orderdetail", "shipper"]:
                f.write(f"\nTable: {table}\n")
                try:
                    columns = inspector.get_columns(table)
                    col_names = [col['name'] for col in columns]
                    f.write(f"  Columns: {col_names}\n")
                except Exception as e:
                    f.write(f"  Error inspecting table: {e}\n")
        print("Schema info written to backend/schema_info.txt")
                
    except Exception as e:
        print(f"Inspection failed: {e}")

if __name__ == "__main__":
    inspect_schema()
