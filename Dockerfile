# Dockerfile (Pipenv-based)
FROM python:3.12-slim

WORKDIR /app

COPY Pipfile Pipfile.lock ./

RUN apt-get update && apt-get install -y build-essential


RUN python -m pip install --upgrade pip
RUN pip install pipenv && pipenv install --dev --system --deploy

COPY . /app

CMD ["uvicorn", "api.handler:app", "--host", "0.0.0.0", "--port", "80"]


EXPOSE 80
EXPOSE 5432
