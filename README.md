# Reporting Server
This is a the Python version of the reporting server.

The goal of this project is:
- Serve reporting apis that generate numbers for various financial statements
- Run calculations purely in memory
- No dependency on any physical storage
- No model management
- Fetch dependent data from other services

## Run

```
docker build -t reporting-server . && docker run -p 8080:8080 reporting-server:latest
```
