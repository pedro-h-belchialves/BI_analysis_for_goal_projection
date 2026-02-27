import os
from typing import List, Tuple

import mysql.connector
import matplotlib.pyplot as plt
from dotenv import load_dotenv



# CONFIG

def load_database_config() -> dict:
    load_dotenv()

    return {
        "host": os.getenv("DB_HOST"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "database": os.getenv("DB_DATABASE"),
        "port": int(os.getenv("DB_PORT")),
    }


def get_connection(config: dict):
    print("Conectando ao banco...")
    return mysql.connector.connect(**config)



# QUERY - DB

def fetch_seasonality_data(conn) -> List[Tuple[int, float]]:
    query = """
    WITH clinic_months AS (
        SELECT 
            company_id,
            month,
            SUM(goal_achieved) AS total_mes
        FROM goals
        WHERE goal_achieved IS NOT NULL
          AND goal_achieved >= 100
          AND year <= 2025
        GROUP BY company_id, month
    ),

    clinic_average AS (
        SELECT
            company_id,
            AVG(total_mes) AS media_anual
        FROM clinic_months
        GROUP BY company_id
    )

    SELECT
        cm.month,
        AVG(cm.total_mes / ca.media_anual) AS indice_sazonal,
        SUM(cm.total_mes) as total_ano
    FROM clinic_months cm
    JOIN clinic_average ca 
        ON cm.company_id = ca.company_id
    GROUP BY cm.month
    ORDER BY cm.month;
    """

    cursor = conn.cursor(dictionary=True)
    cursor.execute(query)
    results = cursor.fetchall()

    return [(row["month"], float(row["indice_sazonal"])) for row in results]



# RULES

def calculate_increase_rate() -> float:
    return 0.2765 + (30 / 12)


def project_seasonal_values(
    months: List[int],
    indices: List[float],
    total_projected: float
) -> List[float]:

    projected = []

    for i in range(12):
        increase = (indices[i] / 10) / 3
        value = total_projected * increase
        projected.append(value)
        print(f"Mês {months[i]} com {increase:.2f}%: {value:.2f}")

    return projected


def calculate_maturity_curve(initial: float = 0.75) -> List[float]:
    maturity = []
    current = initial

    for _ in range(12):
        maturity.append(current)
        current = min(1, current + 0.05)

    print("Maturidade:", maturity)
    return maturity


def normalize_weights(indices: List[float], maturity: List[float]) -> List[float]:
    weights = []

    for i in range(12):
        weight = indices[i] * maturity[i]
        weights.append(weight)

    total_weight = sum(weights)
    print("Soma dos pesos:", total_weight)

    normalized = [(w * 12) / total_weight for w in weights]
    print("Pesos normalizados:", normalized)

    return normalized


def project_monthly_values(
    total_projected: float,
    normalized_weights: List[float]
) -> List[float]:

    base_monthly = total_projected / 12
    monthly_projection = []

    for weight in normalized_weights:
        monthly_projection.append(base_monthly * weight)

    return monthly_projection



# CREATE GRAPHS

def plot_results(
    months: List[int],
    projection_weighted: List[float],
    projection_raw: List[float]
):
    plt.figure(figsize=(12, 6))

    plt.plot(months, projection_weighted)
    plt.plot(months, projection_raw)

    plt.xlabel("Mês")
    plt.ylabel("Índice Sazonal de 2025")
    plt.title("Sazonalidade em 2025")
    plt.show()


# MAIN

def main():
    config = load_database_config()
    conn = get_connection(config)

    seasonality_data = fetch_seasonality_data(conn)

    months = [m[0] for m in seasonality_data]
    indices = [m[1] for m in seasonality_data]

    increase_rate = calculate_increase_rate()
    adjusted_indices = [i * increase_rate for i in indices]

    base_income = 100000
    total_projected = base_income * 1.30

    raw_projection = project_seasonal_values(
        months,
        adjusted_indices,
        total_projected
    )

    maturity = calculate_maturity_curve()
    normalized_weights = normalize_weights(adjusted_indices, maturity)

    monthly_projection = project_monthly_values(
        total_projected,
        normalized_weights
    )

    print("Esperado:", total_projected)
    print("Total:", sum(monthly_projection))

    plot_results(months, monthly_projection, raw_projection)


if __name__ == "__main__":
    main()