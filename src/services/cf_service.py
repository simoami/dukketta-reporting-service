from time import time
from math import ceil

from src.utils.common import find_by_id, parse_ymd
from src.utils.flow_utils import \
    fix_length, \
    aggregate_to_yearly, \
    aggregate_to_quarterly, \
    round_list, \
    get_forecast_length, \
    prune_pricing, \
    zero_list, \
    find_create_group_tree, \
    sum_lists, \
    sum_many_lists, \
    apply_offset, \
    get_flow_total
from src.models import InputProjectContainer, InputFlowContainer, ReportOutput, ReportOutputItem, ReportFlow, Flow, \
    FlowPricing
from src.services.amortization import generate_payment_schedule
# from src.services.cache_service import CacheService
from src.utils.flow_utils import get_project_report_labels, get_flow_report_labels
from joblib import Parallel, delayed, Memory
import logging

from src.utils.common import nget

cachedir = '/tmp/cache'
memory = Memory(cachedir=cachedir, verbose=0)

logger = logging.getLogger('app.services.cf_service')


class CFService:

    @staticmethod
    def cf_balances(change):
        if len(change) == 0:
            return [list(), list()]

        def cycle(alist):
            ending = 0
            for i, a in enumerate(alist):
                starting = ending
                ending = a + starting
                yield starting, ending

        return map(list, zip(*[(t[0], t[1]) for t in cycle(change)]))


    def build_project_report(self, project_container: InputProjectContainer, period: str) -> ReportOutput:

        start = time()

        project = project_container.project
        project_offset = parse_ymd(project.start_period).month - 1 if project is not None else 0 # python months are 1-based. so we substract 1.
        fiscal_offset = project.fiscal_start_month - 1 if project is not None else 0
        aggregate_offset = project_offset - fiscal_offset

        offsets = [flow.start_offset or 0 for flow in project_container.flows]
        years_to_forecast = [get_forecast_length(flow) + ceil(offset / 12) + ceil(((flow.start_offset or 0) + aggregate_offset) / 12) for flow, offset in zip(project_container.flows, offsets)]
        # at a minimum show one year column. looks more professional than just showing the report categories without period columns
        years_to_forecast = ceil(max(1, project_container.min_years, *(years_to_forecast or [0])))

        zero_total = zero_list(period, years_to_forecast)
        data_labels = get_project_report_labels(project_container, period, len(zero_total))

        # 1. initialize the report components (categories and subcategories and zero totals)

        mapping = self.build_report_mapping('monthly', years_to_forecast)

        operating = nget(mapping, 'operating.category')
        investing = nget(mapping, 'investing.category')
        financing = nget(mapping, 'financing.category')

        operating_subcategories = nget(mapping, 'operating.subcategories')
        investing_subcategories = nget(mapping, 'investing.subcategories')
        financing_subcategories = nget(mapping, 'financing.subcategories')
        group_starting_cash_flow = nget(mapping, 'group-starting-cash-flow')
        group_change_in_cash_flow = nget(mapping, 'group-change-in-cash-flow')
        group_ending_cash_flow = nget(mapping, 'group-ending-cash-flow')

        # 2. build report

        operating.items.extend(operating_subcategories.values())
        investing.items.extend(investing_subcategories.values())
        financing.items.extend(financing_subcategories.values())

        # 3. Generate report for each flow and aggregate totals

        # flow_reports = [get_flow_report(flow, years_to_forecast) for flow in project_container.flows]
        flow_reports = Parallel(n_jobs=-1)(delayed(get_cf_flow_report)(flow, years_to_forecast) for flow in project_container.flows)

        for i, flow in enumerate(project_container.flows):
            offset = flow.start_offset or 0
            flow_report = flow_reports[i]
            flow_report_operating = find_by_id(flow_report.data, 'operating')
            flow_report_investing = find_by_id(flow_report.data, 'investing')
            flow_report_financing = find_by_id(flow_report.data, 'financing')

            # add totals
            if flow_report_operating and flow_report_operating.has_line_items:
                operating.total = sum_lists(operating.total, flow_report_operating.total)
                operating.has_line_items = True
                for flow_report_subcategory in flow_report_operating.items:
                    report_subcategory = find_by_id(operating.items, flow_report_subcategory.id)
                    report_subcategory.total = sum_lists(report_subcategory.total, flow_report_subcategory.total)
                    for flow_entity in flow_report_subcategory.items:
                        report_subcategory.has_line_items = True
                        report_entity = find_by_id(report_subcategory.items, flow_entity.id)
                        if report_entity is None:
                            report_subcategory.items.append(flow_entity)
                        else:
                            report_entity.total = sum_lists(report_entity.total, flow_report_subcategory.total)
                            report_group = find_by_id(report_entity.items, flow.group_id)
                            flow_group = flow_entity.items[0]
                            if report_group is None:
                                report_entity.items.append(flow_group)
                            else:
                                report_group.total = sum_lists(report_group.total, flow_group.total)
                                flow_group = flow_entity.items[0]
                                report_group.flows.extend(flow_group.flows)

            if flow_report_investing and flow_report_investing.has_line_items:
                investing.total = sum_lists(investing.total, flow_report_investing.total, offset)
                investing.has_line_items = True
                for flow_report_subcategory in flow_report_investing.items:
                    report_subcategory = find_by_id(investing.items, flow_report_subcategory.id)
                    report_subcategory.total = sum_lists(report_subcategory.total, flow_report_subcategory.total)
                    for flow_entity in flow_report_subcategory.items:
                        report_subcategory.has_line_items = True
                        report_entity = find_by_id(report_subcategory.items, flow_entity.id)
                        if report_entity is None:
                            report_subcategory.items.append(flow_entity)
                        else:
                            report_entity.total = sum_lists(report_entity.total, flow_report_subcategory.total)
                            report_group = find_by_id(report_entity.items, flow.group_id)
                            flow_group = flow_entity.items[0]
                            if report_group is None:
                                report_entity.items.append(flow_group)
                            else:
                                report_group.total = sum_lists(report_group.total, flow_group.total)
                                flow_group = flow_entity.items[0]
                                report_group.flows.extend(flow_group.flows)

            if flow_report_financing and flow_report_financing.has_line_items:
                financing.total = sum_lists(financing.total, flow_report_financing.total)
                financing.has_line_items = True
                for flow_report_subcategory in flow_report_financing.items:
                    report_subcategory = find_by_id(financing.items, flow_report_subcategory.id)
                    report_subcategory.total = sum_lists(report_subcategory.total, flow_report_subcategory.total)
                    for flow_entity in flow_report_subcategory.items:
                        report_subcategory.has_line_items = True
                        report_entity = find_by_id(report_subcategory.items, flow_entity.id)
                        if report_entity is None:
                            report_subcategory.items.append(flow_entity)
                        else:
                            report_entity.total = sum_lists(report_entity.total, flow_report_subcategory.total)
                            report_group = find_by_id(report_entity.items, flow.group_id)
                            flow_group = flow_entity.items[0]
                            if report_group is None:
                                report_entity.items.append(flow_group)
                            else:
                                report_group.total = sum_lists(report_group.total, flow_group.total)
                                flow_group = flow_entity.items[0]
                                report_group.flows.extend(flow_group.flows)

        # crop or aggregate totals to the requested period
        if period == 'yearly':
            periodLength = years_to_forecast
            for category in [operating, investing, financing]:
                category.total = round_list(fix_length(aggregate_to_yearly(category.total, aggregate_offset), periodLength), 0)
                for line in category.items:
                    line.total = round_list(fix_length(aggregate_to_yearly(line.total, aggregate_offset), periodLength), 0)
                    for entity in line.items:
                        entity.total = round_list(fix_length(aggregate_to_yearly(entity.total, aggregate_offset), periodLength), 0)
                        for group in entity.items:
                            group.total = round_list(fix_length(aggregate_to_yearly(group.total, aggregate_offset), periodLength), 0)
                            for flow in group.flows:
                                flow.total = round_list(fix_length(aggregate_to_yearly(flow.total, aggregate_offset), periodLength), 0)
            # aggregate group totals
            for category in [group_starting_cash_flow, group_change_in_cash_flow, group_ending_cash_flow]:
                category.total = round_list(fix_length(aggregate_to_yearly(category.total, aggregate_offset), periodLength), 0)

        elif period == 'quarterly':
            periodLength = years_to_forecast * 4
            for category in [operating, investing, financing]:
                category.total = round_list(fix_length(aggregate_to_quarterly(category.total, aggregate_offset), periodLength), 0)
                for line in category.items:
                    line.total = round_list(fix_length(aggregate_to_quarterly(line.total, aggregate_offset), periodLength), 0)
                    for entity in line.items:
                        entity.total = round_list(fix_length(aggregate_to_quarterly(entity.total, aggregate_offset), periodLength), 0)
                        for group in entity.items:
                            group.total = round_list(fix_length(aggregate_to_quarterly(group.total, aggregate_offset), periodLength), 0)
                            for flow in group.flows:
                                flow.total = round_list(fix_length(aggregate_to_quarterly(flow.total, aggregate_offset), periodLength), 0)

            # aggregate group totals
            for category in [group_starting_cash_flow, group_change_in_cash_flow, group_ending_cash_flow]:
                category.total = round_list(fix_length(aggregate_to_quarterly(category.total, aggregate_offset), periodLength), 0)

        elif period == 'monthly':
            periodLength = years_to_forecast * 12
            for category in [operating, investing, financing]:
                category.total = round_list(fix_length(category.total, periodLength), 0)
                for line in category.items:
                    line.total = round_list(fix_length(line.total, periodLength), 0)
                    for entity in line.items:
                        entity.total = round_list(fix_length(entity.total, periodLength), 0)
                        for group in entity.items:
                            group.total = round_list(fix_length(group.total, periodLength), 0)
                            for flow in group.flows:
                                flow.total = round_list(fix_length(flow.total, periodLength), 0)

            # aggregate group totals
            for category in [group_starting_cash_flow, group_change_in_cash_flow, group_ending_cash_flow]:
                category.total = round_list(fix_length(category.total, periodLength), 0)

        else:
            periodLength = 12
            start_month = (int(period)-1) * periodLength
            # end_month = start_month + periodLength
            for category in [operating, investing, financing]:
                category.total = round_list(fix_length(category.total[start_month:], periodLength), 0)
                for line in category.items:
                    line.total = round_list(fix_length(line.total[start_month:], periodLength), 0)
                    for entity in line.items:
                        entity.total = round_list(fix_length(entity.total[start_month:], periodLength), 0)
                        for group in entity.items:
                            group.total = round_list(fix_length(group.total[start_month:], periodLength), 0)
                            for flow in group.flows:
                                flow.total = round_list(fix_length(flow.total[start_month:], periodLength), 0)

            # aggregate group totals
            for category in [group_starting_cash_flow, group_change_in_cash_flow, group_ending_cash_flow]:
                category.total = round_list(fix_length(category.total[start_month:], periodLength), 0)

        # calculate group totals
        group_change_in_cash_flow.total = sum_many_lists(operating.total, investing.total, financing.total)
        group_starting_cash_flow.total, group_ending_cash_flow.total = CFService.cf_balances(group_change_in_cash_flow.total)

        # 6. serve back the update BS bucket

        end = time()

        return ReportOutput(
            data=[
                operating, investing, financing,
                group_starting_cash_flow, group_change_in_cash_flow, group_ending_cash_flow
            ],
            data_labels=data_labels,
            duration=round((end-start)*1000),
            name=project_container.project.name,
            report_name='Cash Flow',
            period=period
        )

    @staticmethod
    def build_flow_report(flow_container: InputFlowContainer, period: str, total_decimals: int = 0, offset: int = 0) -> ReportOutput:

        start = time()
        flow = flow_container.flow
        # cached = CacheService.get_flow_report(flow_container, report_type='bs', period=period, total_decimals=total_decimals, offset=offset)
        # if cached:
        #     return ReportOutput(data=cached, duration=round((time() - start) * 1000))

        project = flow_container.project
        project_offset = parse_ymd(project.start_period).month - 1 if project is not None else 0 # python months are 1-based. so we substract 1.
        flow_offset = flow.start_offset or 0
        fiscal_offset = project.fiscal_start_month - 1 if project is not None else 0
        aggregate_offset = project_offset + flow_offset - fiscal_offset

        min_years = flow_container.min_years
        years_to_forecast = max(min_years, get_forecast_length(flow) + ceil(offset / 12) + ceil(abs(aggregate_offset) / 12))
        zero_total = zero_list(period, years_to_forecast)
        data_labels = get_flow_report_labels(flow_container, period, len(zero_total))

        # 1. initialize the report components (categories and subcategories and zero totals)

        mapping = CFService.build_report_mapping(period, years_to_forecast)

        operating = nget(mapping, 'operating.category')
        investing = nget(mapping, 'investing.category')
        financing = nget(mapping, 'financing.category')

        operating_subcategories = nget(mapping, 'operating.subcategories')
        investing_subcategories = nget(mapping, 'investing.subcategories')
        financing_subcategories = nget(mapping, 'financing.subcategories')
        group_starting_cash_flow = nget(mapping, 'group-starting-cash-flow')
        group_change_in_cash_flow = nget(mapping, 'group-change-in-cash-flow')
        group_ending_cash_flow = nget(mapping, 'group-ending-cash-flow')

        # 2. build report

        operating.items.extend(operating_subcategories.values())
        investing.items.extend(investing_subcategories.values())
        financing.items.extend(financing_subcategories.values())

        # 3. do flow calculations

        def do_flow_calcs(flow: Flow, offset: int = 0):

            # cash
            unit_cash = prune_pricing(flow, flow.pricing.cash)
            total_cash = apply_offset(get_flow_total(flow, unit_cash, years_to_forecast), offset)

            # handle total scaling to requested period
            if period == 'yearly':
                total_cash = fix_length(aggregate_to_yearly(total_cash, aggregate_offset), years_to_forecast)

            elif period == 'quarterly':
                total_cash = fix_length(aggregate_to_quarterly(total_cash, aggregate_offset), years_to_forecast * 4)

            elif period == 'monthly':
                total_cash = fix_length(total_cash, years_to_forecast * 12)

            else:
                start_month = (int(period)-1) * 12
                end_month = start_month + 12
                total_cash = total_cash[start_month:end_month]

            # 3. apply retained earnings total to selected category

            map_to_custom_subcategory = {
                'depreciation': 'capital-expenditure'
            }
            target_category = mapping[flow.cash_flow]['category']
            target_category.has_line_items = True
            target_subcategories = mapping[flow.cash_flow]['subcategories']
            subcategory_name = flow.profit_loss_subcategory or flow.balance_sheet_subcategory

            target_subcategory = target_subcategories.get(map_to_custom_subcategory.get(subcategory_name, subcategory_name))

            if target_subcategory:
                total = round_list(total_cash, total_decimals)
                target_subcategory.has_line_items = True
                # TODO Make adding flows with no values an option
                if True:
                # if useful_len(total_cash) > 0:
                    target_subcategory.raw_total = sum_lists(target_subcategory.raw_total, total_cash)
                    target_subcategory.total = sum_lists(target_subcategory.total, total)
                    target_category.total = sum_lists(target_category.total, total)
                    category = find_create_group_tree(target_subcategory, flow, total)
                    category.flows.append(ReportFlow(id=flow.id, name=flow.name, type=flow.type, group_id=flow.group_id, total=total))

        if flow.type == 'loan':
            loan_data = flow.loan_data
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
            # schedule [0: monthly_installment, 1: principal, 2: interest, 3: interest_accrued, 4: balance]
            loan_flow = Flow(
                id=flow.id,
                name="{0} - Loan".format(flow.name),
                type='outflow' if loan_data.process_as_funding else 'inflow',
                group_id=flow.group_id,
                start_offset=flow.start_offset,
                asset_useful_life=flow.asset_useful_life,
                pricing=FlowPricing(
                    [float(loan_data.loan_amount)],
                    [float(loan_data.loan_amount)],
                    [float(loan_data.loan_amount)]
                ),
                forecast=flow.forecast,
                seasonality=[100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                balance_sheet='assets' if loan_data.process_as_funding else 'liabilities',
                balance_sheet_subcategory='other-assets' if loan_data.process_as_funding else 'debt',
                profit_loss='none',
                profit_loss_subcategory=None,
                cash_flow='financing',
                group=flow.group
            )
            interest_flow = Flow(
                id=flow.id,
                name="{0} - Interest".format(flow.name),
                type='inflow' if loan_data.process_as_funding else 'outflow',
                group_id=flow.group_id,
                start_offset=flow.start_offset,
                asset_useful_life=flow.asset_useful_life,
                pricing=FlowPricing(
                    [float(x.monthly_installment - x.principal) for x in amort.schedule],
                    [float(x.interest) for x in amort.schedule],
                    [float(x.monthly_installment - x.principal) for x in amort.schedule],
                ),
                forecast=flow.forecast,
                seasonality=[100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                balance_sheet='equity',
                balance_sheet_subcategory='retained-earnings',
                profit_loss='indirect',
                profit_loss_subcategory='interest-income' if loan_data.process_as_funding else 'interest-expense',
                cash_flow='operating',
                group=flow.group
            )
            principal_flow = Flow(
                id=flow.id,
                name="{0} - Principal".format(flow.name),
                type='inflow' if loan_data.process_as_funding else 'outflow',
                group_id=flow.group_id,
                start_offset=flow.start_offset,
                asset_useful_life=flow.asset_useful_life,
                pricing=FlowPricing(
                    [float(x.principal) for x in amort.schedule],
                    [float(x.principal) for x in amort.schedule],
                    [float(x.principal) for x in amort.schedule]
                ),
                forecast=flow.forecast,
                seasonality=[100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                balance_sheet='assets' if loan_data.process_as_funding else 'liabilities',
                balance_sheet_subcategory='other-assets' if loan_data.process_as_funding else 'debt',
                profit_loss='none',
                profit_loss_subcategory=None,
                cash_flow='financing',
                group=flow.group
            )
            do_flow_calcs(loan_flow, offset)
            do_flow_calcs(interest_flow, offset)
            do_flow_calcs(principal_flow, offset)
        else:
            do_flow_calcs(flow, offset)

        # calculate group totals
        group_change_in_cash_flow.total = sum_many_lists(operating.total, investing.total, financing.total)
        group_starting_cash_flow.total, group_ending_cash_flow.total = CFService.cf_balances(group_change_in_cash_flow.total)

        # return ReportOutput(data=[target_category] if target_category else [])
        return ReportOutput(
            data=[
                operating, investing, financing,
                group_starting_cash_flow, group_change_in_cash_flow, group_ending_cash_flow
            ],
            data_labels=data_labels,
            duration=round((time() - start) * 1000),
            name=flow.name,
            report_name='Cash Flow',
            period=period
        )

    @staticmethod
    def build_report_mapping(period: str, years_to_forecast: int):

        zero_total = zero_list(period, years_to_forecast)

        mapping = {
            'operating': {
                'category': ReportOutputItem(id='operating', title='Operating', type='category', total_label='Total Operating', total=zero_total),
                'subcategories': {
                    'revenue': ReportOutputItem(id='revenue', title='Revenue', total=zero_total, raw_total=zero_total),
                    'cogs': ReportOutputItem(id='cogs', title='COGS', total=zero_total, raw_total=zero_total),
                    'sga': ReportOutputItem(id='sga', title='SG&A', total=zero_total, raw_total=zero_total),
                    'unusual-income': ReportOutputItem(id='unusual-income', title='Unusual Income', total=zero_total, raw_total=zero_total),
                    'unusual-expense': ReportOutputItem(id='unusual-expense', title='Unusual Expense', total=zero_total, raw_total=zero_total),
                    'other-income': ReportOutputItem(id='other-income', title='Other Income', total=zero_total, raw_total=zero_total),
                    'other-expense': ReportOutputItem(id='other-expense', title='Other Expense', total=zero_total, raw_total=zero_total),
                    'interest-income': ReportOutputItem(id='interest-income', title='Interest Income', total=zero_total, raw_total=zero_total),
                    'interest-expense': ReportOutputItem(id='interest-expense', title='Interest Expense', total=zero_total, raw_total=zero_total),
                    'taxes-operating': ReportOutputItem(id='taxes-operating', title='Operating Taxes', total=zero_total, raw_total=zero_total),
                    'inventory': ReportOutputItem(id='inventory', title='Inventory', total=zero_total, raw_total=zero_total),
                }
            },
            'investing': {
                'category': ReportOutputItem(id='investing', title='Investing', type='category', total_label='Total Investing', total=zero_total),
                'subcategories': {
                    'capital-expenditure': ReportOutputItem(id='capital-expenditure', title='Capital Expenditure', total=zero_total, raw_total=zero_total),
                    'interest-income': ReportOutputItem(id='interest-income', title='Interest Income', total=zero_total, raw_total=zero_total),
                    'interest-expense': ReportOutputItem(id='interest-expense', title='Interest Expense', total=zero_total, raw_total=zero_total),
                    'other-income': ReportOutputItem(id='other-income', title='Other Income', total=zero_total, raw_total=zero_total),
                    'other-expense': ReportOutputItem(id='other-expense', title='Other Expense', total=zero_total, raw_total=zero_total),
                    'securities': ReportOutputItem(id='securities', title='Securities', total=zero_total, raw_total=zero_total),
                    'other-assets': ReportOutputItem(id='other-assets', title='Other Assets', total=zero_total, raw_total=zero_total),
                    'other-liabilities': ReportOutputItem(id='other-liabilities', title='Other Liabilities', total=zero_total, raw_total=zero_total),
                    'other-equity': ReportOutputItem(id='other-equity', title='Other Equity', total=zero_total, raw_total=zero_total),
                    'taxes-investing': ReportOutputItem(id='taxes-investing', title='Investing Taxes', total=zero_total, raw_total=zero_total)
                }
            },
            'financing': {
                'category': ReportOutputItem(id='financing', title='Financing', type='category', total_label='Total Financing', total=zero_total),
                'subcategories': {
                    'interest-income': ReportOutputItem(id='interest-income', title='Interest Income', total=zero_total, raw_total=zero_total),
                    'interest-expense': ReportOutputItem(id='interest-expense', title='Interest Expense', total=zero_total, raw_total=zero_total),
                    'other-income': ReportOutputItem(id='other-income', title='Other Income', total=zero_total, raw_total=zero_total),
                    'other-expense': ReportOutputItem(id='other-expense', title='Other Expense', total=zero_total, raw_total=zero_total),
                    'securities': ReportOutputItem(id='securities', title='Securities', total=zero_total, raw_total=zero_total),
                    'other-assets': ReportOutputItem(id='other-assets', title='Other Assets', total=zero_total, raw_total=zero_total),
                    'other-liabilities': ReportOutputItem(id='other-liabilities', title='Other Liabilities', total=zero_total, raw_total=zero_total),
                    'other-equity': ReportOutputItem(id='other-equity', title='Other Equity', total=zero_total, raw_total=zero_total),
                    'funding': ReportOutputItem(id='funding', title='Funding', total=zero_total, raw_total=zero_total),
                    'dividends': ReportOutputItem(id='dividends', title='Dividends', total=zero_total, raw_total=zero_total),
                    'debt': ReportOutputItem(id='debt', title='Debt', total=zero_total, raw_total=zero_total),
                    'taxes-financing': ReportOutputItem(id='taxes-financing', title='Financing Taxes', total=zero_total, raw_total=zero_total),
                }
            },

            'group-starting-cash-flow': ReportOutputItem(id='group-starting-cash-flow', type='total',
                                                       total_label='Starting Cash Balance', total=zero_total),
            'group-change-in-cash-flow': ReportOutputItem(id='group-change-in-cash-flow', type='total',
                                                       total_label='Change in Cash Flow', total=zero_total),
            'group-ending-cash-flow': ReportOutputItem(id='group-ending-cash-flow', type='total',
                                                       total_label='Ending Cash Balance', total=zero_total),

        }
        return mapping

@memory.cache
def get_cf_flow_report(flow, years_to_forecast):
    offset = flow.start_offset or 0
    flow_container = InputFlowContainer(min_years=years_to_forecast, flow=flow)
    return CFService.build_flow_report(flow_container, period='monthly', total_decimals=8, offset=offset)
