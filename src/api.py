# from aiohttp import web
from aiohttp.web import Response, json_response

from src.services.flow_service import FlowService
from src.services.amortization import generate_payment_schedule
from src.models import InputProjectContainer, InputFlowContainer, LoanData, CommonResponse


class Api:

    _flow_service: FlowService

    def __init__(self):

        self._flow_service = FlowService()

    # Healthcheck endpoint
    # def add_healthcheck(self, app):
    #     routes = web.RouteTableDef()
    #
    #     @routes.get('/healthz')
    #     async def healthz(self) -> Response:
    #         return web.Response(text='OK')
    #     # app.app.router.add_get("/healthz", healthz)
    #     app.app.router.add_routes(routes)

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

    async def get_project_reports_by_form(self, body: dict, period: str) -> Response:
        project_container = InputProjectContainer.from_dict(body)
        report = self._flow_service.build_project_reports(project_container, period)
        return self.wrap_response({'report': report.to_dict()})

    async def get_loan_amortization_schedule_by_form(self, body: dict) -> Response:
        loan_data = LoanData.from_dict(body)
        amort = generate_payment_schedule(
            amount=loan_data.loan_amount,
            loan_term=loan_data.loan_term,
            rate=loan_data.interest_rate,
            payments_per_year=loan_data.payments_per_year,
            compound_frequency=loan_data.compound_frequency,
            extra_payment=loan_data.extra_payment,
            final_amount=loan_data.final_amount,
            interest_only_period=loan_data.interest_only_period
        )
        return self.wrap_response({'data': amort.to_dict()})

    @staticmethod
    def wrap_response(response: dict):
        common_response = CommonResponse()
        response = {**response, **common_response.to_dict()}
        return json_response(response)
