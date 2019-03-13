from math import ceil
from typing import Sequence
from src.utils.common import element, diff_month, parse_ymd, find_by_id
from src.models import InputProjectContainer, InputFlowContainer, ReportOutput, ReportOutputCategoryItem, \
    ReportOutputItem, ReportFlow

from src.utils.flow_utils import \
    useful_len, \
    fix_length, \
    negate_list, \
    sum_lists, \
    sum_many_lists, \
    substract_lists, \
    add_to_total_with_offset, \
    cumulative_sum,\
    apply_growth, \
    apply_qty, \
    get_allocation, \
    apply_seasonality, \
    round_list, \
    get_forecast_length, \
    prune_pricing, \
    zero_list, \
    get_offset_to_project, \
    find_create_assembly_tree, \
    apply_offset


class BSService:

    def build_project_report(self, project_container: InputProjectContainer, period: str) -> ReportOutput:

        offsets = [get_offset_to_project(project_container.project, flow) for flow in project_container.flows]
        years_to_forecast = [get_forecast_length(flow) + ceil(offset / 12) for flow, offset in zip(project_container.flows, offsets)]
        years_to_forecast = ceil(max(project_container.min_years, *years_to_forecast))

        # 1. initialize the report components (categories and subcategories and zero totals)

        mapping = self.build_report_mapping('monthly', years_to_forecast)

        assets = mapping['assets']['category']
        liabilities_equity = mapping['liabilities_equity']['category']
        liabilities = mapping['liabilities_equity']['subcategories']['liabilities']['category']
        equity = mapping['liabilities_equity']['subcategories']['equity']['category']
        assets_subcategories = mapping['assets']['subcategories']
        liabilities_subcategories = mapping['liabilities_equity']['subcategories']['liabilities']['subcategories']
        equity_subcategories = mapping['liabilities_equity']['subcategories']['equity']['subcategories']

        # 2. build report

        assets.items.extend(assets_subcategories.values())
        liabilities.items.extend(liabilities_subcategories.values())
        equity.items.extend(equity_subcategories.values())

        liabilities_equity.items.append(liabilities)
        liabilities_equity.items.append(equity)

        # 3. Generate report for each flow and aggregate totals

        for flow in project_container.flows:

            # determine project to flow date offset
            offset = 0
            if project_container.project.start_period and flow.start_period:
                d1 = parse_ymd(project_container.project.start_period)
                d2 = parse_ymd(flow.start_period)
                offset = diff_month(d2, d1)

            flow_container = InputFlowContainer(min_years=years_to_forecast, flow=flow)
            # get all monthly periods
            flow_report = self.build_flow_report(flow_container, period='monthly', total_decimals=8, offset=offset)
            flow_report_assets = find_by_id(flow_report.report, 'assets')
            flow_report_liabilities_equity = find_by_id(flow_report.report, 'liabilities-equity')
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
                    report_entity = find_by_id(report_subcategory.items, flow_entity.id)
                    if report_entity is None:
                        report_subcategory.items.append(flow_entity)
                    else:
                        report_entity.total = sum_lists(report_entity.total, flow_report_subcategory.total)
                        report_assembly = find_by_id(report_entity.items, flow.assembly_id)
                        flow_assembly = flow_entity.items[0]
                        if report_assembly is None:
                            report_entity.items.append(flow_assembly)
                        else:
                            report_assembly.total = sum_lists(report_assembly.total, flow_assembly.total)
                            flow_assembly = flow_entity.items[0]
                            report_assembly.flows.extend(flow_assembly.flows)

            for flow_report_subcategory in flow_report_liabilities.items:
                report_subcategory = find_by_id(liabilities.items, flow_report_subcategory.id)
                report_subcategory.total = sum_lists(report_subcategory.total, flow_report_subcategory.total)
                for flow_entity in flow_report_subcategory.items:
                    report_entity = find_by_id(report_subcategory.items, flow_entity.id)
                    if report_entity is None:
                        report_subcategory.items.append(flow_entity)
                    else:
                        report_entity.total = sum_lists(report_entity.total, flow_report_subcategory.total)
                        report_assembly = find_by_id(report_entity.items, flow.assembly_id)
                        flow_assembly = flow_entity.items[0]
                        if report_assembly is None:
                            report_entity.items.append(flow_assembly)
                        else:
                            report_assembly.total = sum_lists(report_assembly.total, flow_assembly.total)
                            flow_assembly = flow_entity.items[0]
                            report_assembly.flows.extend(flow_assembly.flows)

            for flow_report_subcategory in flow_report_equity.items:
                report_subcategory = find_by_id(equity.items, flow_report_subcategory.id)
                report_subcategory.total = sum_lists(report_subcategory.total, flow_report_subcategory.total)
                for flow_entity in flow_report_subcategory.items:
                    report_entity = find_by_id(report_subcategory.items, flow_entity.id)
                    if report_entity is None:
                        report_subcategory.items.append(flow_entity)
                    else:
                        report_entity.total = sum_lists(report_entity.total, flow_report_subcategory.total)
                        report_assembly = find_by_id(report_entity.items, flow.assembly_id)
                        flow_assembly = flow_entity.items[0]
                        if report_assembly is None:
                            report_entity.items.append(flow_assembly)
                        else:
                            report_assembly.total = sum_lists(report_assembly.total, flow_assembly.total)
                            flow_assembly = flow_entity.items[0]
                            report_assembly.flows.extend(flow_assembly.flows)

        # crop or aggregate totals to the requested period
        if period in {'yearly', 'quarterly', 'monthly'}:
            snapshot_period = (11, 12) if period == 'yearly' else (2, 3) if period == 'quarterly' else (0, 1)
            len = years_to_forecast if period == 'yearly' else years_to_forecast * 4 if period == 'quarterly' else years_to_forecast * 12
            assets.total = round_list(assets.total[snapshot_period[0]::snapshot_period[1]], 0)
            liabilities_equity.total = round_list(liabilities_equity.total[snapshot_period[0]::snapshot_period[1]], 0)
            liabilities.total = round_list(liabilities.total[snapshot_period[0]::snapshot_period[1]], 0)
            equity.total = round_list(equity.total[snapshot_period[0]::snapshot_period[1]], 0)
            for line in assets.items:
                line.total = round_list(line.total[snapshot_period[0]::snapshot_period[1]], 0)
                for entity in line.items:
                    entity.total = fix_length(round_list(entity.total[snapshot_period[0]::snapshot_period[1]], 0), len)
                    for assembly in entity.items:
                        assembly.total = fix_length(round_list(assembly.total[snapshot_period[0]::snapshot_period[1]], 0), len)
                        for flow in assembly.flows:
                            flow.total = fix_length(round_list(flow.total[snapshot_period[0]::snapshot_period[1]], 0), len)

            for line in liabilities.items:
                line.total = round_list(line.total[snapshot_period[0]::snapshot_period[1]], 0)
                for entity in line.items:
                    entity.total = fix_length(round_list(entity.total[snapshot_period[0]::snapshot_period[1]], 0), len)
                    for assembly in entity.items:
                        assembly.total = fix_length(round_list(assembly.total[snapshot_period[0]::snapshot_period[1]], 0), len)
                        for flow in assembly.flows:
                            flow.total = fix_length(round_list(flow.total[snapshot_period[0]::snapshot_period[1]], 0), len)

            for line in equity.items:
                line.total = round_list(line.total[snapshot_period[0]::snapshot_period[1]], 0)
                for entity in line.items:
                    entity.total = fix_length(round_list(entity.total[snapshot_period[0]::snapshot_period[1]], 0), len)
                    for assembly in entity.items:
                        assembly.total = fix_length(round_list(assembly.total[snapshot_period[0]::snapshot_period[1]], 0), len)
                        for flow in assembly.flows:
                            flow.total = fix_length(round_list(flow.total[snapshot_period[0]::snapshot_period[1]], 0), len)

        else:
            len = 12
            start_month = (int(period)-1) * len
            # end_month = start_month + len
            assets.total = fix_length(round_list(assets.total[start_month:], 0), len)
            liabilities_equity.total = fix_length(round_list(liabilities_equity.total[start_month:], 0), len)
            liabilities.total = fix_length(round_list(liabilities.total[start_month:], 0), len)
            equity.total = fix_length(round_list(equity.total[start_month:], 0), len)

            for line in assets.items:
                line.total = fix_length(round_list(line.total[start_month:], 0), len)
                for entity in line.items:
                    entity.total = fix_length(round_list(entity.total[start_month:], 0), len)
                    for assembly in entity.items:
                        assembly.total = fix_length(round_list(assembly.total[start_month:], 0), len)
                        for flow in assembly.flows:
                            flow.total = fix_length(round_list(flow.total[start_month:], 0), len)

            for line in liabilities.items:
                line.total = fix_length(round_list(line.total[start_month:], 0), len)
                for entity in line.items:
                    entity.total = fix_length(round_list(entity.total[start_month:], 0), len)
                    for assembly in entity.items:
                        assembly.total = fix_length(round_list(assembly.total[start_month:], 0), len)
                        for flow in assembly.flows:
                            flow.total = fix_length(round_list(flow.total[start_month:], 0), len)

            for line in equity.items:
                line.total = fix_length(round_list(line.total[start_month:], 0), len)
                for entity in line.items:
                    entity.total = fix_length(round_list(entity.total[start_month:], 0), len)
                    for assembly in entity.items:
                        assembly.total = fix_length(round_list(assembly.total[start_month:], 0), len)
                        for flow in assembly.flows:
                            flow.total = fix_length(round_list(flow.total[start_month:], 0), len)

        # 6. serve back the update BS bucket

        return ReportOutput(report=[assets, liabilities_equity])

    def build_flow_report(self, flow_container: InputFlowContainer, period: str, total_decimals: int = 0, offset: int = 0) -> ReportOutput:

        flow = flow_container.flow

        years_to_forecast = max(flow_container.min_years, get_forecast_length(flow) + ceil(offset / 12))

        # 1. initialize the report components (categories and subcategories and zero totals)

        mapping = self.build_report_mapping(period, years_to_forecast)

        assets = mapping['assets']['category']
        liabilities_equity = mapping['liabilities_equity']['category']
        liabilities = mapping['liabilities_equity']['subcategories']['liabilities']['category']
        equity = mapping['liabilities_equity']['subcategories']['equity']['category']
        assets_subcategories = mapping['assets']['subcategories']
        liabilities_subcategories = mapping['liabilities_equity']['subcategories']['liabilities']['subcategories']
        equity_subcategories = mapping['liabilities_equity']['subcategories']['equity']['subcategories']

        # 2. do flow calculations

        unit_cash = prune_pricing(flow_container.flow, flow.pricing.cash)
        unit_recognition = prune_pricing(flow_container.flow, flow.pricing.recognition)
        unit_invoice = prune_pricing(flow_container.flow, flow.pricing.invoice)

        unit_cash_cumul = cumulative_sum(fix_length(unit_cash, years_to_forecast * 12))
        unit_recognition_cumul = cumulative_sum(fix_length(unit_recognition, years_to_forecast * 12))
        unit_invoice_cumul = cumulative_sum(fix_length(unit_invoice, years_to_forecast * 12))

        recog_cash_delta = substract_lists(unit_recognition_cumul, unit_cash_cumul)
        recog_cash_delta = recog_cash_delta[:useful_len(recog_cash_delta)]
        invoice_cash_delta = substract_lists(unit_invoice_cumul, unit_cash_cumul)
        invoice_cash_delta = invoice_cash_delta[:useful_len(invoice_cash_delta)]

        # cash
        total_cash = apply_offset(self.get_flow_total(flow_container, unit_cash), offset)
        total_cash_cumul = cumulative_sum(total_cash)

        # recognition
        total_recognition = apply_offset(self.get_flow_total(flow_container, unit_recognition), offset)

        # retained earnings
        total_retained_earnings = cumulative_sum(total_recognition)

        # receivable
        max_len = max(len(invoice_cash_delta), len(unit_recognition_cumul), len(unit_invoice_cumul))
        zip_receivable_payable = list(zip(
            fix_length(invoice_cash_delta, max_len),
            fix_length(unit_recognition_cumul, max_len),
            fix_length(unit_invoice_cumul, max_len)
        ))

        # unit_receivable = [receivable if receivable > 0 else 0 for receivable in recog_cash_delta]
        unit_receivable = [receivable if receivable >= 0 and invoice <= recog else 0
                           for receivable, recog, invoice in zip_receivable_payable]
        unit_receivable = unit_receivable[:useful_len(unit_receivable)]
        total_receivable = apply_offset(self.get_flow_total(flow_container, unit_receivable), offset)

        # unearned
        unit_unearned = [unearned if unearned < 0 else 0 for unearned in recog_cash_delta]
        unit_unearned = unit_unearned[:useful_len(unit_unearned)]
        total_unearned = apply_offset(self.get_flow_total(flow_container, unit_unearned), offset)

        # payable
        unit_payable = [payable if payable < 0 and invoice >= recog else 0
                        for payable, recog, invoice in zip_receivable_payable]
        unit_payable = unit_payable[:useful_len(unit_payable)]
        total_payable = apply_offset(self.get_flow_total(flow_container, unit_payable), offset)

        # prepaid
        unit_prepaid = [-prepaid if prepaid > 0 else 0 for prepaid in recog_cash_delta]
        total_prepaid = apply_offset(self.get_flow_total(flow_container, unit_prepaid), offset)

        # accrued income
        unit_accrued_income = [delta if delta > 0 else 0 for delta in recog_cash_delta]
        unit_accrued_income = substract_lists(unit_accrued_income, unit_receivable)
        total_accrued_income = apply_offset(self.get_flow_total(flow_container, unit_accrued_income), offset)

        # accrued income
        unit_accrued_expense = [delta if delta < 0 else 0 for delta in recog_cash_delta]
        unit_accrued_expense = substract_lists(unit_accrued_expense, unit_payable)
        total_accrued_expense = apply_offset(self.get_flow_total(flow_container, unit_accrued_expense), offset)

        # depreciation
        # depreciation_start_month = len(unit_recognition)
        # salvage_value = 0
        # asset_useful_life_in_months = flow.asset_useful_life * 12
        # depreciation_per_month = (sum(unit_recognition) - salvage_value) / asset_useful_life_in_months if asset_useful_life_in_months > 0 else 0
        # unit_total_depreciation = pad([depreciation_per_month] * asset_useful_life_in_months, depreciation_start_month)
        # total_depreciation = apply_offset(self.get_flow_total(flow_container, unit_total_depreciation), offset)
        # total_depreciation_cumul = cumulative_sum(total_depreciation)

        # handle total scaling to requested period
        if period in {'yearly', 'quarterly', 'monthly'}:
            snapshot_period = (11, 12, 1) if period == 'yearly' else (2, 3, 4) if period == 'quarterly' else (0, 1, 12)
            length_in_years_or_quarters = years_to_forecast * snapshot_period[2]
            total_cash_cumul = fix_length(total_cash_cumul[snapshot_period[0]::snapshot_period[1]], length_in_years_or_quarters)
            total_receivable = fix_length(total_receivable[snapshot_period[0]::snapshot_period[1]], length_in_years_or_quarters)
            total_unearned = fix_length(total_unearned[snapshot_period[0]::snapshot_period[1]], length_in_years_or_quarters)
            total_payable = fix_length(total_payable[snapshot_period[0]::snapshot_period[1]], length_in_years_or_quarters)
            total_retained_earnings = fix_length(total_retained_earnings[snapshot_period[0]::snapshot_period[1]], length_in_years_or_quarters)
            total_prepaid = fix_length(total_prepaid[snapshot_period[0]::snapshot_period[1]], length_in_years_or_quarters)
            total_accrued_income = fix_length(total_accrued_income[snapshot_period[0]::snapshot_period[1]], length_in_years_or_quarters)
            total_accrued_expense = fix_length(total_accrued_expense[snapshot_period[0]::snapshot_period[1]], length_in_years_or_quarters)
            # total_depreciation_cumul = fix_length(total_depreciation_cumul[snapshot_period[0]::snapshot_period[1]], length_in_years_or_quarters)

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
        total = round_list(total_cash_cumul, total_decimals)
        if useful_len(total) > 0:
            assets_subcategories['cash'].raw_total = total_cash_cumul
            assets_subcategories['cash'].total = total
            category = find_create_assembly_tree(assets_subcategories['cash'], flow, total)
            category.flows.append(
                ReportFlow(id=flow.id, name=flow.name, type=flow.type, project_id=flow.project_id, entity_id=flow.entity_id, assembly_id=flow.assembly_id, total=total))
        if flow.type == 'inflow':
            # receivable
            total = round_list(total_receivable, total_decimals)
            if useful_len(total) > 0:
                assets_subcategories['receivable'].raw_total = total_receivable
                assets_subcategories['receivable'].total = total
                category = find_create_assembly_tree(assets_subcategories['receivable'], flow, total)
                category.flows.append(
                    ReportFlow(id=flow.id, name=flow.name, type=flow.type, project_id=flow.project_id, entity_id=flow.entity_id, assembly_id=flow.assembly_id, total=total))
            # unearned
            total = round_list(negate_list(total_unearned), total_decimals)
            if useful_len(total) > 0:
                liabilities_subcategories['unearned'].raw_total = negate_list(total_unearned)
                liabilities_subcategories['unearned'].total = total
                category = find_create_assembly_tree(liabilities_subcategories['unearned'], flow, total)
                category.flows.append(
                    ReportFlow(id=flow.id, name=flow.name, type=flow.type, project_id=flow.project_id, entity_id=flow.entity_id, assembly_id=flow.assembly_id, total=total))
            # accrued-income
            total = round_list(total_accrued_income, total_decimals)
            if useful_len(total) > 0:
                assets_subcategories['accrued-income'].raw_total = total_accrued_income
                assets_subcategories['accrued-income'].total = total
                category = find_create_assembly_tree(assets_subcategories['accrued-income'], flow, total)
                category.flows.append(
                    ReportFlow(id=flow.id, name=flow.name, type=flow.type, project_id=flow.project_id, entity_id=flow.entity_id, assembly_id=flow.assembly_id, total=total))

        else:
            # payable
            total = round_list(negate_list(total_payable), total_decimals)
            if useful_len(total) > 0:
                liabilities_subcategories['payable'].raw_total = negate_list(total_payable)
                liabilities_subcategories['payable'].total = total
                category = find_create_assembly_tree(liabilities_subcategories['payable'], flow, total)
                category.flows.append(
                    ReportFlow(id=flow.id, name=flow.name, type=flow.type, project_id=flow.project_id, entity_id=flow.entity_id, assembly_id=flow.assembly_id, total=total))
            # prepaid-expenses or capitalized asset
            target_subcategory = assets_subcategories['capitalized-assets']\
                if flow.profit_loss_subcategory == 'depreciation' \
                else assets_subcategories['prepaid-expenses']
            total = round_list(negate_list(total_prepaid), total_decimals)
            if useful_len(total) > 0:
                target_subcategory.raw_total = negate_list(total_prepaid)
                target_subcategory.total = total
                category = find_create_assembly_tree(target_subcategory, flow, total)
                category.flows.append(
                    ReportFlow(id=flow.id, name=flow.name, type=flow.type, project_id=flow.project_id, entity_id=flow.entity_id, assembly_id=flow.assembly_id, total=total))
            # # accumulated-depreciation
            # total = round_list(negate_list(total_depreciation_cumul), total_decimals)
            # assets_subcategories['accumulated-depreciation'].raw_total = negate_list(total_depreciation_cumul)
            # assets_subcategories['accumulated-depreciation'].total = total
            # assets_subcategories['accumulated-depreciation'].flows.append(
            #     ReportFlow(id=flow.id, name=flow.name, type=flow.type, project_id=flow.project_id, entity_id=flow.entity_id, assembly_id=flow.assembly_id, total=total))
            # accrued-expense
            total = round_list(negate_list(total_accrued_expense), total_decimals)
            if useful_len(total) > 0:
                liabilities_subcategories['accrued-expense'].raw_total = negate_list(total_accrued_expense)
                liabilities_subcategories['accrued-expense'].total = total
                category = find_create_assembly_tree(liabilities_subcategories['accrued-expense'], flow, total)
                category.flows.append(
                    ReportFlow(id=flow.id, name=flow.name, type=flow.type, project_id=flow.project_id, entity_id=flow.entity_id, assembly_id=flow.assembly_id, total=total))

        # apply intermediary retained earnings total to selected category

        if flow.balance_sheet and flow.balance_sheet_subcategory:
            map_to_category = {
                'assets': assets_subcategories,
                'liabilities': liabilities_subcategories,
                'equity': equity_subcategories
            }
            target_subcategory = map_to_category[flow.balance_sheet][flow.balance_sheet_subcategory]
            if target_subcategory and useful_len(total_retained_earnings) > 0:
                raw_total = total_retained_earnings
                raw_total = negate_list(raw_total) if flow.balance_sheet == 'assets' else raw_total
                total = round_list(raw_total, total_decimals)
                target_subcategory.raw_total = raw_total
                target_subcategory.total = total
                category = find_create_assembly_tree(target_subcategory, flow, total)
                category.flows.append(ReportFlow(id=flow.id, name=flow.name, type=flow.type, project_id=flow.project_id, entity_id=flow.entity_id, assembly_id=flow.assembly_id, total=total))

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

        # 6. serve back the update BS bucket

        return ReportOutput(report=[assets, liabilities_equity])

    @staticmethod
    def get_flow_total(flow_container: InputFlowContainer, pricing: Sequence[float]):

        flow = flow_container.flow
        years_to_forecast = max(flow_container.min_years, get_forecast_length(flow))
        trimmed_forecast_price = flow.forecast.price[:useful_len(flow.forecast.price)]
        # add [0] after trimming list of non-zeros for residual of last year
        trimmed_forecast_quantity = flow.forecast.quantity[:useful_len(flow.forecast.quantity)]
        # loop through  useful growth array
        prior_pricing_with_growth = [0] * years_to_forecast * 12
        total = [*prior_pricing_with_growth]

        for year in range(years_to_forecast):

            # apply growth
            pricing_with_growth = apply_growth(prior_pricing_with_growth, pricing,
                                               trimmed_forecast_price, year)
            prior_pricing_with_growth = pricing_with_growth
            qty = element(trimmed_forecast_quantity, year)

            for month in range(12):

                # apply seasonality
                allocation = get_allocation(flow.seasonality, year * 12 + month)
                pricing_with_allocation = apply_seasonality(pricing_with_growth, allocation)

                # apply quantity
                pricing_with_growth_qty = apply_qty(pricing_with_allocation, qty)

                # add to total array
                total = add_to_total_with_offset(total, pricing_with_growth_qty, year * 12 + month)
        return total

    @staticmethod
    def build_report_mapping(period: str, years_to_forecast: int):

        zero_total = zero_list(period, years_to_forecast)

        mapping = {
            'assets': {
                'category': ReportOutputCategoryItem(id='assets', title='Assets', total_label='Total Assets', total=zero_total),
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
                'category': ReportOutputCategoryItem(id='liabilities-equity', title='Liabilities & Equity',
                                                     total_label='Liabilities & Equity Total', total=zero_total),
                'subcategories': {
                    'liabilities': {
                        'category': ReportOutputCategoryItem(id='liabilities', title='Liabilities', total_label='Total Liabilities',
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
                        'category': ReportOutputCategoryItem(id='equity', title='Equity', total_label='Total Equity',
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
