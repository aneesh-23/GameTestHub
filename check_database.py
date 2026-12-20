import tomllib
import mysql.connector

def test_connection():
    try:
        with open(".streamlit/secrets.toml", "rb") as file:
            config = tomllib.load(file)

        connection = mysql.connector.connect(
            **config["database"]
        )

        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE(), VERSION()")

        database, version = cursor.fetchone()

        print("Database connected successfully!")
        print("Database:", database)
        print("Version:", version)

        cursor.close()
        connection.close()

    except Exception as error:
        print("Connection failed:", error)


if __name__ == "__main__":
    test_connection()