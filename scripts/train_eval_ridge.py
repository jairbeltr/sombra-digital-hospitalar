import argparse
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

NUM_FEATURES = [
    "espera_registro",
    "dur_Registro",
    "espera_triagem",
    "dur_Triagem",
    "espera_avaliacao",
    "dur_Avaliacao_Medica",
    "tiempo_hasta_remision",
    "wip_total",
    "wip_avaliacao",
    "wip_rutas_largas",
    "wip_medicamentos_obs",
    "wip_esperando_o_otros",
]
TARGET = "duracao_total"
ROTA = "rota"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data",
        default="data/processed/01_pacientes_concluidos_duracao.csv",
    )
    args = parser.parse_args()

    df = pd.read_csv(args.data)
    print(f"Pacientes carregados: {len(df)}")

    tr, te = train_test_split(df, test_size=0.20, random_state=42)

    # 1) Linha de base estatística (média histórica por rota)
    media_rota = tr.groupby(ROTA)[TARGET].mean()
    y_pred_naive = te[ROTA].map(media_rota).values
    y_true = te[TARGET].values
    print(
        f"Naive (T_rota)   MAE={mean_absolute_error(y_true, y_pred_naive):.2f}"
        f"  R2={r2_score(y_true, y_pred_naive):.3f}"
    )

    # Preparar atributos (12 numéricas padronizadas + one-hot da rota = 16)
    Xtr_num = tr[NUM_FEATURES].values
    Xte_num = te[NUM_FEATURES].values
    scaler = StandardScaler().fit(Xtr_num)
    Xtr_num = scaler.transform(Xtr_num)
    Xte_num = scaler.transform(Xte_num)

    Xtr_rota = pd.get_dummies(tr[ROTA], prefix="rota")
    Xte_rota = pd.get_dummies(te[ROTA], prefix="rota").reindex(
        columns=Xtr_rota.columns, fill_value=0
    )
    X_train = np.hstack([Xtr_num, Xtr_rota.values])
    X_test = np.hstack([Xte_num, Xte_rota.values])

    # 2) Modelos de referência e Ridge
    modelos = {
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=150, learning_rate=0.05, max_depth=4, random_state=42
        ),
        "Random Forest": RandomForestRegressor(
            n_estimators=200, max_depth=8, random_state=42
        ),
        "Ridge": Ridge(alpha=1.0),
    }

    for nome, modelo in modelos.items():
        modelo.fit(X_train, tr[TARGET].values)
        pred = modelo.predict(X_test)
        print(
            f"{nome:16s} MAE={mean_absolute_error(y_true, pred):.2f}"
            f"  R2={r2_score(y_true, pred):.3f}"
        )


if __name__ == "__main__":
    main()
