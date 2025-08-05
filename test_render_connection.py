import os
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_database_connection():
    """Test connection to Render PostgreSQL database"""
    
    database_url = os.getenv("DATABASE_URL")
    
    if not database_url:
        print("❌ DATABASE_URL not found in environment variables")
        return False
    
    print(f"🔍 Testing connection to: {database_url.split('@')[1] if '@' in database_url else 'Hidden URL'}")
    
    try:
        # Test connection
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor()
        
        # Test basic query
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        
        print("✅ Database connection successful!")
        print(f"📊 PostgreSQL version: {version[0]}")
        
        # Test if we can create a simple table (and drop it)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS connection_test (
                id SERIAL PRIMARY KEY,
                test_message TEXT
            );
        """)
        
        cursor.execute("INSERT INTO connection_test (test_message) VALUES ('Connection test successful');")
        cursor.execute("SELECT * FROM connection_test WHERE test_message = 'Connection test successful';")
        result = cursor.fetchone()
        
        if result:
            print("✅ Database read/write operations successful!")
        
        # Clean up test table
        cursor.execute("DROP TABLE IF EXISTS connection_test;")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("🎉 All database tests passed!")
        return True
        
    except psycopg2.Error as e:
        print(f"❌ Database connection failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Testing Render PostgreSQL Database Connection...")
    print("=" * 50)
    
    success = test_database_connection()
    
    print("=" * 50)
    if success:
        print("✅ Database is ready for your FastAPI application!")
    else:
        print("❌ Please check your database configuration and try again.")