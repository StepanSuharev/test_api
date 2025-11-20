FROM python:3.9-slim

RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000 8501

CMD bash -c "python app_api.py & streamlit run app_streamline_api.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true"