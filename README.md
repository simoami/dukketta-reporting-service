# Reporting Service

Reporting serivce Built with Python 3. It uses AioHttp and Flask under the hood.
Apis are defined in a yaml file as swagger/openapi definitions. 
During startup, the service maps api definitions to operation handlers.

The goal of this project is:
- Serve reporting apis that generate figures for various financial statements
- Run calculations purely in memory
- No dependency on any physical storage
- No model management / crud
- No dependency on other services or storage. Except for caching (TBD)

## Running locally

1. Clone the repo, cd into its top-level directory, and create a virtual environment:
    ```bash
    virtualenv -p python .virtualenv
    ```


2. Activate the virtual environment and make sure the requirements are up to date:
    ```bash
    source .virtualenv/bin/activate
    python setup.py install   # pip install -r requirements.txt
    ```
    
3. To run the unit tests:
    ```bash
    python setup.py test
    ```

4. To start a webserver for local development:
    ```bash
    python app.py
    ```
    
5. Alternatively, to run multiple processes with gunicorn:
    ```
    gunicorn -c gunicorn.conf app:application

    ```

## Running locally via pyenv

1. Check that you have python 3.8 installed. 
```
pyenv install --list
```
if you need to install it, run:
```
pyenv install 3.8.10
```

2. Initialize the virtual environment
```
pyenv virtualenv 3.8.10 dukketta-venv
```

3. set the local python version:
```
pyenv local dukketta-venv
```

4. install all the requirements:
```
python setup.py install
```



## Running via Docker

This is typically used to replicate the production environment or to start the service as a dependency of another service 

```bash
docker build -t reporting-server . && docker run -p 8080:8080 reporting-server:latest
```
