from datetime import datetime
from typing import Any, Dict, List
from uuid import uuid4

import streamlit as st


RATES_PER_USD = {"COP": 4200.0, "USD": 1.0, "EUR": 0.95}
CURRENCY_NAMES = {
    "COP": "Peso colombiano",
    "USD": "Dólar estadounidense",
    "EUR": "Euro",
}


def convert_amount(amount: float, source: str, target: str) -> float:
    return amount / RATES_PER_USD[source] * RATES_PER_USD[target]


def format_amount(amount: float, currency: str) -> str:
    return f"{amount:,.2f} {currency}"


st.set_page_config(
    page_title="Cambio de bolsillo",
    page_icon="💱",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #f8f2ff 0%, #fff8ed 52%, #e8fbf7 100%);
    }
    [data-testid="stHeader"] {
        background: rgba(0, 0, 0, 0);
    }
    .hero {
        padding: 2rem 2.2rem;
        border-radius: 24px;
        color: white;
        background: linear-gradient(115deg, #673de6 0%, #a638d6 52%, #ef5c93 100%);
        box-shadow: 0 14px 32px rgba(103, 61, 230, 0.2);
        margin-bottom: 1.5rem;
    }
    .hero h1 {
        margin: 0;
        font-size: 2.55rem;
        letter-spacing: -0.04em;
    }
    .hero p {
        margin: 0.55rem 0 0;
        color: rgba(255, 255, 255, 0.88);
        font-size: 1.08rem;
    }
    div[data-testid="stForm"] {
        padding: 1.2rem;
        border: 1px solid rgba(103, 61, 230, 0.12);
        border-radius: 18px;
        background: rgba(255, 255, 255, 0.82);
        box-shadow: 0 8px 24px rgba(49, 33, 89, 0.06);
    }
    div.stButton > button,
    div[data-testid="stFormSubmitButton"] > button {
        border: 0;
        border-radius: 12px;
        color: white;
        background: linear-gradient(110deg, #673de6, #e34f9d);
        font-weight: 700;
        min-height: 2.8rem;
        transition: transform 120ms ease, box-shadow 120ms ease;
    }
    div.stButton > button:hover,
    div[data-testid="stFormSubmitButton"] > button:hover {
        color: white;
        transform: translateY(-2px);
        box-shadow: 0 8px 18px rgba(103, 61, 230, 0.2);
    }
    [data-testid="stMetric"] {
        padding: 1rem 1.2rem;
        border-radius: 16px;
        background: rgba(255, 255, 255, 0.82);
        border: 1px solid rgba(103, 61, 230, 0.1);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "conversion_history" not in st.session_state:
    st.session_state.conversion_history = []

history: List[Dict[str, Any]] = st.session_state.conversion_history

st.markdown(
    """
    <div class="hero">
        <h1>💱 Cambio de bolsillo</h1>
        <p>Convierte monedas y administra cada operación en un solo lugar.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("📌 Tasas de referencia")
    st.caption("Valores fijos para esta demostración")
    st.write("🇨🇴 1 USD = 4.200 COP")
    st.write("🇪🇺 1 USD = 0,95 EUR")
    st.divider()
    st.caption("El historial se conserva mientras la sesión de la app esté activa.")

metric_columns = st.columns(3)
metric_columns[0].metric("Conversiones guardadas", len(history))
metric_columns[1].metric("Monedas disponibles", len(CURRENCY_NAMES))
metric_columns[2].metric("Última actividad", history[-1]["time"] if history else "Aún no hay")

st.subheader("✨ Nueva conversión")
with st.form("create_conversion", clear_on_submit=True):
    create_columns = st.columns([1.2, 1, 0.5, 1, 1.2])
    amount = create_columns[0].number_input(
        "Cantidad",
        min_value=0.01,
        value=100.0,
        step=10.0,
        format="%.2f",
    )
    source = create_columns[1].selectbox("De", list(CURRENCY_NAMES.keys()))
    create_columns[2].markdown(
        "<div style='text-align:center; padding-top:2rem; font-size:1.6rem;'>➡️</div>",
        unsafe_allow_html=True,
    )
    target = create_columns[3].selectbox(
        "A",
        list(CURRENCY_NAMES.keys()),
        index=1,
    )
    create_columns[4].markdown(
        "<div style='padding-top:2rem; color:#673de6; font-weight:700;'>Listo para convertir</div>",
        unsafe_allow_html=True,
    )
    submitted = st.form_submit_button("🔄 Convertir y guardar", use_container_width=True)

if submitted:
    result = convert_amount(amount, source, target)
    history.append(
        {
            "id": uuid4().hex[:8].upper(),
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source": source,
            "target": target,
            "amount": amount,
            "result": result,
        }
    )
    st.success(f"{format_amount(amount, source)} = {format_amount(result, target)}")

st.divider()
st.subheader("🧾 Historial de conversiones")

if history:
    history_rows = [
        {
            "Código": record["id"],
            "Fecha y hora": record["time"],
            "Moneda origen": record["source"],
            "Cantidad": format_amount(record["amount"], record["source"]),
            "Moneda destino": record["target"],
            "Resultado": format_amount(record["result"], record["target"]),
        }
        for record in reversed(history)
    ]
    st.dataframe(history_rows, use_container_width=True, hide_index=True)

    record_ids = [record["id"] for record in history]
    record_by_id = {record["id"]: record for record in history}
    edit_column, delete_column = st.columns(2)

    with edit_column:
        st.markdown("#### ✏️ Editar registro")
        selected_edit_id = st.selectbox(
            "Elige una conversión",
            record_ids,
            format_func=lambda record_id: (
                f"{record_by_id[record_id]['id']} · "
                f"{format_amount(record_by_id[record_id]['amount'], record_by_id[record_id]['source'])} "
                f"a {record_by_id[record_id]['target']}"
            ),
            key="edit_record_id",
        )
        selected_record = record_by_id[selected_edit_id]
        with st.form("update_conversion"):
            edit_amount = st.number_input(
                "Nueva cantidad",
                min_value=0.01,
                value=float(selected_record["amount"]),
                step=10.0,
                format="%.2f",
                key=f"edit_amount_{selected_edit_id}",
            )
            edit_source = st.selectbox(
                "Moneda origen",
                list(CURRENCY_NAMES.keys()),
                index=list(CURRENCY_NAMES.keys()).index(selected_record["source"]),
                key=f"edit_source_{selected_edit_id}",
            )
            edit_target = st.selectbox(
                "Moneda destino",
                list(CURRENCY_NAMES.keys()),
                index=list(CURRENCY_NAMES.keys()).index(selected_record["target"]),
                key=f"edit_target_{selected_edit_id}",
            )
            update_submitted = st.form_submit_button(
                "Guardar cambios",
                use_container_width=True,
            )
        if update_submitted:
            selected_record["amount"] = edit_amount
            selected_record["source"] = edit_source
            selected_record["target"] = edit_target
            selected_record["result"] = convert_amount(
                edit_amount,
                edit_source,
                edit_target,
            )
            selected_record["time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            st.success(f"Conversión {selected_edit_id} actualizada.")
            st.rerun()

    with delete_column:
        st.markdown("#### 🗑️ Eliminar registro")
        with st.form("delete_conversion"):
            selected_delete_id = st.selectbox(
                "Selecciona la conversión que deseas eliminar",
                record_ids,
                format_func=lambda record_id: (
                    f"{record_by_id[record_id]['id']} · "
                    f"{format_amount(record_by_id[record_id]['amount'], record_by_id[record_id]['source'])} "
                    f"a {record_by_id[record_id]['target']}"
                ),
                key="delete_record_id",
            )
            delete_submitted = st.form_submit_button(
                "Eliminar conversión",
                use_container_width=True,
            )
        if delete_submitted:
            st.session_state.conversion_history = [
                record for record in history if record["id"] != selected_delete_id
            ]
            st.success(f"Conversión {selected_delete_id} eliminada.")
            st.rerun()
else:
    st.info("Todavía no hay conversiones guardadas. Crea una arriba para iniciar tu historial.")
