"""
Migration script to create api_keys table
Run this once to add API key support to your database
"""
from sqlalchemy import create_engine, text
from app.core.config import settings

def migrate():
    engine = create_engine(settings.DATABASE_URL)
    
    with engine.connect() as conn:
        # Check if table exists
        result = conn.execute(text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_name='api_keys'
        """))
        
        if result.fetchone():
            print("[OK] Table 'api_keys' already exists")
            return
        
        # Create the table
        print("Creating 'api_keys' table...")
        conn.execute(text("""
            CREATE TABLE api_keys (
                id UUID PRIMARY KEY,
                user_id UUID NOT NULL REFERENCES users(id),
                key_hash VARCHAR NOT NULL UNIQUE,
                name VARCHAR,
                is_active BOOLEAN NOT NULL DEFAULT TRUE,
                created_at TIMESTAMP NOT NULL DEFAULT NOW(),
                last_used_at TIMESTAMP
            )
        """))
        
        # Create indexes
        conn.execute(text("""
            CREATE INDEX ix_api_keys_user_id ON api_keys(user_id)
        """))
        conn.execute(text("""
            CREATE INDEX ix_api_keys_key_hash ON api_keys(key_hash)
        """))
        
        conn.commit()
        print("[OK] Migration complete!")

if __name__ == "__main__":
    migrate()
