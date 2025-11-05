import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import datetime
import base64

st.set_page_config(page_title="Site - Calculadora IVA / CBS / IBS", layout="wide")

# ---- Utilities ----
@st.cache_data
def load_sample_data():
    df = pd.DataFrame(columns=["Data","Descrição","Valor Bruto","IVA (%)","CBS (%)","IBS (%)","Total Tributos","Valor Líquido","UF"])
    return df

def calc_row(row):
    valor = float(row["Valor Bruto"])
    iva = float(row["IVA (%)"])
    cbs = float(row["CBS (%)"])
    ibs = float(row["IBS (%)"])
    total_iva = valor * iva / 100
    total_cbs = valor * cbs / 100
    total_ibs = valor * ibs / 100
    total = total_iva + total_cbs + total_ibs
    liquido = valor - total
    return total_iva, total_cbs, total_ibs, total, liquido

def to_csv_bytes(df):
    return df.to_csv(index=False).encode('utf-8')

# ---- Sidebar: Configuration / Navigation ----
st.sidebar.title("Navegação")
page = st.sidebar.radio("Ir para", ["Calculadora", "Lançamentos", "Dashboard", "Configurações", "Exportar/Importar"])

st.sidebar.markdown("---")
st.sidebar.caption("Site gerado pelo pacote Streamlit.")

# ---- Storage: session state for data ----
if "lancamentos" not in st.session_state:
    st.session_state.lancamentos = load_sample_data()
if "logo" not in st.session_state:
    st.session_state.logo = None

# ---- Page: Calculadora ----
if page == "Calculadora":
    st.title("Calculadora IVA / CBS / IBS - Rápida")
    col1, col2 = st.columns(2)
    with col1:
        valor = st.number_input("Valor Bruto (R$)", min_value=0.0, value=10000.0, step=100.0, format="%.2f")
        desconto = st.number_input("Desconto (R$)", min_value=0.0, value=0.0, step=1.0, format="%.2f")
        uf = st.selectbox("UF", options=["SP","RJ","MG","BA","Outros"], index=0)
    with col2:
        iva = st.number_input("IVA (%)", min_value=0.0, value=25.0, step=0.1, format="%.2f")
        cbs = st.number_input("CBS (%)", min_value=0.0, value=1.2, step=0.01, format="%.2f")
        ibs = st.number_input("IBS (%)", min_value=0.0, value=12.0, step=0.1, format="%.2f")

    if st.button("Calcular"):
        total_iva = valor * iva / 100
        total_cbs = valor * cbs / 100
        total_ibs = valor * ibs / 100
        total_trib = total_iva + total_cbs + total_ibs
        valor_liq = valor - total_trib - desconto

        st.metric("Total IVA (R$)", f"{total_iva:,.2f}")
        st.metric("Total CBS (R$)", f"{total_cbs:,.2f}")
        st.metric("Total IBS (R$)", f"{total_ibs:,.2f}")
        st.metric("Total Tributos (R$)", f"{total_trib:,.2f}")
        st.metric("Valor Líquido (R$)", f"{valor_liq:,.2f}")

        df = pd.DataFrame({
            "Tributo": ["IVA","CBS","IBS"],
            "Valor": [total_iva, total_cbs, total_ibs]
        })
        st.bar_chart(df.set_index("Tributo"))

# ---- Page: Lançamentos ----
elif page == "Lançamentos":
    st.title("Lançamentos - Cadastre suas operações")
    with st.form("novo_lancamento", clear_on_submit=True):
        c1, c2, c3 = st.columns([1,2,1])
        with c1:
            data = st.date_input("Data", value=datetime.today())
            descricao = st.text_input("Descrição")
        with c2:
            valor_bruto = st.number_input("Valor Bruto (R$)", min_value=0.0, value=1000.0, format="%.2f")
        with c3:
            iva = st.number_input("IVA (%)", min_value=0.0, value=25.0, format="%.2f")
            cbs = st.number_input("CBS (%)", min_value=0.0, value=1.2, format="%.2f")
            ibs = st.number_input("IBS (%)", min_value=0.0, value=12.0, format="%.2f")
            uf = st.selectbox("UF", ["SP","RJ","MG","BA","Outros"])
        submitted = st.form_submit_button("Adicionar lançamento")
        if submitted:
            row = {"Data": data, "Descrição": descricao, "Valor Bruto": float(valor_bruto),
                   "IVA (%)": float(iva), "CBS (%)": float(cbs), "IBS (%)": float(ibs),
                   "Total Tributos": 0.0, "Valor Líquido": 0.0, "UF": uf}
            t_iva, t_cbs, t_ibs, t_total, t_liq = calc_row(row)
            row["Total Tributos"] = t_total
            row["Valor Líquido"] = t_liq
            st.session_state.lancamentos = pd.concat([st.session_state.lancamentos, pd.DataFrame([row])], ignore_index=True)
            st.success("Lançamento adicionado.")

    st.markdown("#### Tabela de Lançamentos")
    df = st.session_state.lancamentos.copy()
    df_display = df.copy()
    if not df_display.empty:
        df_display["Data"] = pd.to_datetime(df_display["Data"]).dt.date
        st.dataframe(df_display, use_container_width=True)
        st.download_button("Exportar CSV", data=to_csv_bytes(df_display), file_name="lancamentos.csv", mime="text/csv")
    else:
        st.info("Nenhum lançamento ainda. Adicione acima.")

# ---- Page: Dashboard ----
elif page == "Dashboard":
    st.title("Dashboard Executivo")
    st.markdown("Resumo por período (mês/trimestre/ano) com base nos lançamentos.")
    df = st.session_state.lancamentos.copy()
    if df.empty:
        st.info("Nenhum lançamento para mostrar. Vá em Lançamentos e adicione alguns.")
    else:
        df["Data"] = pd.to_datetime(df["Data"])
        df["AnoMes"] = df["Data"].dt.to_period("M").astype(str)
        df_group = df.groupby("AnoMes").agg({"Valor Bruto":"sum","Total Tributos":"sum","Valor Líquido":"sum"}).reset_index()
        st.line_chart(df_group.rename(columns={"AnoMes":"index"}).set_index("index")[["Valor Bruto","Total Tributos","Valor Líquido"]])
        st.markdown("#### Distribuição atual de tributos (último mês)")
        last_month = df["AnoMes"].max()
        df_last = df[df["AnoMes"]==last_month]
        if not df_last.empty:
            tribs = pd.DataFrame({
                "Tributo":["IVA","CBS","IBS"],
                "Valor":[(df_last["Valor Bruto"]*df_last["IVA (%)"]/100).sum(),
                        (df_last["Valor Bruto"]*df_last["CBS (%)"]/100).sum(),
                        (df_last["Valor Bruto"]*df_last["IBS (%)"]/100).sum()]
            })
            st.bar_chart(tribs.set_index("Tributo"))
        st.markdown("#### Top lançamentos (maiores por valor bruto)")
        st.dataframe(df.sort_values("Valor Bruto", ascending=False).head(10), use_container_width=True)

# ---- Page: Configurações ----
elif page == "Configurações":
    st.title("Configurações e aparência")
    st.markdown("Você pode enviar um logotipo (PNG/JPG) que será usado nesta sessão.")
    uploaded = st.file_uploader("Enviar logotipo (opcional)", type=["png","jpg","jpeg"])
    if uploaded is not None:
        st.session_state.logo = uploaded.read()
        st.success("Logotipo carregado para esta sessão.")
    if st.session_state.logo:
        st.image(st.session_state.logo, width=300)

# ---- Page: Exportar/Importar ----
elif page == "Exportar/Importar":
    st.title("Exportar / Importar dados")
    st.markdown("Exportar toda a base de lançamentos ou importar CSV para popular a tabela.")
    df = st.session_state.lancamentos.copy()
    st.download_button("Exportar lançamentos (CSV)", data=to_csv_bytes(df), file_name="lancamentos_export.csv", mime="text/csv")
    st.markdown("---")
    uploaded = st.file_uploader("Importar CSV de lançamentos (colunas esperadas: Data,Descrição,Valor Bruto,IVA (%),CBS (%),IBS (%),UF)", type=["csv"])
    if uploaded is not None:
        imported = pd.read_csv(uploaded)
        # Try basic parsing and calculation
        try:
            imported["Data"] = pd.to_datetime(imported["Data"]).dt.date
            for idx, r in imported.iterrows():
                row = {"Data": r["Data"], "Descrição": r.get("Descrição", ""), "Valor Bruto": float(r["Valor Bruto"]),
                       "IVA (%)": float(r.get("IVA (%)", 0)), "CBS (%)": float(r.get("CBS (%)", 0)), "IBS (%)": float(r.get("IBS (%)", 0)),
                       "Total Tributos": 0.0, "Valor Líquido": 0.0, "UF": r.get("UF", "")}
                t_iva, t_cbs, t_ibs, t_total, t_liq = calc_row(row)
                row["Total Tributos"] = t_total
                row["Valor Líquido"] = t_liq
                st.session_state.lancamentos = pd.concat([st.session_state.lancamentos, pd.DataFrame([row])], ignore_index=True)
            st.success("Importação concluída.")
        except Exception as e:
            st.error(f"Erro ao importar: {e}")
