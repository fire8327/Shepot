from .connection import get_connection

def init_db():
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id BIGINT PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                readings_balance INTEGER DEFAULT 0,
                total_readings INTEGER DEFAULT 0,
                referral_count INTEGER DEFAULT 0,
                referrer_id BIGINT,
                last_card_date DATE,
                last_active DATE DEFAULT CURRENT_DATE,
                created_at TIMESTAMP DEFAULT NOW()
            );

            CREATE TABLE IF NOT EXISTS readings_preview (
                id SERIAL PRIMARY KEY,
                user_id BIGINT REFERENCES users(user_id),
                reading_type TEXT,
                preview_text TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            );
        """)
        conn.commit()
    conn.close()