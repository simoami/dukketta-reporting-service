# from profiling.tracing import TracingProfiler

# import asyncio
# import uvloop
import connexion
from src.middleware import setup_middlewares
from src.api import Api
from src.config import config
from src.utils.common import is_true
from src.logger import configure as configure_logging

configure_logging(config)

api = Api()

app = connexion.AioHttpApp(__name__,
                           specification_dir='swagger',
                           debug=is_true(config.debug),
                           only_one_api=True)

# TODO temp hack to remove limit on request size. connexion does allow passing of config to web.Application
app.app._client_max_size=0

_api = app.add_api('api.spec.yaml',
                   base_path='/api',
                   # validate_responses=True,
                   strict_validation=True,
                   pass_context_arg_name='request'
)
# TODO temp hack to remove limit on request size. connexion does allow passing of config to web.Application
_api._client_max_size=0


setup_middlewares(app.app)
api.add_healthcheck(app)


def main():
    from app import app

    # loop = asyncio.get_event_loop()
    # loop.set_task_factory(context.task_factory)
    # loop.run_until_complete(api.start())
    # profiler = TracingProfiler()
    # profiler.start()

    app.run(port=int(config.port))
    # profiler.stop()
    # profiler.run_viewer()


if __name__ == '__main__':
    main()
