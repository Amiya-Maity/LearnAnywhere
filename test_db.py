from sqlalchemy import text
from app.db.session import engine

def test_connection():
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ Database connection SUCCESSFUL!")
            print("Result:", result.scalar())
    except Exception as e:
        print("❌ Connection FAILED!")
        print("Error:", e)

if __name__ == "__main__":
    test_connection()