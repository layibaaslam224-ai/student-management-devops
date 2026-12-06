FROM python:3.11-slim

WORKDIR /tests

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY test_app.py .

CMD ["pytest", "-v", "--junitxml=/reports/selenium-results.xml"]