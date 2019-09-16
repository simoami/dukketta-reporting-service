import typing
import aiohttp
from aiohttp import web

from aiohttp.web_middlewares import middleware
from typing import Callable, Coroutine, Awaitable
from aiohttp.web import json_response
from json import JSONDecodeError, loads
from http import HTTPStatus
from timeit import default_timer as timer
import uuid
import logging
from src.models import CommonResponse
import src.utils.context as context

logger = logging.getLogger('app')

AIO_HANDLER = Callable[[web.Request], Awaitable[web.Response]]
AIO_MIDDLEWARE = Callable[[web.Request, AIO_HANDLER], Coroutine[typing.Any, typing.Any, web.Response]]

async def request_id_middleware(app, handler):
    async def middleware_handler(request):
        context.set("X-Request-ID", request.headers.get("X-Request-ID", str(uuid.uuid4())))
        response = await handler(request)
        response.headers["X-Request-ID"] = context.get("X-Request-ID")
        return response
    return middleware_handler


@middleware
async def log_middleware(request: web.Request, handler: AIO_HANDLER) -> web.Response:

    start = timer()
    body_max_len = 128

    # try:
    # body = await request.json() if request.has_body else None

    # except JSONDecodeError as e:
    #     logger.error(e)
    #     return json_response(data='Malformed JSON in request body.', status=HTTPStatus.BAD_REQUEST)

    # body = (body[:body_max_len] + '...') if isinstance(body, str) and len(body) > body_max_len else body

    logger.info({
        'type': 'TxnStart',
        # 'body': await request.text(),
        'cookies': dict(getattr(request, 'cookies', {})),
        'content-type': getattr(request, 'content_type'),
        'content-length': getattr(request, 'content_length'),
        'headers': dict(getattr(request, 'headers', {})),
        'method': getattr(request, 'method'),
        'query': dict(getattr(request, 'query', {})),
        'url': str(request.url)
    })

    response = await handler(request)

    body = getattr(response, 'text', None)
    body = (body[:body_max_len] + '...') if isinstance(body, str) and len(body) > body_max_len else body
    end = timer()

    logger.info({'type': 'TxnEnd',
              'duration': round((end - start) * 1000),
              'body': body,
              'cookies': dict(getattr(response, 'cookies', {})),
              'content_type': response.content_type,
              'content_length': response.content_length,
              'headers': dict(getattr(response, 'headers', {})),
              'status_code': response.status
              })

    return response


@middleware
async def error_middleware(request: web.Request, handler: AIO_HANDLER) -> web.Response:
    try:
        response = await handler(request)
        if response.status >= 400:
            error_message = loads(response.body)
            error = Exception(error_message['detail'])
            return handle_connexion_error(error, response.status)
        return response

    except Exception as error:
        return handle_connexion_error(error, HTTPStatus.INTERNAL_SERVER_ERROR)


def handle_connexion_error(error, status):
    logger.exception('{}: {}'.format(type(error), error))

    response = CommonResponse(errors=['{}: {}'.format(type(error), error)])
    return json_response(response.to_dict(),
                         status=status)


# def setup_middlewares(app):
#     app.middlewares.extend(get())


def get() -> typing.List[AIO_MIDDLEWARE]:
    return [request_id_middleware, error_middleware, log_middleware]
