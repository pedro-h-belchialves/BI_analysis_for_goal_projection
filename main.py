import mysql.connector
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import os


load_dotenv()

db_host = os.getenv("DB_HOST")
db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_database = os.getenv("DB_DATABASE")
db_port = os.getenv("DB_PORT")

DB_CONFIG = {
    "host": db_host,
    "user": db_user,
    "password": db_password,
    "database": db_database,
    "port": int(db_port)
}


print("Conectando ao banco...")

conn = mysql.connector.connect(**DB_CONFIG)

cursor = conn.cursor(dictionary=True)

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
cursor.execute(query)
results = cursor.fetchall()

months = []

for row in results:
    month = row["month"]
    indice = float(row["indice_sazonal"])
    months.append((month, indice))

for month, indice in months:
    increase_rate = 0.2765 + (30 / 12)

meses = [ m[0] for m in months]
indices = [ m[1] *   increase_rate for m in months ]


## TESTE COM VALORES
income_value = 100000
result = income_value * 1.30

valor_projetado_sazional = []


for i in range(12):
    increase = (indices[i] / 10) / 3
    valor_projetado_sazional.append(((result * increase) )  )
    print( f" Mês {meses[i]} com {increase:.2f}%: {(valor_projetado_sazional[i]):.2f}")

maturidade = []
maturidade_inicial = 0.75

for i in range(12):
    maturidade.append(maturidade_inicial)
    if maturidade_inicial >= 1:
        maturidade_inicial = 1
    else:
        maturidade_inicial += 0.05

print("Maturidade: ", maturidade)
pesos = []

for i in range(12):
    peso = indices[i] * maturidade[i]
    pesos.append(peso)
    print(f"Mês {meses[i]}: {peso}")

soma_pesos = sum(pesos)

print("Soma dos pesos: ", soma_pesos)

pesos_normalizados = [(p * 12) / soma_pesos for p in pesos]

print("Pesos normalizados: ", pesos_normalizados)

valor_projetado_mensal = []

base_mensal = result / 12

for i in range(12):
    valor = base_mensal * pesos_normalizados[i]
    valor_projetado_mensal.append(valor)

print("Esperado:", result)
print("Total:", sum(valor_projetado_mensal))


plt.figure(figsize=(12, 6))

# indices sazonais e maturidade do cliente - dados brutos 
# plt.plot(meses, indices)
# plt.plot(meses, maturidade)

# pesos e pesos normalizados -> maturidade + sazonalidade
# plt.plot(meses, pesos)
# plt.plot(meses, pesos_normalizados)

# simulação com o crescimento de 30% tendo 100000 como base
plt.plot(meses, valor_projetado_mensal)
plt.plot(meses, valor_projetado_sazional)
plt.xlabel("Mês")
plt.ylabel("Índice Sazonal de 2025")
plt.title("Sazonalidade em 2025")
plt.show()

