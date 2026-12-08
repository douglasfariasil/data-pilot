import pandas as pd
import plotly.express as px
import streamlit as st

from data_pilot import metrics


def _format_brl(value: float) -> str:
    """Formata valores monetários no padrão brasileiro para exibição visual."""
    formatted = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatted}"


def _format_integer(value: int) -> str:
    """Formata números inteiros no padrão brasileiro."""
    return f"{value:,}".replace(",", ".")


def _format_month_label(month: str) -> str:
    """Formata o mês no padrão abreviado brasileiro."""
    month_names = {
        "01": "jan",
        "02": "fev",
        "03": "mar",
        "04": "abr",
        "05": "mai",
        "06": "jun",
        "07": "jul",
        "08": "ago",
        "09": "set",
        "10": "out",
        "11": "nov",
        "12": "dez",
    }

    year, month_number = month.split("-")
    return f"{month_names[month_number]}/{year}"


def render_dashboard(df: pd.DataFrame, category_col: str = "category") -> None:
    """Renderiza os cards de métricas, filtro de categoria e gráfico mensal no Plotly."""
    st.subheader("Painel de Vendas")
    st.caption(
        "Métricas calculadas em Python a partir dos pedidos concluídos "
        "(e taxa de cancelamento sobre o total de pedidos do recorte)."
    )

    if df.empty:
        st.warning(
            "A base de dados está vazia no momento. Adicione registros ao `data/raw/sales.csv` "
            "e ajuste os nomes das colunas em `data_prep.py` para visualizar as métricas."
        )
        return

    categories = ["Todas"]
    if category_col in df.columns:
        unique_cats = sorted(
            {str(val).strip() for val in df[category_col].dropna().unique() if str(val).strip()}
        )
        categories.extend(unique_cats)

    selected_category = st.selectbox("Filtrar por categoria", options=categories, index=0)
    category_arg = None if selected_category == "Todas" else selected_category

    if category_arg is None:
        st.caption("Indicadores calculados considerando todos os pedidos da base.")
    else:
        st.caption(
            f"Indicadores considerando os pedidos que possuem itens "
            f"na categoria **{selected_category}**."
        )

    rev = metrics.total_revenue(df, category=category_arg)
    orders = metrics.total_orders(df, category=category_arg)
    ticket = metrics.average_ticket(df, category=category_arg)
    customers = metrics.unique_customers(df, category=category_arg)
    avg_rev_customer = metrics.average_revenue_per_customer(df, category=category_arg)
    cancel_rate = metrics.cancellation_rate(df, category=category_arg)

    col1, col2, col3 = st.columns(3)
    col1.metric("Receita Total", _format_brl(rev))
    col2.metric("Pedidos Concluídos", _format_integer(orders))
    ticket_label = (
        "Ticket Médio Geral" if category_arg is None else "Receita Média / Pedido na Categoria"
    )

    col3.metric(ticket_label, _format_brl(ticket))

    col4, col5, col6 = st.columns(3)
    col4.metric("Clientes Únicos", _format_integer(customers))
    col5.metric("Taxa de Cancelamento", f"{cancel_rate:.2f}%".replace(".", ","))
    col6.metric("Receita Média / Cliente", _format_brl(avg_rev_customer))

    st.divider()
    st.markdown("### Receita Mensal (Pedidos Concluídos)")

    monthly_df = metrics.monthly_revenue(df, category=category_arg)
    if monthly_df.empty:
        st.info("Não há dados de receita mensal disponíveis para o filtro selecionado.")
        return

    monthly_df["month_label"] = monthly_df["month"].apply(_format_month_label)

    fig = px.bar(
        monthly_df,
        x="month_label",
        y="revenue",
        labels={"month_label": "Mês", "revenue": "Receita (R$)"},
        title=f"Receita por Mês — Categoria: {selected_category}",
    )
    fig.update_layout(
        xaxis_type="category",
        yaxis_tickprefix="R$ ",
        yaxis_tickformat=",.2f",
        separators=",.",
    )
    st.plotly_chart(fig, width="stretch")
