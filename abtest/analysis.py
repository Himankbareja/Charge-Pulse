import pandas as pd
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize, proportions_ztest

from db import get_connection


def load_assignments(conn=None) -> pd.DataFrame:
    own_conn = conn is None
    conn = conn or get_connection()
    try:
        return pd.read_sql("SELECT variant, converted FROM ab_assignments", conn)
    finally:
        if own_conn:
            conn.close()


def analyze(df: pd.DataFrame) -> dict:
    control = df[df["variant"] == "control"]["converted"]
    treatment = df[df["variant"] == "treatment"]["converted"]

    n_control, n_treatment = len(control), len(treatment)
    if n_control == 0 or n_treatment == 0:
        return {
            "n_control": n_control,
            "n_treatment": n_treatment,
            "insufficient_data": True,
            "recommendation": "Insufficient data — one variant has no sessions",
        }

    conv_control, conv_treatment = int(control.sum()), int(treatment.sum())
    rate_control = conv_control / n_control
    rate_treatment = conv_treatment / n_treatment

    z_stat, p_value = proportions_ztest(
        count=[conv_treatment, conv_control], nobs=[n_treatment, n_control], alternative="two-sided"
    )

    effect_size = proportion_effectsize(rate_treatment, rate_control)
    power_model = NormalIndPower()
    if abs(effect_size) < 1e-6:
        achieved_power = 0.05
        required_n_per_group = float("inf")
    else:
        achieved_power = power_model.power(
            effect_size=abs(effect_size), nobs1=n_treatment, alpha=0.05, ratio=n_control / n_treatment
        )
        required_n_per_group = power_model.solve_power(
            effect_size=abs(effect_size), alpha=0.05, power=0.8, ratio=1.0
        )

    lift = rate_treatment - rate_control
    significant = bool(p_value < 0.05)

    if significant and lift > 0:
        recommendation = "Ship it"
    elif significant and lift < 0:
        recommendation = "Do not ship"
    else:
        recommendation = "Inconclusive — collect more data"

    return {
        "n_control": n_control,
        "n_treatment": n_treatment,
        "insufficient_data": False,
        "rate_control": rate_control,
        "rate_treatment": rate_treatment,
        "lift": lift,
        "relative_lift": (lift / rate_control) if rate_control else 0.0,
        "z_stat": z_stat,
        "p_value": p_value,
        "significant": significant,
        "effect_size": effect_size,
        "achieved_power": achieved_power,
        "required_n_per_group": required_n_per_group,
        "recommendation": recommendation,
    }
