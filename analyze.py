"""
(Задача 1, Часть 4: анализ данных — гистограмма возрастов, популярные ответы)
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd


def normalize_answers(series: pd.Series) -> pd.Series:
    # Приводим ответы к единому виду, чтобы одинаковые фразы не дробились.
    return (
        series.astype(str)
        .str.replace("\ufeff", "", regex=False)
        .str.strip()
        .str.lower()
    )


def plot_top_answers_from_csv(csv_path: str = "responses.csv") -> None:
    df = pd.read_csv(csv_path, encoding="utf-8")
    if "answer" not in df.columns:
        print("В responses.csv нет столбца 'answer'.")
        return
    if df.empty:
        print("responses.csv пуст: нечего строить.")
        return

    top_answers = normalize_answers(df["answer"]).value_counts().head(10)
    if top_answers.empty:
        print("В responses.csv нет валидных ответов для графика.")
        return

    plt.figure(figsize=(10, 5))
    top_answers.plot(kind="bar", color="mediumseagreen")
    plt.xlabel("Ответ")
    plt.ylabel("Частота")
    plt.title("Топ-10 популярных ответов (из responses.csv)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.show()


def plot_age_distribution_from_csv(csv_path: str = "respondents.csv") -> None:
    df = pd.read_csv(csv_path, encoding="utf-8")
    if "age" not in df.columns:
        print("В respondents.csv нет столбца 'age'.")
        return
    if df.empty:
        print("respondents.csv пуст: нечего строить.")
        return

    ages = pd.to_numeric(df["age"], errors="coerce").dropna()
    if ages.empty:
        print("В respondents.csv нет корректных возрастов.")
        return

    plt.figure(figsize=(8, 5))
    plt.hist(ages, bins=8, color="skyblue", edgecolor="black")
    plt.xlabel("Возраст")
    plt.ylabel("Количество ответов")
    plt.title("Распределение возраста (из respondents.csv)")
    plt.tight_layout()
    plt.show()


def main() -> None:
    plot_top_answers_from_csv("responses.csv")
    plot_age_distribution_from_csv("respondents.csv")


if __name__ == "__main__":
    main()
