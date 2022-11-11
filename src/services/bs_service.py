from time import time
from math import ceil
import os
import logging
from src.utils.common import find_by_id, parse_ymd
from src.utils.flow_utils import \
    useful_len, \
    fix_length, \
    negate_list, \
    sum_lists, \
    sum_many_lists, \
    cumulative_sum,\
    round_list, \
    get_forecast_length, \
    prune_pricing, \
    zero_list, \
    find_create_group_tree, \
    apply_offset, \
    substract_lists, \
    get_flow_total, \
    bs_snapshot

from src.models import InputProjectContainer, InputFlowContainer, ReportOutput, ReportOutputItem, ReportFlow, Flow, \
    FlowPricing
from src.services.amortization import generate_payment_schedule
# from src.services.cache_service import CacheService
from src.utils.flow_utils import get_project_report_labels, get_flow_report_labels
from joblib import Parallel, delayed, Memory

from src.utils.common import nget

location = '/tmp/cache'
memory = Memory(location=location, verbose=0)

logger = logging.getLogger('app.services.bs_service')


class BSService:

    def build_project_report(self, project_container: InputProjectContainer, period: str) -> ReportOutput:

        start = time()

        project = project_container.project
        project_offset = parse_ymd(project.start_period).month - 1 if project is not None else 0 # python months are 1-based. so we substract 1.
        fiscal_offset = project.fiscal_start_month - 1 if project is not None else 0
        snapshot_offset = project_offset - fiscal_offset

        offsets = [flow.start_offset or 0 for flow in project_container.flows]
        years_to_forecast = [get_forecast_length(flow) + ceil(offset / 12) + ceil(((flow.start_offset or 0) + snapshot_offset) / 12) for flow, offset in zip(project_container.flows, offsets)]
        # at a minimum show one year column. looks more professional than just showing the report categories without period columns
        years_to_forecast = ceil(max(1, project_container.min_years, *(years_to_forecast or [0])))

        zero_total = zero_list(period, years_to_forecast)
        data_labels = get_project_report_labels(project_container, period, len(zero_total))

        # 1. initialize the report components (categories and subcategories and zero totals)

        mapping = self.build_report_mapping('monthly', years_to_forecast)

        assets = nget(mapping, 'assets.category')
        liabilities_equity = nget(mapping, 'liabilities_equity.category')
        liabilities = nget(mapping, 'liabilities_equity.subcategories.liabilities.category')
        equity = nget(mapping, 'liabilities_equity.subcategories.equity.category')
        assets_subcategories = nget(mapping, 'assets.subcategories')
        liabilities_subcategories = nget(mapping, 'liabilities_equity.subcategories.liabilities.subcategories')
        equity_subcategories = nget(mapping, 'liabilities_equity.subcategories.equity.subcategories')

        # 2. build report

        assets.items.extend(assets_subcategories.values())
        liabilities.items.extend(liabilities_subcategories.values())
        equity.items.extend(equity_subcategories.values())

        liabilities_equity.items.append(liabilities)
        liabilities_equity.items.append(equity)

        assets.has_line_items = True
        liabilities.has_line_items = True
        equity.has_line_items = True


        # 3. Generate report for each flow and aggregate totals

        # flow_reports = [BSService.build_flow_report(flow, years_to_forecast) for flow in project_container.flows]
        flow_reports = Parallel(n_jobs=-1)(delayed(get_bs_flow_report)(flow, years_to_forecast) for flow in project_container.flows)

        for i, flow in enumerate(project_container.flows):
            # for flow in project_container.flows:

            # determine project to flow date offset
            # offset = flow.start_offset or 0

            # flow_container = InputFlowContainer(min_years=years_to_forecast, flow=flow)
            # get all monthly periods
            # flow_report = self.build_flow_report(flow_container, period='monthly', total_decimals=8, offset=offset)
            flow_report = flow_reports[i]
            flow_report_assets = find_by_id(flow_report.data, 'assets')
            flow_report_liabilities_equity = find_by_id(flow_report.data, 'liabilities-equity')
            flow_report_liabilities = find_by_id(flow_report_liabilities_equity.items, 'liabilities')
            flow_report_equity = find_by_id(flow_report_liabilities_equity.items, 'equity')

            # add totals
            assets.total = sum_lists(assets.total, flow_report_assets.total)
            liabilities_equity.total = sum_lists(liabilities_equity.total, flow_report_liabilities_equity.total)
            liabilities.total = sum_lists(liabilities.total, flow_report_liabilities.total)
            equity.total = sum_lists(equity.total, flow_report_equity.total)

            for flow_report_subcategory in flow_report_assets.items:
                report_subcategory = find_by_id(assets.items, flow_report_subcategory.id)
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

            for flow_report_subcategory in flow_report_liabilities.items:
                report_subcategory = find_by_id(liabilities.items, flow_report_subcategory.id)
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

            for flow_report_subcategory in flow_report_equity.items:
                report_subcategory = find_by_id(equity.items, flow_report_subcategory.id)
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
        if period in {'yearly', 'quarterly', 'monthly'}:
            period_length = years_to_forecast if period == 'yearly' else years_to_forecast * 4 if period == 'quarterly' else years_to_forecast * 12
            assets.total = round_list(bs_snapshot(assets.total, period, snapshot_offset), 0)
            liabilities_equity.total = round_list(bs_snapshot(liabilities_equity.total, period, snapshot_offset), 0)
            liabilities.total = round_list(bs_snapshot(liabilities.total, period, snapshot_offset), 0)
            equity.total = round_list(bs_snapshot(equity.total, period, snapshot_offset), 0)
            for line in assets.items:
                line.total = round_list(bs_snapshot(line.total, period, snapshot_offset), 0)
                for entity in line.items:
                    entity.total = fix_length(round_list(bs_snapshot(entity.total, period, snapshot_offset), 0), period_length)
                    for group in entity.items:
                        group.total = fix_length(round_list(bs_snapshot(group.total, period, snapshot_offset), 0), period_length)
                        for flow in group.flows:
                            flow.total = fix_length(round_list(bs_snapshot(flow.total, period, snapshot_offset), 0), period_length)

            for line in liabilities.items:
                line.total = round_list(bs_snapshot(line.total, period, snapshot_offset), 0)
                for entity in line.items:
                    entity.total = fix_length(round_list(bs_snapshot(entity.total, period, snapshot_offset), 0), period_length)
                    for group in entity.items:
                        group.total = fix_length(round_list(bs_snapshot(group.total, period, snapshot_offset), 0), period_length)
                        for flow in group.flows:
                            flow.total = fix_length(round_list(bs_snapshot(flow.total, period, snapshot_offset), 0), period_length)

            for line in equity.items:
                line.total = round_list(bs_snapshot(line.total, period, snapshot_offset), 0)
                for entity in line.items:
                    entity.total = fix_length(round_list(bs_snapshot(entity.total, period, snapshot_offset), 0), period_length)
                    for group in entity.items:
                        group.total = fix_length(round_list(bs_snapshot(group.total, period, snapshot_offset), 0), period_length)
                        for flow in group.flows:
                            flow.total = fix_length(round_list(bs_snapshot(flow.total, period, snapshot_offset), 0), period_length)

        else:
            period_length = 12
            start_month = (int(period)-1) * period_length
            # end_month = start_month + period_length
            assets.total = fix_length(round_list(assets.total[start_month:], 0), period_length)
            liabilities_equity.total = fix_length(round_list(liabilities_equity.total[start_month:], 0), period_length)
            liabilities.total = fix_length(round_list(liabilities.total[start_month:], 0), period_length)
            equity.total = fix_length(round_list(equity.total[start_month:], 0), period_length)

            for line in assets.items:
                line.total = fix_length(round_list(line.total[start_month:], 0), period_length)
                for entity in line.items:
                    entity.total = fix_length(round_list(entity.total[start_month:], 0), period_length)
                    for group in entity.items:
                        group.total = fix_length(round_list(group.total[start_month:], 0), period_length)
                        for flow in group.flows:
                            flow.total = fix_length(round_list(flow.total[start_month:], 0), period_length)

            for line in liabilities.items:
                line.total = fix_length(round_list(line.total[start_month:], 0), period_length)
                for entity in line.items:
                    entity.total = fix_length(round_list(entity.total[start_month:], 0), period_length)
                    for group in entity.items:
                        group.total = fix_length(round_list(group.total[start_month:], 0), period_length)
                        for flow in group.flows:
                            flow.total = fix_length(round_list(flow.total[start_month:], 0), period_length)

            for line in equity.items:
                line.total = fix_length(round_list(line.total[start_month:], 0), period_length)
                for entity in line.items:
                    entity.total = fix_length(round_list(entity.total[start_month:], 0), period_length)
                    for group in entity.items:
                        group.total = fix_length(round_list(group.total[start_month:], 0), period_length)
                        for flow in group.flows:
                            flow.total = fix_length(round_list(flow.total[start_month:], 0), period_length)

        # 6. serve back the update BS bucket

        end = time()

        return ReportOutput(
            data=[assets, liabilities_equity],
            data_labels=data_labels,
            duration=round((end-start)*1000),
            name=project_container.project.name,
            report_name='Balance Sheet',
            period=period
        )

    @staticmethod
    def build_flow_report(flow_container: InputFlowContainer, period: str, total_decimals: int = 0, offset: int = 0) -> ReportOutput:

        start = time()
        flow = flow_container.flow

        project = flow_container.project
        project_offset = parse_ymd(project.start_period).month - 1 if project is not None else 0 # python months are 1-based. so we substract 1.
        flow_offset = flow.start_offset or 0
        fiscal_offset = project.fiscal_start_month - 1 if project is not None else 0
        snapshot_offset = project_offset + flow_offset - fiscal_offset

        min_years = flow_container.min_years
        years_to_forecast = max(min_years, get_forecast_length(flow) + ceil(offset / 12) + ceil(abs(snapshot_offset) / 12))
        zero_total = zero_list(period, years_to_forecast)
        data_labels = get_flow_report_labels(flow_container, period, len(zero_total))

        # cached = CacheService.get_flow_report(flow_container, report_type='bs', period=period, total_decimals=total_decimals, offset=offset)
        # if cached:
        #     return ReportOutput(data=cached, data_labels=data_labels, duration=round((time() - start) * 1000))

        # 1. initialize the report components (categories and subcategories and zero totals)

        mapping = BSService.build_report_mapping(period, years_to_forecast)

        assets = nget(mapping, 'assets.category')
        liabilities_equity = nget(mapping, 'liabilities_equity.category')
        liabilities = nget(mapping, 'liabilities_equity.subcategories.liabilities.category')
        equity = nget(mapping, 'liabilities_equity.subcategories.equity.category')
        assets_subcategories = nget(mapping, 'assets.subcategories')
        liabilities_subcategories = nget(mapping, 'liabilities_equity.subcategories.liabilities.subcategories')
        equity_subcategories = nget(mapping, 'liabilities_equity.subcategories.equity.subcategories')

        assets.has_line_items = True
        liabilities.has_line_items = True
        equity.has_line_items = True

        # 2. do flow calculations

        def do_flow_calcs(flow: Flow, offset: int = 0):
            unit_cash = prune_pricing(flow, flow.pricing.cash)
            unit_recognition = prune_pricing(flow, flow.pricing.recognition)
            unit_invoice = prune_pricing(flow, flow.pricing.invoice)

            unit_cash_cumul = cumulative_sum(fix_length(unit_cash, years_to_forecast * 12))
            unit_recognition_cumul = cumulative_sum(fix_length(unit_recognition, years_to_forecast * 12))
            unit_invoice_cumul = cumulative_sum(fix_length(unit_invoice, years_to_forecast * 12))

            unit_receivable = []
            unit_unearned = []
            unit_payable = []
            unit_prepaid = []
            unit_accrued_income = []
            unit_accrued_expense = []

            for i in range(years_to_forecast * 12):
                cash = unit_cash_cumul[i]
                recog = unit_recognition_cumul[i]
                invoice = unit_invoice_cumul[i]
                invoice_cash_delta = invoice - cash
                recog_cash_delta = recog - cash
                receivable = invoice_cash_delta if recog >= invoice >= cash else 0
                payable = invoice_cash_delta if recog <= invoice < cash else 0
                unearned = recog_cash_delta if recog < cash else 0

                unit_receivable.append(receivable)
                unit_unearned.append(unearned)
                unit_payable.append(payable)
                unit_prepaid.append(-recog_cash_delta if recog > cash else 0)
                unit_accrued_income.append((recog_cash_delta if recog > cash else 0) - receivable)
                unit_accrued_expense.append(unearned - payable)

            # cash
            total_cash = get_flow_total(flow, unit_cash, years_to_forecast)
            total_cash_cumul = apply_offset(cumulative_sum(total_cash), offset)

            # recognition
            total_recognition = apply_offset(get_flow_total(flow, unit_recognition, years_to_forecast), offset)

            # retained earnings
            total_retained_earnings = cumulative_sum(total_recognition)

            # receivable
            unit_receivable = unit_receivable[:useful_len(unit_receivable)]
            total_receivable = apply_offset(get_flow_total(flow, unit_receivable, years_to_forecast), offset)

            # unearned
            unit_unearned = unit_unearned[:useful_len(unit_unearned)]
            total_unearned = apply_offset(get_flow_total(flow, unit_unearned, years_to_forecast), offset)

            # payable
            unit_payable = unit_payable[:useful_len(unit_payable)]
            total_payable = apply_offset(get_flow_total(flow, unit_payable, years_to_forecast), offset)

            # prepaid
            unit_prepaid = unit_prepaid[:useful_len(unit_prepaid)]
            total_prepaid = apply_offset(get_flow_total(flow, unit_prepaid, years_to_forecast), offset)

            # accrued income
            unit_accrued_income = unit_accrued_income[:useful_len(unit_accrued_income)]
            total_accrued_income = apply_offset(get_flow_total(flow, unit_accrued_income, years_to_forecast), offset)

            # accrued expense
            unit_accrued_expense = unit_accrued_expense[:useful_len(unit_accrued_expense)]
            total_accrued_expense = apply_offset(get_flow_total(flow, unit_accrued_expense, years_to_forecast), offset)

            # depreciation
            # depreciation_start_month = len(unit_recognition)
            # salvage_value = 0
            # asset_useful_life_in_months = flow.asset_useful_life * 12
            # depreciation_per_month = (sum(unit_recognition) - salvage_value) / asset_useful_life_in_months if asset_useful_life_in_months > 0 else 0
            # unit_total_depreciation = pad([depreciation_per_month] * asset_useful_life_in_months, depreciation_start_month)
            # total_depreciation = apply_offset(get_flow_total(flow, unit_total_depreciation, years_to_forecast), offset)
            # total_depreciation_cumul = cumulative_sum(total_depreciation)

            # handle total scaling to requested period
            if period in {'yearly', 'quarterly', 'monthly'}:
                length_in_years_or_quarters = years_to_forecast if period == 'yearly' else years_to_forecast * 4 if period == 'quarterly' else years_to_forecast * 12
                total_cash_cumul = fix_length(bs_snapshot(total_cash_cumul, period, snapshot_offset), length_in_years_or_quarters)
                total_receivable = fix_length(bs_snapshot(total_receivable, period, snapshot_offset), length_in_years_or_quarters)
                total_unearned = fix_length(bs_snapshot(total_unearned, period, snapshot_offset), length_in_years_or_quarters)
                total_payable = fix_length(bs_snapshot(total_payable, period, snapshot_offset), length_in_years_or_quarters)
                total_retained_earnings = fix_length(bs_snapshot(total_retained_earnings, period, snapshot_offset), length_in_years_or_quarters)
                total_prepaid = fix_length(bs_snapshot(total_prepaid, period, snapshot_offset), length_in_years_or_quarters)
                total_accrued_income = fix_length(bs_snapshot(total_accrued_income, period, snapshot_offset), length_in_years_or_quarters)
                total_accrued_expense = fix_length(bs_snapshot(total_accrued_expense, period, snapshot_offset), length_in_years_or_quarters)
                # total_depreciation_cumul = fix_length(bs_snapshot(total_depreciation_cumul, period, snapshot_offset), length_in_years_or_quarters)

            else:
                start_month = (int(period)-1) * 12
                end_month = start_month + 12
                total_cash_cumul = total_cash_cumul[start_month:end_month]
                total_receivable = total_receivable[start_month:end_month]
                total_unearned = total_unearned[start_month:end_month]
                total_payable = total_payable[start_month:end_month]
                total_retained_earnings = total_retained_earnings[start_month:end_month]
                total_prepaid = total_prepaid[start_month:end_month]
                total_accrued_income = total_accrued_income[start_month:end_month]
                total_accrued_expense = total_accrued_expense[start_month:end_month]
                # total_depreciation_cumul = total_depreciation_cumul[start_month:end_month]

            # 3. update report components with calculation results
            # TODO Make adding flows with no values an option
            # if True:
            if useful_len(total_cash_cumul) > 0:
                total = round_list(total_cash_cumul, total_decimals)
                assets_subcategories['cash'].has_line_items = True
                assets_subcategories['cash'].raw_total = sum_lists(assets_subcategories['cash'].raw_total, total_cash_cumul)
                assets_subcategories['cash'].total = sum_lists(assets_subcategories['cash'].total, total)
                category = find_create_group_tree(assets_subcategories['cash'], flow, total)
                category.flows.append(
                    ReportFlow(id=flow.id, name=flow.name, type=flow.type, group_id=flow.group_id, total=total))
            if flow.type == 'inflow':
                # receivable
                # TODO Make adding flows with no values an option
                # if True:
                if useful_len(total_receivable) > 0:
                    total = round_list(total_receivable, total_decimals)
                    assets_subcategories['receivable'].has_line_items = True
                    assets_subcategories['receivable'].raw_total = sum_lists(assets_subcategories['receivable'].raw_total, total_receivable)
                    assets_subcategories['receivable'].total = sum_lists(assets_subcategories['receivable'].total, total)
                    category = find_create_group_tree(assets_subcategories['receivable'], flow, total)
                    category.flows.append(
                        ReportFlow(id=flow.id, name=flow.name, type=flow.type, group_id=flow.group_id, total=total))
                # unearned
                # TODO Make adding flows with no values an option
                # if True:
                if useful_len(total_unearned) > 0:
                    total = round_list(negate_list(total_unearned), total_decimals)
                    liabilities_subcategories['unearned'].has_line_items = True
                    liabilities_subcategories['unearned'].raw_total = substract_lists(liabilities_subcategories['unearned'].raw_total, total_unearned)
                    liabilities_subcategories['unearned'].total = sum_lists(liabilities_subcategories['unearned'].total, total)
                    category = find_create_group_tree(liabilities_subcategories['unearned'], flow, total)
                    category.flows.append(
                        ReportFlow(id=flow.id, name=flow.name, type=flow.type, group_id=flow.group_id, total=total))
                # accrued-income
                # TODO Make adding flows with no values an option
                # if True:
                if useful_len(total_accrued_income) > 0:
                    total = round_list(total_accrued_income, total_decimals)
                    assets_subcategories['accrued-income'].has_line_items = True
                    assets_subcategories['accrued-income'].raw_total = sum_lists(assets_subcategories['accrued-income'].raw_total, total_accrued_income)
                    assets_subcategories['accrued-income'].total = sum_lists(assets_subcategories['accrued-income'].total, total)
                    category = find_create_group_tree(assets_subcategories['accrued-income'], flow, total)
                    category.flows.append(
                        ReportFlow(id=flow.id, name=flow.name, type=flow.type, group_id=flow.group_id, total=total))

            else:
                # payable
                # TODO Make adding flows with no values an option
                # if True:
                if useful_len(total_payable) > 0:
                    total = round_list(negate_list(total_payable), total_decimals)
                    liabilities_subcategories['payable'].has_line_items = True
                    liabilities_subcategories['payable'].raw_total = substract_lists(liabilities_subcategories['payable'].raw_total, total_payable)
                    liabilities_subcategories['payable'].total = sum_lists(liabilities_subcategories['payable'].total, total)
                    category = find_create_group_tree(liabilities_subcategories['payable'], flow, total)
                    category.flows.append(
                        ReportFlow(id=flow.id, name=flow.name, type=flow.type, group_id=flow.group_id, total=total))
                # prepaid-expenses or capitalized asset
                # TODO Make adding flows with no values an option
                # if True:
                if useful_len(total_prepaid) > 0:
                    target_subcategory = assets_subcategories['capitalized-assets']\
                        if flow.profit_loss_subcategory == 'depreciation' \
                        else assets_subcategories['prepaid-expenses']
                    total = round_list(negate_list(total_prepaid), total_decimals)
                    target_subcategory.has_line_items = True
                    target_subcategory.raw_total = substract_lists(target_subcategory.raw_total, total_prepaid)
                    target_subcategory.total = sum_lists(target_subcategory.total, total)
                    category = find_create_group_tree(target_subcategory, flow, total)
                    category.flows.append(
                        ReportFlow(id=flow.id, name=flow.name, type=flow.type, group_id=flow.group_id, total=total))
                # # accumulated-depreciation
                # total = round_list(negate_list(total_depreciation_cumul), total_decimals)
                # assets_subcategories['accumulated-depreciation'].raw_total = negate_list(total_depreciation_cumul)
                # assets_subcategories['accumulated-depreciation'].total = total
                # assets_subcategories['accumulated-depreciation'].flows.append(
                #     ReportFlow(id=flow.id, name=flow.name, type=flow.type, group_id=flow.group_id, total=total))
                # accrued-expense
                # TODO Make adding flows with no values an option
                # if True:
                if useful_len(total_accrued_expense) > 0:
                    total = round_list(negate_list(total_accrued_expense), total_decimals)
                    liabilities_subcategories['accrued-expense'].has_line_items = True
                    liabilities_subcategories['accrued-expense'].raw_total = substract_lists(liabilities_subcategories['accrued-expense'].raw_total, total_accrued_expense)
                    liabilities_subcategories['accrued-expense'].total = sum_lists(liabilities_subcategories['accrued-expense'].total, total)
                    category = find_create_group_tree(liabilities_subcategories['accrued-expense'], flow, total)
                    category.flows.append(
                        ReportFlow(id=flow.id, name=flow.name, type=flow.type, group_id=flow.group_id, total=total))

            # apply intermediary retained earnings total to selected category

            if flow.balance_sheet and flow.balance_sheet_subcategory:
                map_to_category = {
                    'assets': assets_subcategories,
                    'liabilities': liabilities_subcategories,
                    'equity': equity_subcategories
                }
                target_subcategory = map_to_category[flow.balance_sheet][flow.balance_sheet_subcategory]
                if target_subcategory:
                    # TODO Make adding flows with no values an option
                    if True:
                    # if useful_len(total_retained_earnings) > 0:
                        raw_total = total_retained_earnings
                        raw_total = negate_list(raw_total) if flow.balance_sheet == 'assets' else raw_total
                        total = round_list(raw_total, total_decimals)
                        target_subcategory.has_line_items = True
                        target_subcategory.raw_total = sum_lists(target_subcategory.raw_total, raw_total)
                        target_subcategory.total = sum_lists(target_subcategory.total, total)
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
                cash_flow=flow.cash_flow,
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

        # 4. aggregate subcategories into subtotals

        list_to_aggregate = [o.raw_total for o in assets_subcategories.values()]
        total = sum_many_lists(*list_to_aggregate)
        assets.total = round_list(total, total_decimals)

        list_to_aggregate = [o.raw_total for o in liabilities_subcategories.values()]
        total = sum_many_lists(*list_to_aggregate)
        liabilities.total = round_list(total, total_decimals)
        liabilities_equity.total = sum_lists(liabilities_equity.total, total)

        list_to_aggregate = [o.raw_total for o in equity_subcategories.values()]
        total = sum_many_lists(*list_to_aggregate)
        equity.total = round_list(total, total_decimals)
        liabilities_equity.total = sum_lists(liabilities_equity.total, total)

        liabilities_equity.total = round_list(liabilities_equity.total, total_decimals)

        # 5. build report

        if flow.profit_loss_subcategory == 'depreciation':
            del assets_subcategories['prepaid-expenses']
        else:
            del assets_subcategories['capitalized-assets']

        assets.items.extend(assets_subcategories.values())
        liabilities.items.extend(liabilities_subcategories.values())
        equity.items.extend(equity_subcategories.values())

        liabilities_equity.items.append(liabilities)
        liabilities_equity.items.append(equity)

        # 6. cache and serve back the update BS bucket

        output = [assets, liabilities_equity]

        # TODO cache output for relevant flow inputs: flow_container (parts of it), period, total_decimals, offset
        # CacheService.set_flow_report(output, flow_container, report_type='bs', period=period, total_decimals=total_decimals, offset=offset)

        return ReportOutput(
            data=output,
            data_labels=data_labels,
            duration=round((time() - start) * 1000),
            name=flow.name,
            report_name='Balance Sheet',
            period=period
        )

    @staticmethod
    def build_report_mapping(period: str, years_to_forecast: int):

        zero_total = zero_list(period, years_to_forecast)

        mapping = {
            'assets': {
                'category': ReportOutputItem(id='assets', title='Assets', type='category', total_label='Total Assets', total=zero_total),
                'subcategories': {
                    'cash': ReportOutputItem(id='cash', title='Cash', total=zero_total, raw_total=zero_total),
                    'receivable': ReportOutputItem(id='receivable', title='Receivable', total=zero_total, raw_total=zero_total),
                    'prepaid-expenses': ReportOutputItem(id='prepaid-expenses', title='Prepaid Expenses', total=zero_total, raw_total=zero_total),
                    'accrued-income': ReportOutputItem(id='accrued-income', title='Accrued Income', total=zero_total, raw_total=zero_total),
                    'capitalized-assets': ReportOutputItem(id='capitalized-assets', title='Capitalized Assets', total=zero_total, raw_total=zero_total),
                    # 'work-in-process': ReportOutputItem(id='work-in-process', title='Work In Process', total=zero_total, raw_total=zero_total),
                    # 'accumulated-depreciation': ReportOutputItem(id='accumulated-depreciation',
                    #                                              title='Accumulated Depreciation', total=zero_total, raw_total=zero_total),
                    'inventory': ReportOutputItem(id='inventory', title='Inventory', total=zero_total, raw_total=zero_total),
                    'securities': ReportOutputItem(id='securities', title='Securities', total=zero_total, raw_total=zero_total),
                    'other-assets': ReportOutputItem(id='other-assets', title='Other Assets', total=zero_total, raw_total=zero_total)
                }
            },
            'liabilities_equity': {
                'category': ReportOutputItem(id='liabilities-equity', type='category',
                                                     total_label='Liabilities & Equity Total', total=zero_total),
                'subcategories': {
                    'liabilities': {
                        'category': ReportOutputItem(id='liabilities', title='Liabilities', type='category', total_label='Total Liabilities',
                                                             total=zero_total),
                        'subcategories': {
                            'accrued-expense': ReportOutputItem(id='accrued-expense', title='Accrued Expense',
                                                                total=zero_total, raw_total=zero_total),
                            'payable': ReportOutputItem(id='payable', title='Payable', total=zero_total,
                                                        raw_total=zero_total),
                            'unearned': ReportOutputItem(id='unearned', title='Unearned', total=zero_total,
                                                         raw_total=zero_total),
                            'debt': ReportOutputItem(id='debt', title='Debt', total=zero_total, raw_total=zero_total),
                            'other-liabilities': ReportOutputItem(id='other-liabilities', title='Other Liabilities',
                                                                  total=zero_total, raw_total=zero_total)
                        }
                    },
                    'equity': {
                        'category': ReportOutputItem(id='equity', title='Equity', type='category', total_label='Total Equity',
                                                             total=zero_total),
                        'subcategories': {
                            'funding': ReportOutputItem(id='funding', title='Funding', total=zero_total,
                                                        raw_total=zero_total),
                            'other-equity': ReportOutputItem(id='other-equity', title='Other Equity', total=zero_total,
                                                             raw_total=zero_total),
                            'retained-earnings': ReportOutputItem(id='retained-earnings', title='Retained Earnings',
                                                                  total=zero_total, raw_total=zero_total)
                        }
                    }
                }
            }
        }
        return mapping

@memory.cache
def get_bs_flow_report(flow, years_to_forecast):
    # sys.stdout = open(str(os.getpid()) + ".out", "a")
    # sys.stderr = open(str(os.getpid()) + "_error.out", "a")
    # print('stdout initialized')
    offset = flow.start_offset or 0
    flow_container = InputFlowContainer(min_years=years_to_forecast, flow=flow)
    logger.debug('Processing flow %s with process id: %s', flow.name, os.getpid())
    return BSService.build_flow_report(flow_container, period='monthly', total_decimals=8, offset=offset)
