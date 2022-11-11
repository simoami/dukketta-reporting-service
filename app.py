# from profiling.tracing import TracingProfiler

from aiohttp import web
# import asyncio
# import uvloop
import logging
import connexion
import os
from src import middleware
from src.api import Api
from src.config import config
from src.utils.common import is_true
from src.logger import configure as configure_logging

# from multiprocessing import Pool, cpu_count

API_SPECS_PATH = 'openapi/api.spec.yaml'

logger = logging.getLogger('app')
configure_logging(config)

# asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

# TODO temp hack to remove limit on request size. connexion does allow passing of config to web.Application
# app.app._client_max_size=0
# if __name__ == 'app':
# proc_num = cpu_count() - 1
# pool = Pool(proc_num)  # start worker processes
# logger.info('Initializing process pool with %d processes', proc_num)

connexion_app = connexion.AioHttpApp(__name__,
                                     specification_dir='openapi/',
                                     debug=True, #is_true(config.debug),
                                     only_one_api=True,
                                     options={
                                         'swagger_ui': True,
                                         #     'server_spec': True,
                                         'debug': is_true(config.debug),
                                         'middlewares': middleware.get(),
                                     },
                                     )
# api = Api(pool)
api = Api()

_api = connexion_app.add_api(os.path.join(os.getcwd(), API_SPECS_PATH),
                             base_path='/api',
                             # pythonic_params=True,
                             # validate_responses=True,
                             strict_validation=True,
                             pass_context_arg_name='request'
                             )
# TODO temp hack to remove limit on request size. connexion does allow passing of config to web.Application
_api._client_max_size = 0


async def handler(req):
    return web.Response(text='OK')


_api.router.add_get('/healthz', handler)
# api.add_healthcheck(connexion_app)

application = connexion_app.app


def main():
    # loop = asyncio.get_event_loop()
    # loop.set_task_factory(context.task_factory)
    # loop.run_until_complete(api.start())
    # profiler = TracingProfiler()
    # profiler.start()
    logger.info('App started')
    connexion_app.run(port=int(config.port))
    # profiler.stop()
    # profiler.run_viewer()


if __name__ == '__main__':
    main()
