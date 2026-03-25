import csv
import psycopg2

# Параметры подключения к PostgreSQL
HOST = "localhost"
PORT = "5432"
DBNAME = "sociology_survey"
USER = "postgres"
PASSWORD = "123"

def clean(s: str) -> str:
    if s is None:
        return ""
    return s.replace("\x00", "").replace("\ufeff", "").strip()


def sync_sequence(cursor, table: str, column: str = "id") -> None:
    cursor.execute(
        f"""
        SELECT setval(
            pg_get_serial_sequence(%s, %s),
            COALESCE((SELECT MAX({column}) FROM {table}), 1),
            true
        );
        """,
        (table, column),
    )


def load_respondents(cursor, csv_path: str) -> int:
    rows = []
    with open(csv_path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f)
        next(reader, None)  # пропускаем заголовок
        for row in reader:
            if not row or len(row) < 5:
                continue

            if clean(row[0]).lower() == "id":
                continue

            try:
                respondent_id = int(clean(row[0]))
                age = int(clean(row[2]))
            except ValueError:
                continue

            name = clean(row[1])
            city = clean(row[3])
            gender = clean(row[4])
            rows.append((respondent_id, name, age, city, gender))

    cursor.executemany(
        """
        INSERT INTO respondents (id, name, age, city, gender)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (id) DO NOTHING;
        """,
        rows,
    )
    return len(rows)


def load_surveys(cursor, csv_path: str) -> int:
    rows = []
    with open(csv_path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f)
        next(reader, None)  # пропускаем заголовок
        for row in reader:
            if not row or len(row) < 4:
                continue

            if clean(row[0]).lower() == "id":
                continue

            try:
                survey_id = int(clean(row[0]))
            except ValueError:
                continue

            name = clean(row[1])
            date = clean(row[2])
            topic = clean(row[3])
            rows.append((survey_id, name, date, topic))

    cursor.executemany(
        """
        INSERT INTO surveys (id, name, date, topic)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (id) DO NOTHING;
        """,
        rows,
    )
    return len(rows)


def load_responses(cursor, csv_path: str) -> int:
    rows = []
    with open(csv_path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f)
        next(reader, None)  # пропускаем заголовок
        for row in reader:
            if not row or len(row) < 4:
                continue

            if clean(row[0]).lower() == "id":
                continue

            try:
                response_id = int(clean(row[0]))
                respondent_id = int(clean(row[1]))
                survey_id = int(clean(row[2]))
            except ValueError:
                continue

            answer = clean(row[3])
            rows.append((response_id, respondent_id, survey_id, answer))

    cursor.executemany(
        """
        INSERT INTO responses (id, respondent_id, survey_id, answer)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (id) DO NOTHING;
        """,
        rows,
    )
    return len(rows)


def main():
    conn = psycopg2.connect(
        host=HOST,
        port=PORT,
        dbname=DBNAME,
        user=USER,
        password=PASSWORD,
    )
    cursor = conn.cursor()

    # Создаем таблицы, если их нет
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS respondents (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            age INT CHECK (age > 0),
            city TEXT,
            gender TEXT CHECK (gender IN ('Male', 'Female', 'Other'))
        );
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS surveys (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            date DATE NOT NULL,
            topic TEXT NOT NULL
        );
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS responses (
            id SERIAL PRIMARY KEY,
            respondent_id INT NOT NULL REFERENCES respondents(id) ON DELETE CASCADE,
            survey_id INT NOT NULL REFERENCES surveys(id) ON DELETE CASCADE,
            answer TEXT NOT NULL
        );
    """)
    conn.commit()

    respondents_count = load_respondents(cursor, "respondents.csv")
    surveys_count = load_surveys(cursor, "surveys.csv")
    responses_count = load_responses(cursor, "responses.csv")

    sync_sequence(cursor, "respondents")
    sync_sequence(cursor, "surveys")
    sync_sequence(cursor, "responses")
    conn.commit()

    cursor.close()
    conn.close()
    print("Готово: данные загружены.")
    print(f"respondents: {respondents_count}")
    print(f"surveys: {surveys_count}")
    print(f"responses: {responses_count}")


if __name__ == "__main__":
    main()
