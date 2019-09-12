import logging
from src.models import InputProjectContainer, InputFlowContainer, ReportOutput
from .bs_service import BSService
from .pl_service import PLService
from .cf_service import CFService

log = logging.getLogger('app')


class FlowService:

    def __init__(self, pool):

        self._pool = pool
        self._bs_service = BSService(pool)
        self._pl_service = PLService(pool)
        self._cf_service = CFService(pool)

    async def get_flow_cf_report(self, flow_id: str, period: str):
        return

    def build_flow_cf_report(self, flow_container: InputFlowContainer, period: str) -> ReportOutput:

        if period not in {'yearly', 'quarterly', 'monthly}'}:
            log.info('Computing month %s Statement of Cash Flows report for flow %s', period, flow_container.flow.id)
        else:
            log.info('Computing %s Statement of Cash Flows report for flow %s', period, flow_container.flow.id)

        return self._cf_service.build_flow_report(flow_container, period)

    def build_project_cf_report(self, project_container: InputProjectContainer, period: str) -> ReportOutput:

        if period not in {'yearly', 'quarterly', 'monthly}'}:
            log.info('Computing month %s Statement of Cash Flows report for project %s with %d flows', period, project_container.project.id, len(project_container.flows))
        else:
            log.info('Computing %s Statement of Cash Flows report for project %s with %d flows', period, project_container.project.id, len(project_container.flows))

        return self._cf_service.build_project_report(project_container, period)

    def build_flow_pl_report(self, flow_container: InputFlowContainer, period: str) -> ReportOutput:

        if period not in {'yearly', 'quarterly', 'monthly}'}:
            log.info('Computing month %s P&L report for flow %s', period, flow_container.flow.id)
        else:
            log.info('Computing %s P&L report for flow %s', period, flow_container.flow.id)

        return self._pl_service.build_flow_report(flow_container, period)

    def build_project_pl_report(self, project_container: InputProjectContainer, period: str) -> ReportOutput:

        if period not in {'yearly', 'quarterly', 'monthly}'}:
            log.info('Computing month %s P&L report for project %s with %d flows', period, project_container.project.id, len(project_container.flows))
        else:
            log.info('Computing %s P&L report for project %s with %d flows', period, project_container.project.id, len(project_container.flows))

        return self._pl_service.build_project_report(project_container, period)

    def build_flow_bs_report(self, flow_container: InputFlowContainer, period: str) -> ReportOutput:

        if period not in {'yearly', 'quarterly', 'monthly}'}:
            log.info('Computing month %s BS report for flow %s with %d flows', period, flow_container.flow.id)
        else:
            log.info("Computing %s BS report for flow %s", period, flow_container.flow.id)

        return self._bs_service.build_flow_report(flow_container, period)

    def build_project_bs_report(self, project_container: InputProjectContainer, period: str) -> ReportOutput:

        if period not in {'yearly', 'quarterly', 'monthly}'}:
            log.info('Computing month %s BS report for project %s with %d flows', period, project_container.project.id, len(project_container.flows))
        else:
            log.info("Computing %s BS report for project %s with %d flows", period, project_container.project.id, len(project_container.flows))

        return self._bs_service.build_project_report(project_container, period)
