# %%
import pandas as pd
import numpy as np

df = pd.read_csv("../data/raw/vendas-por-fatura.csv", sep=",")
df
# %%
df.head()
# %%
df.info()
# %%
df.isnull().sum()
# %%
df.duplicated().sum()
# %%
df.rename(columns=
          {"N° da fatura": "num_fatura",
           "Data da fatura": "data", 
           "ID Cliente": "id_cliente", 
           "Quantidade": "quantidade_vend", 
           "Valor": "valor_gerado"
           }, inplace=True)
# %%
df
# %%
df.info()
# %%
df["data"] = pd.to_datetime(df["data"])
df["valor_gerado"] = df["valor_gerado"].str.replace(",", ".").astype(float)

# %%
df.info()

# %%
df.head()

# %%
df["id_cliente"].isnull().sum()

# %%
df["id_cliente"] = df["id_cliente"].astype(str).str.strip()
# %%
df["id_cliente"] = df["id_cliente"].replace(["", "NULL", "NaN", "nan", "none"], np.nan)
# %%
df["id_cliente"].isnull().sum() 
# %%
df["id_cliente"] = df["id_cliente"].fillna("0")
# %%
df["id_cliente"].isnull().sum()
# %%
df.info()
# %%
df["id_cliente"] = df["id_cliente"].astype(float)
# %%
df.info()
# %%
df["tipo_fatura"] = df["num_fatura"].astype(str).str.startswith("C").map(
    {True: "cancelamento",
     False: "venda"}
)
# %%
df.head()
# %%
condicoes = [
    df["quantidade_vend"] > 0,
    df["quantidade_vend"] < 0,
    df["quantidade_vend"] == 0
]
status = ["entregue", "devolvido", "indefinido"]

df["status_venda"] = np.select(condicoes, status, default="indefinido")
# %%
df.head()
# %%
df["País"].value_counts()
# %%
df["País"] = df["País"].str.replace("EIRE", "Ireland")
df["País"] = df["País"].str.replace("RSA", "South Africa")
# %%
df["País"].value_counts()
# %%
df[["quantidade_vend", "valor_gerado"]].describe()
# %%
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(12, 6))

df.boxplot(column="quantidade_vend", ax=axes[0])
axes[0].set_title("Quantidade vendida")

df.boxplot(column="valor_gerado", ax=axes[1])
axes[1].set_title("Valor gerado")

plt.tight_layout()
plt.show()
# %%
fig, axes = plt.subplots(1, 2, figsize=(12, 6))

q_low = df["quantidade_vend"].quantile(0.05)
q_high = df["quantidade_vend"].quantile(0.95)
v_low = df["valor_gerado"].quantile(0.05)
v_high = df["valor_gerado"].quantile(0.95)

df_viz = df[
    (df["quantidade_vend"].between(q_low, q_high)) &
    (df["valor_gerado"].between(v_low, v_high))
]

df_viz.boxplot(column="quantidade_vend", ax=axes[0])
axes[0].set_title("Quantidade vendida (5% a 95%)")

df_viz.boxplot(column="valor_gerado", ax=axes[1])
axes[1].set_title("Valor gerado (5% a 95%)")

plt.tight_layout()
plt.show()
# %%
df[df["quantidade_vend"].abs() > 10000]
# %%
df["num_fatura"].duplicated().sum()
# %%
df[df["num_fatura"].duplicated(keep=False)].sort_values("num_fatura").head(20)
# %%
df_agrupado = df.groupby("num_fatura").agg(
    data=("data", "first"),
    id_cliente=("id_cliente", "first"),
    pais=("País", "first"),
    quantidade_total=("quantidade_vend", "sum"),
    valor_total=("valor_gerado", "sum"),
    tipo_fatura=("tipo_fatura", "first"),
).reset_index()
# %%
df_agrupado
# %%
df = df_agrupado
# %%
df
# %%
df_agrupado.info()
# %%
df.info()
# %%
condicoes = [
    df["quantidade_total"] > 0,
    df["quantidade_total"] < 0,
    df["quantidade_total"] == 0
]
status = ["entregue", "devolvido", "indefinido"]
 
df["status_venda"] = np.select(condicoes, status, default="indefinido")
# %%
df.info()
# %%
df.head()
# %%
df["status_venda"].value_counts()
# %%
df[
    df["data"].between("2020-12-01", "2021-12-09") &
    (df["status_venda"] == "entregue")
]["quantidade_total"].sum()
# %%
df[
    df["data"].between("2020-12-01", "2021-12-09") &
    (df["status_venda"] == "devolvido")
]["quantidade_total"].sum()

# %%
periodo = df[df["data"].between("2020-12-01", "2021-12-09")]

valor_arrecadado   = periodo[periodo["status_venda"] == "entregue"]["valor_total"].sum()
prejuizo_devolvido = periodo[periodo["status_venda"] == "devolvido"]["valor_total"].sum()

print(f"Valor arrecadado:    R$ {valor_arrecadado:,.2f}")
print(f"Prejuízo devolvidos: R$ {prejuizo_devolvido:,.2f}")
# %%
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

periodo = df[df["data"].between("2020-12-01", "2021-12-09")].copy()
periodo["mes"] = periodo["data"].dt.to_period("M")

entregues  = periodo[periodo["status_venda"] == "entregue"].groupby("mes")["id_cliente"].nunique()
devolvidos = periodo[periodo["status_venda"] == "devolvido"].groupby("mes")["id_cliente"].nunique()
fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(entregues.index.astype(str), entregues.values, marker="o", label="Entregues", color="steelblue", linewidth=2)
ax.plot(devolvidos.index.astype(str), devolvidos.values, marker="o", label="Devolvidos", color="tomato", linewidth=2)

ax.fill_between(entregues.index.astype(str), entregues.values, alpha=0.1, color="steelblue")
ax.fill_between(devolvidos.index.astype(str), devolvidos.values, alpha=0.1, color="tomato")

ax.set_title("Produtos Entregues vs Devolvidos por Mês", fontsize=14, fontweight="bold")
ax.set_xlabel("Mês")
ax.set_ylabel("Quantidade Total")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
ax.legend()
ax.grid(axis="y", linestyle="--", alpha=0.5)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
# %%
df_agrupado
# %%
clientes_recorrentes = df["id_cliente"].value_counts()
clientes_recorrentes = clientes_recorrentes[clientes_recorrentes > 1]
clientes_recorrentes
# %%
df_clientes = df[(df["id_cliente"] != 0.0) & (df["tipo_fatura"] == "venda")]
# %%
df_clientes.info()
# %%
df_rfm = df_clientes.groupby("id_cliente").agg(
    primeira_compra=("data", "min"),
    ultima_compra=("data", "max"),
    frequencia=("num_fatura", "count"),
    valor_total=("valor_total", "sum")
).reset_index()

df_rfm["recencia_dias"] = (df_clientes["data"].max() - df_rfm["ultima_compra"]).dt.days
# %%
df_rfm
# %%
df_rfm["R"] = pd.qcut(df_rfm["recencia_dias"], q=5, labels=[5, 4, 3, 2, 1])
df_rfm["F"] = pd.qcut(df_rfm["frequencia"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5])
df_rfm["M"] = pd.qcut(df_rfm["valor_total"], q=5, labels=[1, 2, 3, 4, 5])

df_rfm["rfm_score"] = df_rfm["R"].astype(str) + df_rfm["F"].astype(str) + df_rfm["M"].astype(str)
# %%
df_rfm.head()

# %%
df_rfm["penultima_compra"] = df_clientes.groupby("id_cliente")["data"].apply(
    lambda x: x.sort_values().iloc[-2] if len(x) >= 2 else None
).reset_index(drop=True)
# %%
df_rfm
# %%
df_rfm[["id_cliente", "primeira_compra", "penultima_compra", "ultima_compra"]].head(10)
# %%
df_rfm["dias_entre_compras"] = (df_rfm["ultima_compra"] - df_rfm["penultima_compra"]).dt.days
# %%
df_rfm
# %%
df_rfm[["R", "F", "M"]].describe()
# %%
df_rfm["R"] = df_rfm["R"].astype(int)
df_rfm["F"] = df_rfm["F"].astype(int)
df_rfm["M"] = df_rfm["M"].astype(int)
# %%
df_rfm[["R", "F", "M"]].describe()

# %%
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt

X = df_rfm[["R", "F", "M"]]

inercias = []
k_values = range(2, 11)

for k in k_values:
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans.fit(X)
    inercias.append(kmeans.inertia_)

plt.figure(figsize=(8, 4))
plt.plot(k_values, inercias, marker="o")
plt.xlabel("Número de clusters (K)")
plt.ylabel("Inércia")
plt.title("Método do Cotovelo")
plt.xticks(k_values)
plt.grid(True)
plt.show()
# %%
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
df_rfm["cluster"] = kmeans.fit_predict(X)

df_rfm.groupby("cluster")[["R", "F", "M", "recencia_dias", "frequencia", "valor_total"]].mean().round(2)
# %%
nomes = {
    0: "Promissores",
    1: "Fiéis",
    2: "Perdidos",
    3: "Campeões"
}

df_rfm["segmento"] = df_rfm["cluster"].map(nomes)
# %%
df_rfm["segmento"].value_counts()
# %%
df_rfm["segmento"].value_counts().plot(
    kind="bar",
    figsize=(8, 4),
    color=["gold", "salmon", "lightblue", "lightgreen"],
    edgecolor="black"
)
plt.title("Distribuição dos segmentos de clientes")
plt.xlabel("Segmento")
plt.ylabel("Quantidade de clientes")
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()
# %%
df_rfm.info()
# %%
df_rfm = df_rfm.merge(
    df_clientes[["id_cliente", "pais"]].drop_duplicates("id_cliente"),
    on="id_cliente",
    how="left"
)
# %%
df_rfm.info()
# %%
df_rfm.groupby(["segmento", "pais"]).size().unstack().fillna(0)
# %%
df_rfm[df_rfm["pais"] != "United Kingdom"].groupby(["segmento", "pais"]).size().unstack().fillna(0)
# %%
!pip install seaborn
# %%
import seaborn as sns

pivot = df_rfm[df_rfm["pais"] != "United Kingdom"].groupby(["segmento", "pais"]).size().unstack().fillna(0)

plt.figure(figsize=(16, 5))
sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlOrRd")
plt.title("Segmentos por país (excluindo UK)")
plt.tight_layout()
plt.show()
# %%
perdidos_fr_de = df_rfm[
    (df_rfm["segmento"] == "Perdidos") & 
    (df_rfm["pais"].isin(["France", "Germany"]))
]

promissores_fr_de = df_rfm[
    (df_rfm["segmento"] == "Promissores") & 
    (df_rfm["pais"].isin(["France", "Germany"]))
]
# %%
perdidos_fr_de
# %%
promissores_fr_de
# %%
df_temporal = df.groupby(df["data"].dt.to_period("M")).agg(
    total_vendas=("valor_total", "sum"),
    num_pedidos=("num_fatura", "count")
).reset_index()

df_temporal["data"] = df_temporal["data"].dt.to_timestamp()

fig, axes = plt.subplots(2, 1, figsize=(12, 8))

axes[0].plot(df_temporal["data"], df_temporal["total_vendas"], marker="o")
axes[0].set_title("Faturamento mensal")
axes[0].set_ylabel("Valor (£)")
axes[0].grid(True)

axes[1].plot(df_temporal["data"], df_temporal["num_pedidos"], marker="o", color="orange")
axes[1].set_title("Número de pedidos mensais")
axes[1].set_ylabel("Pedidos")
axes[1].grid(True)

plt.tight_layout()
plt.show()
# %%
df["data"].min(), df["data"].max()
# %%
axes[0].axvspan(df_temporal["data"].iloc[-1], df_temporal["data"].iloc[-1], 
                color="red", alpha=0.3, label="Mês incompleto")
# %%
df_temporal = df_temporal[df_temporal["data"] < df_temporal["data"].max()]

fig, axes = plt.subplots(2, 1, figsize=(12, 8))

axes[0].plot(df_temporal["data"], df_temporal["total_vendas"], marker="o")
axes[0].set_title("Faturamento mensal")
axes[0].set_ylabel("Valor (£)")
axes[0].grid(True)

axes[1].plot(df_temporal["data"], df_temporal["num_pedidos"], marker="o", color="orange")
axes[1].set_title("Número de pedidos mensais")
axes[1].set_ylabel("Pedidos")
axes[1].grid(True)

plt.tight_layout()
plt.show()
# %%
df_rfm["tempo_de_vida_dias"] = (df_rfm["ultima_compra"] - df_rfm["primeira_compra"]).dt.days
# %%
df_rfm["tempo_de_vida_dias"].describe()
# %%
df_rfm.groupby("segmento")["tempo_de_vida_dias"].describe().round(1)

# %%
df_rfm["churn"] = (df_rfm["recencia_dias"] >= 120).astype(int)

df_rfm["churn"].value_counts()
# %%
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

features = ["R", "F", "M", "tempo_de_vida_dias", "frequencia", "valor_total"]
X = df_rfm[features]
y = df_rfm["churn"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

modelo = RandomForestClassifier(n_estimators=100, random_state=42)
modelo.fit(X_train, y_train)

y_pred = modelo.predict(X_test)
print(classification_report(y_test, y_pred))
# %%
importancias = pd.Series(modelo.feature_importances_, index=features).sort_values(ascending=False)
importancias.plot(kind="bar", figsize=(8, 4), title="Importância das features")
plt.tight_layout()
plt.show()
# %%
df_rfm["churn"].value_counts(normalize=True)
# %%
modelo = RandomForestClassifier(
    n_estimators=100, 
    random_state=42,
    class_weight="balanced"  # ← isso aqui
)
modelo.fit(X_train, y_train)

y_pred = modelo.predict(X_test)
print(classification_report(y_test, y_pred))
# %%
classification_report
# %%
y_prob = modelo.predict_proba(X_test)[:, 1]
y_pred_threshold = (y_prob >= 0.3).astype(int)

print(classification_report(y_test, y_pred_threshold))
# %%
coorte = df_clientes.groupby("id_cliente")["data"].min().dt.to_period("M")
coorte.name = "coorte"
# %%
df_coorte = df_clientes.join(coorte, on="id_cliente")

# %%
df_coorte["mes_compra"] = df_coorte["data"].dt.to_period("M")

# %%
df_coorte["mes_numero"] = (df_coorte["mes_compra"] - df_coorte["coorte"]).apply(lambda x: x.n)
# %%
coorte_pivot = df_coorte.groupby(["coorte", "mes_numero"])["id_cliente"].nunique().unstack()

# %%
coorte_pct = coorte_pivot.divide(coorte_pivot[0], axis=0).round(3) * 100
# %%
plt.figure(figsize=(14, 8))
sns.heatmap(coorte_pct, annot=True, fmt=".0f", cmap="YlOrRd_r", vmin=0, vmax=100)
plt.title("Análise de Coorte — Retenção de Clientes (%)")
plt.xlabel("Meses desde a primeira compra")
plt.ylabel("Coorte (mês de entrada)")
plt.tight_layout()
plt.show()
# %%
df.to_csv("../data/processed/vendas_agrupadas.csv", index=False)
df_rfm.to_csv("../data/processed/clientes_rfm.csv", index=False)
# %%
