import os
import psycopg2
from dotenv import load_dotenv
import socket
import requests

# Load environment variables
load_dotenv()

def test_network_connectivity():
    """Test basic network connectivity to Render"""
    try:
        print("🌐 Testing internet connectivity...")
        response = requests.get("https://www.google.com", timeout=5)
        print("✅ Internet connection is working")
        return True
    except:
        print("❌ No internet connection")
        return False

def test_host_reachability(host, port=5432):
    """Test if we can reach the database host"""
    print(f"🔍 Testing connectivity to {host}:{port}...")
    
    try:
        socket.setdefaulttimeout(10)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex((host, port))
        sock.close()
        
        if result == 0:
            print(f"✅ Host {host}:{port} is reachable")
            return True
        else:
            print(f"❌ Cannot connect to {host}:{port} - Error code: {result}")
            return False
    except Exception as e:
        print(f"❌ Network error: {e}")
        return False

def test_database_connection_with_timeout():
    """Test connection to Render PostgreSQL database with timeout"""
    
    database_url = os.getenv("DATABASE_URL")
    
    if not database_url:
        print("❌ DATABASE_URL not found in environment variables")
        return False
    
    # Parse the database URL
    if "postgresql://" in database_url:
        url_parts = database_url.replace("postgresql://", "").split("@")
        if len(url_parts) == 2:
            credentials = url_parts[0]
            host_db = url_parts[1]
            host = host_db.split("/")[0].split(":")[0]
            
            print(f"🔍 Database host: {host}")
            
            # Test network connectivity first
            if not test_network_connectivity():
                return False
            
            # Test host reachability
            if not test_host_reachability(host):
                return False
    
    print(f"🔍 Testing database connection with 30-second timeout...")
    
    try:
        # Add connection timeout parameters
        conn = psycopg2.connect(
            database_url,
            connect_timeout=30,
            options="-c statement_timeout=30000"
        )
        cursor = conn.cursor()
        
        # Test basic query with timeout
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        
        print("✅ Database connection successful!")
        print(f"📊 PostgreSQL version: {version[0]}")
        
        cursor.close()
        conn.close()
        
        print("🎉 Database connection test passed!")
        return True
        
    except psycopg2.OperationalError as e:
        if "timeout" in str(e).lower():
            print("❌ Connection timed out - Database might be sleeping or unreachable")
            print("💡 Suggestion: Check your Render dashboard to see if the database is active")
        else:
            print(f"❌ Database connection failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Detailed Database Connection Test...")
    print("=" * 60)
    
    success = test_database_connection_with_timeout()
    
    print("=" * 60)
    if success:
        print("✅ Database is ready for your FastAPI application!")
    else:
        print("❌ Database connection failed.")
        print("\n🔧 Troubleshooting steps:")
        print("1. Check your Render dashboard - is the database active?")
        print("2. Verify the DATABASE_URL in your .env file")
        print("3. Check if your database has IP restrictions")
        print("4. Try accessing the database from Render's web console")