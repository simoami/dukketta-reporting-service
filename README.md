# Reporting Server
This is a the Python version of the reporting server.

The goal of this project is:
- Serve reporting apis that generate numbers for various financial statements
- Run calculations purely in memory
- No dependency on any physical storage
- No model management
- Fetch dependent data from other services

## Running via Docker

```bash
docker build -t reporting-server . && docker run -p 8080:8080 reporting-server:latest
```

 ## Running locally

1. Clone the repo, cd into its top-level directory, and create a virtual environment:
    ```bash
    virtualenv -p python3 .virtualenv
    ```


 1. Activate the virtual environment and make sure the requirements are up to date:
    ```bash
    source .virtualenv/bin/activate
    pip install -r requirements.txt
    ```