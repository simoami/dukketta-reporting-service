FROM python:3.7-alpine as builder

LABEL maintainer="smoujami@dukketta.com"

WORKDIR /app
RUN apk --no-cache add g++ gcc libgcc libstdc++ linux-headers make
COPY requirements.txt /app
RUN pip install -r requirements.txt --install-option="--prefix=/install"
RUN pip install gunicorn --install-option="--prefix=/install"

FROM python:3.7-alpine
WORKDIR /app

COPY --from=builder /install /usr/local
COPY . .

EXPOSE 8080

# CMD ["gunicorn", "app:app", "-k", "gevent", "-b", "0.0.0.0:8080", "--timeout", "43200", "--worker-class", "aiohttp.worker.GunicornWebWorker", "--reload"]
# CMD ["gunicorn", "-c", "gunicorn.conf", "app:application"]
CMD ["python", "app.py"]