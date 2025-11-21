import streamlit as st
import requests
import pandas as pd
import time

st.set_page_config(
    page_title="Employee Satisfaction Predictor",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Employee Satisfaction Prediction")
st.markdown("Predict employee satisfaction based on various factors")

# Сайдбар для ввода данных
st.sidebar.header("Employee Parameters")

with st.sidebar.form("prediction_form"):
    dept = st.selectbox(
        "Department",
        ["hr", "technology", "purchasing", "marketing", "sales"]
    )
    
    level = st.selectbox(
        "Level",
        ["junior", "middle", "sinior"]
    )
    
    workload = st.selectbox(
        "Workload",
        ["low", "medium", "high"]
    )
    
    employment_years = st.slider(
        "Employment Years",
        min_value=0,
        max_value=50,
        value=5
    )
    
    last_year_violations = st.radio(
        "Last Year Violations",
        ["no", "yes"]
    )
    
    supervisor_evaluation = st.slider(
        "Supervisor Evaluation",
        min_value=1,
        max_value=5,
        value=4
    )
    
    salary = st.number_input(
        "Salary",
        min_value=30000,
        value=50000,
        step=1000
    )
    
    submitted = st.form_submit_button("Predict Satisfaction")

# Основная область
col1, col2 = st.columns([2, 1])

with col1:
    if submitted:
        # Подготовка данных для API
        input_data = {
            "Dept": dept,
            "Level": level,
            "Workload": workload,
            "EmploymentYears": employment_years,
            "LastYearViolations": last_year_violations,
            "SupervisorEvaluation": supervisor_evaluation,
            "Salary": salary
        }
        
        # Индикатор загрузки
        with st.spinner("Making prediction..."):
            try:
                # Небольшая задержка для гарантии запуска API
                time.sleep(1)
                
                # Отправка запроса к FastAPI (внутри контейнера)
                response = requests.post(
                    "http://localhost:5000/predict_model",
                    json=input_data,
                    timeout=10
                )
                
                if response.status_code == 200:
                    result = response.json()
                    prediction = result['prediction']
                    
                    # Визуализация результата
                    if prediction == "Satisfied":
                        st.success("🎉 Prediction: SATISFIED")
                        st.balloons()
                    else:
                        st.error("😟 Prediction: NOT SATISFIED")
                    
                    # Дополнительная информация
                    st.subheader("Input Summary")
                    summary_df = pd.DataFrame([input_data]).T
                    summary_df.columns = ["Value"]
                    st.dataframe(summary_df)
                    
                else:
                    st.error(f"API Error: {response.status_code}")
                    st.info("FastAPI service might not be ready yet. Please wait a moment and try again.")
                    
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to FastAPI service")
                st.info("The API service is starting up. Please wait 10-20 seconds and try again.")
            except requests.exceptions.Timeout:
                st.error("⏰ Request timeout")
                st.info("The API is taking too long to respond. Please try again.")
            except Exception as e:
                st.error(f"Unexpected error: {e}")

with col2:
    st.subheader("💡 Information")
    st.markdown("""
    **Model Inputs:**
    - **Department**: Employee's department
    - **Level**: Seniority level
    - **Workload**: Work intensity
    - **Employment Years**: Years in company
    - **Violations**: Any policy violations
    - **Evaluation**: Supervisor rating (1-5)
    - **Salary**: Annual salary
    """)
    
    # Quick stats
    if submitted:
        st.metric("Years in Company", employment_years)
        st.metric("Evaluation Score", supervisor_evaluation)
        st.metric("Salary", f"${salary:,}")

# Статус сервисов
with st.sidebar:
    st.markdown("---")
    st.subheader("Service Status")
    try:
        health_response = requests.get("http://localhost:5000/health", timeout=5)
        if health_response.status_code == 200:
            st.success("✅ FastAPI: Running")
        else:
            st.error("❌ FastAPI: Not responding")
    except:
        st.error("❌ FastAPI: Not available")

# Футер
st.markdown("---")
st.markdown("Built with FastAPI & Streamlit | Employee Satisfaction Prediction Model")