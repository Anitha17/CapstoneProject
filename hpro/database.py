import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Anitha@2004",
        database="disease_prediction"
    )


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100),
        email VARCHAR(100) UNIQUE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INT AUTO_INCREMENT PRIMARY KEY,
        disease VARCHAR(50),
        prediction VARCHAR(50),
        probability FLOAT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


def insert_record(user, disease, prediction, prob, risk):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO history (user_name, disease, prediction, probability, risk_level) VALUES (%s,%s,%s,%s,%s)",
        (user, disease, prediction, prob, risk)
    )

    conn.commit()
    conn.close()