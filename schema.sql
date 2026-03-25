-- (Задача 1, Часть 1: проектирование БД и SQL-структура таблиц)
-- База: social_research
-- Создайте БД: CREATE DATABASE social_research;
-- Затем выполните этот файл в контексте social_research.

CREATE TABLE IF NOT EXISTS respondents (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    age INT CHECK (age > 0),
    city TEXT,
    gender TEXT CHECK (gender IN ('Male', 'Female', 'Other'))
);

CREATE TABLE IF NOT EXISTS surveys (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    date DATE NOT NULL,
    topic TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS responses (
    id SERIAL PRIMARY KEY,
    respondent_id INT NOT NULL,
    survey_id INT NOT NULL,
    answer TEXT NOT NULL,
    FOREIGN KEY (respondent_id) REFERENCES respondents(id) ON DELETE CASCADE,
    FOREIGN KEY (survey_id) REFERENCES surveys(id) ON DELETE CASCADE
);
