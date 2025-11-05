Site Streamlit - Calculadora IVA / CBS / IBS
Gerado em: 2025-11-05T18:55:45.300335

Como usar:
1. Extraia o conteúdo do ZIP.
2. Instale dependências: pip install -r requirements.txt
3. Rode localmente: streamlit run app.py
4. O app abre no navegador em http://localhost:8501

Funcionalidades:
- Calculadora rápida com IVA/CBS/IBS
- Cadastro de lançamentos com cálculo automático
- Dashboard com gráficos por período
- Upload de logotipo (temporário na sessão)
- Exportar/Importar CSV de lançamentos

Observação: Os dados são mantidos apenas na sessão do navegador (session_state). Para persistência entre reinícios é preciso ligar uma base (SQLite/CSV salvando em disco) – posso adicionar se quiser.