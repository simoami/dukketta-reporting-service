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
    substract_lists, \
    apply_offset, \
    get_flow_total
from src.models import InputProjectContainer, InputFlowContainer, ReportOutput, \
    ReportOutputItem, ReportFlow, Flow, FlowPricing
from src.services.amortization import generate_payment_schedule
# from src.services.cache_service import CacheService
from src.utils.flow_utils import get_flow_report_labels, get_project_report_labels
from joblib import Parallel, delayed, Memory
import logging

from src.utils.common import nget

cachedir = '/tmp/cache'
memory = Memory(cachedir=cachedir, verbose=0)

logger = logging.getLogger('app.services.pl_service')


class PLService:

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

        # years_to_forecast = max(min_years, get_forecast_length(flow) + ceil(offset / 12) + ceil(abs(aggregate_offset) / 12)) # flow version
        zero_total = zero_list(period, years_to_forecast)
        data_labels = get_project_report_labels(project_container, period, len(zero_total))

        # 1. initialize the report components (categories and subcategories and zero totals)

        mapping = self.build_report_mapping('monthly', years_to_forecast)

        operating = nget(mapping, 'operating.category')
        direct = nget(mapping, 'operating.subcategories.direct.category')
        indirect = nget(mapping, 'operating.subcategories.indirect.category')
        non_operating = nget(mapping, 'non-operating.category')
        taxes = nget(mapping, 'taxes.category')
        dividends = nget(mapping, 'dividends.category')

        # operating_subcategories = nget(mapping, 'operating.subcategories']
        direct_subcategories = nget(mapping, 'operating.subcategories.direct.subcategories')
        indirect_subcategories = nget(mapping, 'operating.subcategories.indirect.subcategories')
        non_operating_subcategories = nget(mapping, 'non-operating.subcategories')
        taxes_subcategories = nget(mapping, 'taxes.subcategories')
        dividends_subcategories = nget(mapping, 'dividends.subcategories')
        group_total_operating_profit = nget(mapping, 'group-total-operating-profit')
        group_total_profit_before_taxes = nget(mapping, 'group-total-profit-before-taxes')
        group_total_net_income = nget(mapping, 'group-total-net-income')
        group_total_retained_earnings = nget(mapping, 'group-total-retained-earnings')

        # 2. build report

        operating.items.append(direct)
        operating.items.append(indirect)
        direct.items.extend(direct_subcategories.values())
        indirect.items.extend(indirect_subcategories.values())
        non_operating.items.extend(non_operating_subcategories.values())
        taxes.items.extend(taxes_subcategories.values())
        dividends.items.extend(dividends_subcategories.values())

        # 3. Generate report for each flow and aggregate totals

        # flow_reports = [get_pl_flow_report(flow, years_to_forecast) for flow in project_container.flows]
        flow_reports = Parallel(n_jobs=-1)(delayed(get_pl_flow_report)(flow, years_to_forecast) for flow in project_container.flows)

        for i, flow in enumerate(project_container.flows):
            flow_report = flow_reports[i]
            flow_report_operating = find_by_id(flow_report.data, 'operating')
            flow_report_direct = find_by_id(flow_report_operating.items, 'direct') if flow_report_operating else None
            flow_report_indirect = find_by_id(flow_report_operating.items, 'indirect') if flow_report_operating else None
            flow_report_non_operating = find_by_id(flow_report.data, 'non-operating')
            flow_report_taxes = find_by_id(flow_report.data, 'taxes')
            flow_report_dividends = find_by_id(flow_report.data, 'dividends')

            # add totals

            def update_category(category, flow_entity, flow_total):
                entity = find_by_id(category.items, flow_entity.id)
                if entity is None:
                    category.items.append(flow_entity)
                else:
                    entity.total = sum_lists(entity.total, flow_total)
                    report_group = find_by_id(entity.items, flow.group_id)
                    flow_group = flow_entity.items[0]
                    if report_group is None:
                        entity.items.append(flow_group)
                    else:
                        report_group.total = sum_lists(report_group.total, flow_group.total)
                        flow_group = flow_entity.items[0]
                        report_group.flows.extend(flow_group.flows)

            if flow_report_direct and flow_report_direct.has_line_items:
                operating.total = sum_lists(operating.total, flow_report_direct.total)
                direct.total = sum_lists(direct.total, flow_report_direct.total)
                operating.has_line_items = True
                direct.has_line_items = True
                for flow_report_subcategory in flow_report_direct.items:
                    report_subcategory = find_by_id(direct.items, flow_report_subcategory.id)
                    report_subcategory.total = sum_lists(report_subcategory.total, flow_report_subcategory.total)
                    for flow_entity in flow_report_subcategory.items:
                        report_subcategory.has_line_items = True
                        update_category(report_subcategory, flow_entity, flow_report_subcategory.total)

            if flow_report_indirect and flow_report_indirect.has_line_items:
                operating.total = sum_lists(operating.total, flow_report_indirect.total)
                indirect.total = sum_lists(indirect.total, flow_report_indirect.total)
                operating.has_line_items = True
                indirect.has_line_items = True
                for flow_report_subcategory in flow_report_indirect.items:
                    report_subcategory = find_by_id(indirect.items, flow_report_subcategory.id)
                    report_subcategory.total = sum_lists(report_subcategory.total, flow_report_subcategory.total)
                    for flow_entity in flow_report_subcategory.items:
                        report_subcategory.has_line_items = True
                        update_category(report_subcategory, flow_entity, flow_report_subcategory.total)

            if flow_report_non_operating and flow_report_non_operating.has_line_items:
                non_operating.total = sum_lists(non_operating.total, flow_report_non_operating.total)
                non_operating.has_line_items = True
                for flow_report_subcategory in flow_report_non_operating.items:
                    report_subcategory = find_by_id(non_operating.items, flow_report_subcategory.id)
                    report_subcategory.total = sum_lists(report_subcategory.total, flow_report_subcategory.total)
                    for flow_entity in flow_report_subcategory.items:
                        report_subcategory.has_line_items = True
                        update_category(report_subcategory, flow_entity, flow_report_subcategory.total)

            if flow_report_taxes and flow_report_taxes.has_line_items:
                taxes.total = sum_lists(taxes.total, flow_report_taxes.total)
                taxes.has_line_items = True
                for flow_report_subcategory in flow_report_taxes.items:
                    report_subcategory = find_by_id(taxes.items, flow_report_subcategory.id)
                    report_subcategory.total = sum_lists(report_subcategory.total, flow_report_subcategory.total)
                    for flow_entity in flow_report_subcategory.items:
                        report_subcategory.has_line_items = True
                        update_category(report_subcategory, flow_entity, flow_report_subcategory.total)

            # if flow_report_dividends:
            #     report_subcategory = dividends
            #     report_subcategory.total = sum_lists(report_subcategory.total, flow_report_dividends.total)
            #     for flow_entity in flow_report_dividends.items:
            #         update_category(report_subcategory, flow_entity, flow_report_dividends.total)

            if flow_report_dividends and flow_report_dividends.has_line_items:
                dividends.total = sum_lists(dividends.total, flow_report_dividends.total)
                dividends.has_line_items = True
                for flow_report_subcategory in flow_report_dividends.items:
                    report_subcategory = find_by_id(dividends.items, flow_report_subcategory.id)
                    report_subcategory.total = sum_lists(report_subcategory.total, flow_report_subcategory.total)
                    for flow_entity in flow_report_subcategory.items:
                        update_category(report_subcategory, flow_entity, flow_report_subcategory.total)

        # calculate group totals
        group_total_operating_profit.total = sum_lists(direct.total, indirect.total)
        group_total_profit_before_taxes.total = sum_lists(group_total_operating_profit.total, non_operating.total)
        group_total_net_income.total = substract_lists(group_total_profit_before_taxes.total, taxes.total)
        group_total_retained_earnings.total = sum_lists(group_total_net_income.total, dividends.total)

        # crop or aggregate totals to the requested period
        if period == 'yearly':
            period_length = years_to_forecast
            operating.total = round_list(fix_length(aggregate_to_yearly(operating.total, aggregate_offset), period_length), 0)
            for category in [direct, indirect, non_operating, taxes, dividends]:
                category.total = round_list(fix_length(aggregate_to_yearly(category.total, aggregate_offset), period_length), 0)
                # if category.id == 'dividends':
                #     for entity in category.items:
                #         entity.total = round_list(fix_length(aggregate_to_yearly(entity.total, aggregate_offset), period_length), 0)
                #         for group in entity.items:
                #             group.total = round_list(fix_length(aggregate_to_yearly(group.total, aggregate_offset), period_length), 0)
                #             for flow in group.flows:
                #                 flow.total = round_list(fix_length(aggregate_to_yearly(flow.total, aggregate_offset), period_length), 0)
                # else:
                for flow_report_subcategory in category.items:
                    flow_report_subcategory.total = round_list(fix_length(aggregate_to_yearly(flow_report_subcategory.total, aggregate_offset), period_length), 0)
                    for entity in flow_report_subcategory.items:
                        entity.total = round_list(fix_length(aggregate_to_yearly(entity.total, aggregate_offset), period_length), 0)
                        for group in entity.items:
                            group.total = round_list(fix_length(aggregate_to_yearly(group.total, aggregate_offset), period_length), 0)
                            for flow in group.flows:
                                flow.total = round_list(fix_length(aggregate_to_yearly(flow.total, aggregate_offset), period_length), 0)

            # aggregate group totals
            for category in [group_total_operating_profit, group_total_profit_before_taxes, group_total_net_income, group_total_retained_earnings]:
                category.total = round_list(fix_length(aggregate_to_yearly(category.total, aggregate_offset), period_length), 0)

        elif period == 'quarterly':
            period_length = years_to_forecast * 4
            operating.total = round_list(fix_length(aggregate_to_quarterly(operating.total, aggregate_offset), period_length), 0)
            for category in [direct, indirect, non_operating, taxes, dividends]:
                category.total = round_list(fix_length(aggregate_to_quarterly(category.total, aggregate_offset), period_length), 0)
                # if category == dividends:
                #     for entity in category.items:
                #         entity.total = round_list(fix_length(aggregate_to_quarterly(entity.total, aggregate_offset), period_length), 0)
                #         for group in entity.items:
                #             group.total = round_list(fix_length(aggregate_to_quarterly(group.total, aggregate_offset), period_length), 0)
                #             for flow in group.flows:
                #                 flow.total = round_list(fix_length(aggregate_to_quarterly(flow.total, aggregate_offset), period_length), 0)
                # else:
                for flow_report_subcategory in category.items:
                    flow_report_subcategory.total = round_list(fix_length(aggregate_to_quarterly(flow_report_subcategory.total, aggregate_offset), period_length), 0)
                    for entity in flow_report_subcategory.items:
                        entity.total = round_list(fix_length(aggregate_to_quarterly(entity.total, aggregate_offset), period_length), 0)
                        for group in entity.items:
                            group.total = round_list(fix_length(aggregate_to_quarterly(group.total, aggregate_offset), period_length), 0)
                            for flow in group.flows:
                                flow.total = round_list(fix_length(aggregate_to_quarterly(flow.total, aggregate_offset), period_length), 0)
            # aggregate group totals
            for category in [group_total_operating_profit, group_total_profit_before_taxes, group_total_net_income, group_total_retained_earnings]:
                category.total = round_list(fix_length(aggregate_to_quarterly(category.total, aggregate_offset), period_length), 0)

        elif period == 'monthly':
            period_length = years_to_forecast * 12
            operating.total = round_list(fix_length(operating.total, period_length), 0)
            for category in [direct, indirect, non_operating, taxes, dividends]:
                category.total = round_list(fix_length(category.total, period_length), 0)
                # if category == dividends:
                #     for entity in category.items:
                #         entity.total = round_list(fix_length(entity.total, period_length), 0)
                #         for group in entity.items:
                #             group.total = round_list(fix_length(group.total, period_length), 0)
                #             for flow in group.flows:
                #                 flow.total = round_list(fix_length(flow.total, period_length), 0)
                # else:
                for flow_report_subcategory in category.items:
                    flow_report_subcategory.total = round_list(fix_length(flow_report_subcategory.total, period_length), 0)
                    for entity in flow_report_subcategory.items:
                        entity.total = round_list(fix_length(entity.total, period_length), 0)
                        for group in entity.items:
                            group.total = round_list(fix_length(group.total, period_length), 0)
                            for flow in group.flows:
                                flow.total = round_list(fix_length(flow.total, period_length), 0)
            # aggregate group totals
            for category in [group_total_operating_profit, group_total_profit_before_taxes, group_total_net_income, group_total_retained_earnings]:
                category.total = round_list(fix_length(category.total, period_length), 0)

        else:
            # single year / 12 month report
            period_length = 12
            start_month = (int(period)-1) * period_length
            # end_month = start_month + period_length
            operating.total = round_list(fix_length(operating.total[start_month:], period_length), 0)
            for category in [direct, indirect, non_operating, taxes, dividends]:
                category.total = round_list(fix_length(category.total[start_month:], period_length), 0)
                # if category == dividends:
                #     for entity in category.items:
                #         entity.total = round_list(fix_length(entity.total[start_month:], period_length), 0)
                #         for group in entity.items:
                #             group.total = round_list(fix_length(group.total[start_month:], period_length), 0)
                #             for flow in group.flows:
                #                 flow.total = round_list(fix_length(flow.total[start_month:], period_length), 0)
                # else:
                for flow_report_subcategory in category.items:
                    flow_report_subcategory.total = round_list(fix_length(flow_report_subcategory.total[start_month:], period_length), 0)
                    for entity in flow_report_subcategory.items:
                        entity.total = round_list(fix_length(entity.total[start_month:], period_length), 0)
                        for group in entity.items:
                            group.total = round_list(fix_length(group.total[start_month:], period_length), 0)
                            for flow in group.flows:
                                flow.total = round_list(fix_length(flow.total[start_month:], period_length), 0)
            # aggregate group totals
            for category in [group_total_operating_profit, group_total_profit_before_taxes, group_total_net_income, group_total_retained_earnings]:
                category.total = round_list(fix_length(category.total[start_month:], period_length), 0)

        end = time()

        # 6. serve back the update BS bucket
        return ReportOutput(
            data=[
                operating,
                group_total_operating_profit,
                non_operating,
                group_total_profit_before_taxes,
                taxes,
                group_total_net_income,
                dividends,
                group_total_retained_earnings
            ],
            data_labels=data_labels,
            duration=round((end-start)*1000),
            name=project_container.project.name,
            report_name='Profit & Loss',
            period=period
        )

    @staticmethod
    def build_flow_report(flow_container: InputFlowContainer, period: str, total_decimals: int = 0, offset: int = 0) -> ReportOutput:

        start = time()

        # cached = CacheService.get_flow_report(flow_container, report_type='bs', period=period, total_decimals=total_decimals, offset=offset)
        # if cached:
        #     return ReportOutput(data=cached, duration=round((time() - start) * 1000))

        flow = flow_container.flow

        if flow.profit_loss == 'none' and flow.type != 'loan':
            return ReportOutput(data=[])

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

        mapping = PLService.build_report_mapping(period, years_to_forecast)

        operating = nget(mapping, 'operating.category')
        direct = nget(mapping, 'operating.subcategories.direct.category')
        indirect = nget(mapping, 'operating.subcategories.indirect.category')
        non_operating = nget(mapping, 'non-operating.category')
        taxes = nget(mapping, 'taxes.category')
        dividends = nget(mapping, 'dividends.category')

        # operating_subcategories = nget(mapping, 'operating.subcategories')
        direct_subcategories = nget(mapping, 'operating.subcategories.direct.subcategories')
        indirect_subcategories = nget(mapping, 'operating.subcategories.indirect.subcategories')
        non_operating_subcategories = nget(mapping, 'non-operating.subcategories')
        taxes_subcategories = nget(mapping, 'taxes.subcategories')
        dividends_subcategories = nget(mapping, 'dividends.subcategories')
        group_total_operating_profit = nget(mapping, 'group-total-operating-profit')
        group_total_profit_before_taxes = nget(mapping, 'group-total-profit-before-taxes')
        group_total_net_income = nget(mapping, 'group-total-net-income')
        group_total_retained_earnings = nget(mapping, 'group-total-retained-earnings')

        # 2. build report

        operating.items.append(direct)
        operating.items.append(indirect)
        direct.items.extend(direct_subcategories.values())
        indirect.items.extend(indirect_subcategories.values())
        non_operating.items.extend(non_operating_subcategories.values())
        taxes.items.extend(taxes_subcategories.values())
        dividends.items.extend(dividends_subcategories.values())

        # 3. do flow calculations

        def do_flow_calcs(flow: Flow, offset: int = 0):
            # retained earnings
            total_retained_earnings = zero_total
            if flow.balance_sheet_subcategory == 'retained-earnings':
                unit_recognition = prune_pricing(flow, flow.pricing.recognition)
                total_retained_earnings = apply_offset(get_flow_total(flow, unit_recognition, years_to_forecast), offset)

            # handle total scaling to requested period
            if period == 'yearly':
                total_retained_earnings = fix_length(aggregate_to_yearly(total_retained_earnings, aggregate_offset), years_to_forecast)

            elif period == 'quarterly':
                total_retained_earnings = fix_length(aggregate_to_quarterly(total_retained_earnings, aggregate_offset), years_to_forecast * 4)

            elif period == 'monthly':
                total_retained_earnings = fix_length(total_retained_earnings, years_to_forecast * 12)

            else:
                start_month = (int(period)-1) * 12
                end_month = start_month + 12
                total_retained_earnings = total_retained_earnings[start_month:end_month]

            # 3. apply retained earnings total to selected category

            def update_category(category, subcategory=None, account=None):
                total = round_list(total_retained_earnings, total_decimals)
                # TODO Make adding flows with no values an option
                # if useful_len(total_retained_earnings) > 0:
                if True:
                    account.raw_total = total_retained_earnings
                    account.total = total
                    account.has_line_items = True
                    if subcategory:
                        subcategory.total = sum_lists(subcategory.total, total)
                        subcategory.has_line_items = True
                    category.has_line_items = True
                    category.total = sum_lists(category.total, total)
                    category.has_line_items = True
                    group = find_create_group_tree(account, flow, total)
                    group.flows.append(ReportFlow(id=flow.id, name=flow.name, type=flow.type, group_id=flow.group_id, total=total))

            if flow.profit_loss != 'none' and flow.profit_loss_subcategory:

                target_category = None
                target_subcategory = None
                target_account = None
                # check for nested categorization
                if flow.profit_loss == 'direct':
                    target_category = operating
                    target_subcategory = direct
                    target_account = direct_subcategories[flow.profit_loss_subcategory]

                if flow.profit_loss == 'indirect':
                    if flow.cash_flow == 'operating' or flow.profit_loss_subcategory == 'depreciation':
                        target_category = operating
                        target_subcategory = indirect
                        target_account = indirect_subcategories[flow.profit_loss_subcategory]
                    else:
                        target_category = non_operating
                        target_account = non_operating_subcategories[flow.profit_loss_subcategory]

                if flow.profit_loss == 'taxes':
                    target_category = taxes
                    target_account = taxes_subcategories[flow.profit_loss_subcategory]

                if flow.profit_loss == 'dividends':
                    target_category = dividends
                    # target_account = target_category
                    target_account = dividends_subcategories[flow.profit_loss_subcategory]

                update_category(target_category, target_subcategory, target_account)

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
        group_total_operating_profit.total = sum_lists(direct.total, indirect.total)
        group_total_profit_before_taxes.total = sum_lists(group_total_operating_profit.total, non_operating.total)
        group_total_net_income.total = substract_lists(group_total_profit_before_taxes.total, taxes.total)
        group_total_retained_earnings.total = sum_lists(group_total_net_income.total, dividends.total)

        # return ReportOutput(data=[target_category] if target_category else [])
        return ReportOutput(
            data=[
                operating,
                group_total_operating_profit,
                non_operating,
                group_total_profit_before_taxes,
                taxes,
                group_total_net_income,
                dividends,
                group_total_retained_earnings
            ],
            data_labels=data_labels,
            duration=round((time()-start)*1000),
            name=flow.name,
            report_name='Profit & Loss',
            period=period
        )

    @staticmethod
    def build_report_mapping(period: str, years_to_forecast: int):

        zero_total = zero_list(period, years_to_forecast)

        mapping = {
            'operating': {
                'category': ReportOutputItem(id='operating', title='Operating', type='category'),
                'subcategories': {
                    'direct': {
                        'category': ReportOutputItem(id='direct', title='Direct', type='section', total_label='Gross Income', total=zero_total),
                        'subcategories': {
                            'revenue': ReportOutputItem(id='revenue', title='Revenue', type='item', total=zero_total, raw_total=zero_total),
                            'cogs': ReportOutputItem(id='cogs', title='COGS', type='item', total=zero_total, raw_total=zero_total)
                        }
                    },
                    'indirect': {
                        'category': ReportOutputItem(id='indirect', title='Indirect', type='section', total_label='Total Indirect', total=zero_total),
                        'subcategories': {
                            'sga': ReportOutputItem(id='sga', title='SG&A', total=zero_total, raw_total=zero_total),
                            'unusual-income': ReportOutputItem(id='unusual-income', title='Unusual Income', total=zero_total, raw_total=zero_total),
                            'unusual-expense': ReportOutputItem(id='unusual-expense', title='Unusual Expense', total=zero_total, raw_total=zero_total),
                            'other-income': ReportOutputItem(id='other-income', title='Other Income', total=zero_total, raw_total=zero_total),
                            'other-expense': ReportOutputItem(id='other-expense', title='Other Expense', total=zero_total, raw_total=zero_total),
                            'interest-income': ReportOutputItem(id='interest-income', title='Interest Income', total=zero_total, raw_total=zero_total),
                            'interest-expense': ReportOutputItem(id='interest-expense', title='Interest Expense', total=zero_total, raw_total=zero_total),
                            'depreciation': ReportOutputItem(id='depreciation', title='Depreciation & Amortization', total=zero_total, raw_total=zero_total)
                        }
                    }
                }
            },
            'group-total-operating-profit': ReportOutputItem(id='group-total-operating-profit', type='total', total_label='Operating Profit', total=zero_total),
            'non-operating': {
                'category': ReportOutputItem(id='non-operating', title='Non Operating', type='category', total_label='Total Non Operating', total=zero_total),
                'subcategories': {
                    'other-income': ReportOutputItem(id='non-operating-income', title='Other Income', total=zero_total, raw_total=zero_total),
                    'other-expense': ReportOutputItem(id='non-operating-expense', title='Other Expense', total=zero_total, raw_total=zero_total),
                    'interest-income': ReportOutputItem(id='interest-income', title='Interest Income', total=zero_total, raw_total=zero_total),
                    'interest-expense': ReportOutputItem(id='interest-expense', title='Interest Expense', total=zero_total, raw_total=zero_total)
                }
            },
            'group-total-profit-before-taxes': ReportOutputItem(id='group-total-profit-before-taxes', type='total', total_label='Profit Before Taxes', total=zero_total),
            'taxes': {
                'category': ReportOutputItem(id='taxes', title='Taxes', type='category', total_label='Total Taxes', total=zero_total),
                'subcategories': {
                    'taxes-operating': ReportOutputItem(id='taxes-operating', title='Operating', total=zero_total, raw_total=zero_total),
                    'taxes-investing': ReportOutputItem(id='taxes-investing', title='Investing', total=zero_total, raw_total=zero_total),
                    'taxes-financing': ReportOutputItem(id='taxes-financing', title='Financing', total=zero_total, raw_total=zero_total)
                }
            },
            'group-total-net-income': ReportOutputItem(id='group-total-net-income', type='total', total_label='Total Net Income', total=zero_total),
            'dividends': {
                'category': ReportOutputItem(id='dividends', title='Dividends', type='category', total_label='Total Dividends', total=zero_total),
                'subcategories': {
                    'dividends': ReportOutputItem(id='dividends', title='Dividends', total=zero_total, raw_total=zero_total),
                }
            },
            'group-total-retained-earnings': ReportOutputItem(id='group-total-retained-earnings', type='total', total_label='Retained Earnings', total=zero_total)
        }
        return mapping


@memory.cache
def get_pl_flow_report(flow, years_to_forecast):
    offset = flow.start_offset or 0
    flow_container = InputFlowContainer(min_years=years_to_forecast, flow=flow)
    return PLService.build_flow_report(flow_container, period='monthly', total_decimals=8, offset=offset)
