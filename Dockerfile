FROM python:3.7-slim-buster

LABEL maintainer="smoujami@dukketta.com"

COPY requirements.txt /
RUN pip install -r /requirements.txt
COPY src/ /app
WORKDIR /app

RUN pip install gunicorn

COPY . .

EXPOSE 8080

# CMD ["gunicorn", "app:app", "-k", "gevent", "-b", "0.0.0.0:8080", "--timeout", "43200", "--worker-class", "aiohttp.worker.GunicornWebWorker", "--reload"]
CMD ["gunicorn", "-c", "gunicorn.conf", "app:application"]
# CMD ["python", "app.py"]