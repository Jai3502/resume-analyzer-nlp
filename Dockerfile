FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --default-timeout=1000 --retries=10 -r requirements.txt

RUN pip install --default-timeout=300 https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "frontend/app.py", "--server.address=0.0.0.0"]
