from aiohttp import web
from aiohttp.web import Response, json_response

from src.services.flow_service import FlowService
from src.models import InputProjectContainer, InputFlowContainer, CommonResponse


class Api:

    _flow_service: FlowService

    def __init__(self):

        self._flow_service = FlowService()

    # Healthcheck endpoint
    def add_healthcheck(self, app):
        routes = web.RouteTableDef()

        @routes.get('/healthz')
        async def healthz(self) -> Response:
            return web.Response(text='OK')
        # app.app.router.add_get("/healthz", healthz)
        app.app.router.add_routes(routes)

    async def get_flow_cf_report_by_form(self, body: dict, period: str) -> Response:
        flow_container = InputFlowContainer.from_dict(body)
        report = self._flow_service.build_flow_cf_report(flow_container, period)
        return self.wrap_response({'report': report.to_dict()})

    async def get_project_cf_report_by_form(self, body: dict, period: str) -> Response:
        project_container = InputProjectContainer.from_dict(body)
        report = self._flow_service.build_project_cf_report(project_container, period)
        return self.wrap_response({'report': report.to_dict()})

    async def get_flow_pl_report_by_form(self, body: dict, period: str) -> Response:
        flow_container = InputFlowContainer.from_dict(body)
        report = self._flow_service.build_flow_pl_report(flow_container, period)
        return self.wrap_response({'report': report.to_dict()})

    async def get_project_pl_report_by_form(self, body: dict, period: str) -> Response:
        project_container = InputProjectContainer.from_dict(body)
        report = self._flow_service.build_project_pl_report(project_container, period)
        return self.wrap_response({'report': report.to_dict()})

    async def get_flow_bs_report_by_form(self, body: dict, period: str) -> Response:
        flow_container = InputFlowContainer.from_dict(body)
        report = self._flow_service.build_flow_bs_report(flow_container, period)
        return self.wrap_response({'report': report.to_dict()})

    async def get_project_bs_report_by_form(self, body: dict, period: str) -> Response:
        project_container = InputProjectContainer.from_dict(body)
        report = self._flow_service.build_project_bs_report(project_container, period)
        return self.wrap_response({'report': report.to_dict()})

    @staticmethod
    def wrap_response(response: dict):
        common_response = CommonResponse()
        response = {**response, **common_response.to_dict()}
        return json_response(response)
