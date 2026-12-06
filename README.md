# Dukketta Reporting Service

Financial statement engine for Dukketta.

Dukketta is a financial forecasting SaaS. Users build a project for a company, model revenue, costs, financing and cash flows, and get P&L, balance sheet and cash-flow statements by month, quarter and year, with Excel export. Each customer organization is a tenant with its own members, roles and subdomain.

This service takes a project's models and returns P&L, balance sheet and cash-flow figures by month, quarter and year. It is stateless: calculations run in memory, with no database. APIs are defined in OpenAPI YAML and mapped to handlers at startup.

Stack: Python 3.8, aiohttp, connexion, gunicorn.

## Run locally

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The service listens on port 8080 (`config.ini`). Run the tests with `python setup.py test`. With gunicorn: `gunicorn -c gunicorn.conf app:application`. With Docker:

```
docker build -t reporting-service . && docker run -p 8080:8080 reporting-service
```

## Repositories

| Repo | Role |
| --- | --- |
| [dukketta-ui](https://github.com/simoami/dukketta-ui) | React front end: projects, model editors, report views |
| [dukketta-data-service](https://github.com/simoami/dukketta-data-service) | Core API (Node, TypeScript, Fastify, Postgres): tenants, auth, projects, statements |
| [dukketta-reporting-service](https://github.com/simoami/dukketta-reporting-service) | Python calculation engine that turns models into financial statements |
| [dukketta-export-service](https://github.com/simoami/dukketta-export-service) | Python service that exports reports to Excel |
| [dukketta-api-server](https://github.com/simoami/dukketta-api-server) | First-generation API (LoopBack, MongoDB), replaced by data-service |
| [dukketta-api-testing](https://github.com/simoami/dukketta-api-testing) | Postman/Newman API test suites for the calculation engine |

```
browser -> dukketta-ui -> data-service (Postgres, Redis) -> reporting-service
                                                         -> export-service
```

## License

MIT. See [LICENSE](LICENSE).
