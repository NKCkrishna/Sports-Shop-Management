from supabase import create_client, Client

SUPABASE_URL = "https://oxptdhubnyvxajpamodf.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im94cHRkaHVibnl2eGFqcGFtb2RmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NDgyMDY1MjksImV4cCI6MjA2Mzc4MjUyOX0.FBvOsXcJrPWbRmFoWNASS9uVXoGXE7AgDTW8JaVBL9A"

def get_client() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_KEY)
