FROM python:3.14.0

WORKDIR /app

RUN mkdir -p /app/data

VOLUME /app/data

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY main.py .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]