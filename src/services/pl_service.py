from typing import Sequence
from math import ceil
from src.utils.common import element, find_by_id
from src.models import InputProjectContainer, InputFlowContainer, ReportOutput, ReportOutputCategoryItem, \
    ReportOutputItem, ReportFlow

from src.utils.flow_utils import \
    useful_len, \
    fix_length, \
    aggregate_to_yearly, \
    aggregate_to_quarterly, \
    add_to_total_with_offset, \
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
    sum_lists, \
    apply_offset


class PLService:

    def build_project_report(self, project_container: InputProjectContainer, period: str) -> ReportOutput:

        offsets = [get_offset_to_project(project_container.project, flow) for flow in project_container.flows]
        years_to_forecast = [get_forecast_length(flow) + ceil(offset / 12) for flow, offset in zip(project_container.flows, offsets)]
        years_to_forecast = ceil(max(project_container.min_years, *years_to_forecast))

        # 1. initialize the report components (categories and subcategories and zero totals)

        mapping = self.build_report_mapping('monthly', years_to_forecast)

        direct = mapping['direct']['category']
        indirect = mapping['indirect']['category']
        non_operating = mapping['non-operating']['category']
        taxes = mapping['taxes']['category']
        dividends = mapping['dividends']['category']

        direct_subcategories = mapping['direct']['subcategories']
        indirect_subcategories = mapping['indirect']['subcategories']
        non_operating_subcategories = mapping['non-operating']['subcategories']
        taxes_subcategories = mapping['taxes']['subcategories']
        # dividends_subcategories = mapping['dividends']['subcategories']

        # 2. build report

        direct.items.extend(direct_subcategories.values())
        indirect.items.extend(indirect_subcategories.values())
        non_operating.items.extend(non_operating_subcategories.values())
        taxes.items.extend(taxes_subcategories.values())
        # dividends.items.extend(dividends_subcategories.values())

        # 3. Generate report for each flow and aggregate totals

        for flow in project_container.flows:

            # determine project to flow date offset
            offset = get_offset_to_project(project_container.project, flow)

            flow_container = InputFlowContainer(min_years=years_to_forecast, flow=flow)
            # get all monthly periods
            flow_report = self.build_flow_report(flow_container, period='monthly', total_decimals=8, offset=offset)
            flow_report_direct = find_by_id(flow_report.report, 'direct')
            flow_report_indirect = find_by_id(flow_report.report, 'indirect')
            flow_report_non_operating = find_by_id(flow_report.report, 'non-operating')
            flow_report_taxes = find_by_id(flow_report.report, 'taxes')
            flow_report_dividends = find_by_id(flow_report.report, 'dividends')

            # add totals
            if flow_report_direct:
                direct.total = sum_lists(direct.total, flow_report_direct.total)
                for flow_report_subcategory in flow_report_direct.items:
                    report_subcategory = find_by_id(direct.items, flow_report_subcategory.id)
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



            if flow_report_indirect:
                indirect.total = add_to_total_with_offset(indirect.total, flow_report_indirect.total, offset)
                for flow_report_subcategory in flow_report_indirect.items:
                    report_subcategory = find_by_id(indirect.items, flow_report_subcategory.id)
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

            if flow_report_non_operating:
                non_operating.total = add_to_total_with_offset(non_operating.total, flow_report_non_operating.total, offset)
                for flow_report_subcategory in flow_report_non_operating.items:
                    report_subcategory = find_by_id(non_operating.items, flow_report_subcategory.id)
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

            if flow_report_taxes:
                taxes.total = add_to_total_with_offset(taxes.total, flow_report_taxes.total, offset)
                for flow_report_subcategory in flow_report_taxes.items:
                    report_subcategory = find_by_id(taxes.items, flow_report_subcategory.id)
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

            if flow_report_dividends:
                report_subcategory = dividends
                report_subcategory.total = sum_lists(report_subcategory.total, flow_report_dividends.total)
                for flow_entity in flow_report_dividends.items:
                    report_entity = find_by_id(report_subcategory.items, flow_entity.id)
                    if report_entity is None:
                        report_subcategory.items.append(flow_entity)
                    else:
                        report_entity.total = sum_lists(report_entity.total, flow_report_dividends.total)
                        report_assembly = find_by_id(report_entity.items, flow.assembly_id)
                        flow_assembly = flow_entity.items[0]
                        if report_assembly is None:
                            report_entity.items.append(flow_assembly)
                        else:
                            report_assembly.total = sum_lists(report_assembly.total, flow_assembly.total)
                            flow_assembly = flow_entity.items[0]
                            report_assembly.flows.extend(flow_assembly.flows)

        # crop or aggregate totals to the requested period
        if period == 'yearly':
            len = years_to_forecast
            for category in [direct, indirect, non_operating, taxes, dividends]:
                category.total = fix_length(round_list(aggregate_to_yearly(category.total), 0), len)
                if category == dividends:
                    for entity in category.items:
                        entity.total = fix_length(round_list(aggregate_to_yearly(entity.total), 0), len)
                        for assembly in entity.items:
                            assembly.total = fix_length(round_list(aggregate_to_yearly(assembly.total), 0), len)
                            for flow in assembly.flows:
                                flow.total = fix_length(round_list(aggregate_to_yearly(flow.total), 0), len)
                else:
                    for flow_report_subcategory in category.items:
                        flow_report_subcategory.total = fix_length(round_list(aggregate_to_yearly(flow_report_subcategory.total), 0), len)
                        for entity in flow_report_subcategory.items:
                            entity.total = fix_length(round_list(aggregate_to_yearly(entity.total), 0), len)
                            for assembly in entity.items:
                                assembly.total = fix_length(round_list(aggregate_to_yearly(assembly.total), 0), len)
                                for flow in assembly.flows:
                                    flow.total = fix_length(round_list(aggregate_to_yearly(flow.total), 0), len)

        elif period == 'quarterly':
            len = years_to_forecast * 4
            for category in [direct, indirect, non_operating, taxes, dividends]:
                category.total = fix_length(round_list(aggregate_to_quarterly(category.total), 0), len)
                if category == dividends:
                    for entity in category.items:
                        entity.total = fix_length(round_list(aggregate_to_quarterly(entity.total), 0), len)
                        for assembly in entity.items:
                            assembly.total = fix_length(round_list(aggregate_to_quarterly(assembly.total), 0), len)
                            for flow in assembly.flows:
                                flow.total = fix_length(round_list(aggregate_to_quarterly(flow.total), 0), len)
                else:
                    for flow_report_subcategory in category.items:
                        flow_report_subcategory.total = fix_length(round_list(aggregate_to_quarterly(flow_report_subcategory.total), 0), len)
                        for entity in flow_report_subcategory.items:
                            entity.total = fix_length(round_list(aggregate_to_quarterly(entity.total), 0), len)
                            for assembly in entity.items:
                                assembly.total = fix_length(round_list(aggregate_to_quarterly(assembly.total), 0), len)
                                for flow in assembly.flows:
                                    flow.total = fix_length(round_list(aggregate_to_quarterly(flow.total), 0), len)

        elif period == 'monthly':
            len = years_to_forecast * 12
            for category in [direct, indirect, non_operating, taxes, dividends]:
                category.total = fix_length(round_list(category.total, 0), len)
                if category == dividends:
                    for entity in category.items:
                        entity.total = fix_length(round_list(entity.total, 0), len)
                        for assembly in entity.items:
                            assembly.total = fix_length(round_list(assembly.total, 0), len)
                            for flow in assembly.flows:
                                flow.total = fix_length(round_list(flow.total, 0), len)
                else:
                    for flow_report_subcategory in category.items:
                        flow_report_subcategory.total = fix_length(round_list(flow_report_subcategory.total, 0), len)
                        for entity in flow_report_subcategory.items:
                            entity.total = fix_length(round_list(entity.total, 0), len)
                            for assembly in entity.items:
                                assembly.total = fix_length(round_list(assembly.total, 0), len)
                                for flow in assembly.flows:
                                    flow.total = fix_length(round_list(flow.total, 0), len)

        else:
            len = 12
            start_month = (int(period)-1) * len
            # end_month = start_month + len
            for category in [direct, indirect, non_operating, taxes, dividends]:
                category.total = fix_length(round_list(category.total[start_month:], 0), len)
                if category == dividends:
                    for entity in category.items:
                        entity.total = fix_length(round_list(entity.total[start_month:], 0), len)
                        for assembly in entity.items:
                            assembly.total = fix_length(round_list(assembly.total[start_month:], 0), len)
                            for flow in assembly.flows:
                                flow.total = fix_length(round_list(flow.total[start_month:], 0), len)
                else:
                    for flow_report_subcategory in category.items:
                        flow_report_subcategory.total = fix_length(round_list(flow_report_subcategory.total[start_month:], 0), len)
                        for entity in flow_report_subcategory.items:
                            entity.total = fix_length(round_list(entity.total[start_month:], 0), len)
                            for assembly in entity.items:
                                assembly.total = fix_length(round_list(assembly.total[start_month:], 0), len)
                                for flow in assembly.flows:
                                    flow.total = fix_length(round_list(flow.total[start_month:], 0), len)

        # 6. serve back the update BS bucket
        return ReportOutput(report=[direct, indirect, non_operating, taxes, dividends])

    def build_flow_report(self, flow_container: InputFlowContainer, period: str, total_decimals: int = 0, offset: int = 0) -> ReportOutput:

        flow = flow_container.flow

        if flow.profit_loss == 'none':
            return ReportOutput(report=[])

        years_to_forecast = max(flow_container.min_years, get_forecast_length(flow) + ceil(offset / 12))

        zero_total = zero_list(period, years_to_forecast)

        # 1. initialize the report components (categories and subcategories and zero totals)

        mapping = self.build_report_mapping(period, years_to_forecast)

        direct = mapping['direct']['category']
        indirect = mapping['indirect']['category']
        non_operating = mapping['non-operating']['category']
        taxes = mapping['taxes']['category']
        dividends = mapping['dividends']['category']

        direct_subcategories = mapping['direct']['subcategories']
        indirect_subcategories = mapping['indirect']['subcategories']
        non_operating_subcategories = mapping['non-operating']['subcategories']
        taxes_subcategories = mapping['taxes']['subcategories']
        # dividends_subcategories = mapping['dividends']['subcategories']

        # 2. build report

        direct.items.extend(direct_subcategories.values())
        indirect.items.extend(indirect_subcategories.values())
        non_operating.items.extend(non_operating_subcategories.values())
        taxes.items.extend(taxes_subcategories.values())
        # dividends.items.extend(dividends_subcategories.values())

        # 3. do flow calculations

        # retained earnings
        total_retained_earnings = zero_total
        if flow.balance_sheet_subcategory == 'retained-earnings':
            unit_recognition = prune_pricing(flow_container.flow, flow.pricing.recognition)
            total_retained_earnings = apply_offset(self.get_flow_total(flow_container, unit_recognition), offset)

        # handle total scaling to requested period
        if period == 'yearly':
            total_retained_earnings = fix_length(aggregate_to_yearly(total_retained_earnings), years_to_forecast)

        elif period == 'quarterly':
            total_retained_earnings = fix_length(aggregate_to_quarterly(total_retained_earnings), years_to_forecast * 4)

        elif period == 'monthly':
            total_retained_earnings = fix_length(total_retained_earnings, years_to_forecast * 12)

        else:
            start_month = (int(period)-1) * 12
            end_month = start_month + 12
            total_retained_earnings = total_retained_earnings[start_month:end_month]

        # 3. apply retained earnings total to selected category

        target_category = None
        if flow.profit_loss != 'none' and flow.profit_loss_subcategory:
            map_to_subcategory = {
                'direct': direct_subcategories,
                'indirect': indirect_subcategories,
                'non-operating': non_operating_subcategories,
                'taxes': taxes_subcategories,
                'dividends': { 'dividends': dividends }
            }
            target_category = mapping[flow.profit_loss]['category']
            if flow.profit_loss_subcategory in map_to_subcategory[flow.profit_loss]:
                target_subcategory = map_to_subcategory[flow.profit_loss][flow.profit_loss_subcategory]
                total = round_list(total_retained_earnings, total_decimals)
                if useful_len(total) > 0:
                    target_subcategory.raw_total = total_retained_earnings
                    target_subcategory.total = total
                    target_category.total = total
                    category = find_create_assembly_tree(target_subcategory, flow, total)
                    category.flows.append(ReportFlow(id=flow.id, name=flow.name, type=flow.type, project_id=flow.project_id, entity_id=flow.entity_id, assembly_id=flow.assembly_id, total=total))

        return ReportOutput(report=[target_category] if target_category else [])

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
            'direct': {
                'category': ReportOutputCategoryItem(id='direct', title='Direct', total_label='Total Direct', total=zero_total),
                'subcategories': {
                    'revenue': ReportOutputItem(id='revenue', title='Revenue', total=zero_total, raw_total=zero_total),
                    'cogs': ReportOutputItem(id='cogs', title='COGS', total=zero_total, raw_total=zero_total)
                }
            },
            'indirect': {
                'category': ReportOutputCategoryItem(id='indirect', title='Indirect', total_label='Total Indirect', total=zero_total),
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
            },
            'non-operating': {
                'category': ReportOutputCategoryItem(id='non-operating', title='Non Operating', total_label='Total Non Operating', total=zero_total),
                'subcategories': {
                    'other-income': ReportOutputItem(id='non-operating-income', title='Other Income', total=zero_total, raw_total=zero_total),
                    'other-expense': ReportOutputItem(id='non-operating-expense', title='Other Expense', total=zero_total, raw_total=zero_total),
                    'interest-income': ReportOutputItem(id='interest-income', title='Interest Income', total=zero_total, raw_total=zero_total),
                    'interest-expense': ReportOutputItem(id='interest-expense', title='Interest Expense', total=zero_total, raw_total=zero_total)
                }
            },
            'taxes': {
                'category': ReportOutputCategoryItem(id='taxes', title='Taxes', total_label='Total Taxes', total=zero_total),
                'subcategories': {
                    'taxes-operating': ReportOutputItem(id='taxes-operating', title='Operating', total=zero_total, raw_total=zero_total),
                    'taxes-investing': ReportOutputItem(id='taxes-investing', title='Investing', total=zero_total, raw_total=zero_total),
                    'taxes-financing': ReportOutputItem(id='taxes-financing', title='Financing', total=zero_total, raw_total=zero_total)
                }
            },
            'dividends': {
                'category': ReportOutputItem(id='dividends', title='Dividends', total=zero_total, raw_total=zero_total)
                # 'category': ReportOutputCategoryItem(id='dividends', title='Dividends', total_label='Total Dividends', total=zero_total),
                # 'subcategories': {
                #     'dividends': ReportOutputItem(id='dividends', title='Dividends', total=zero_total, raw_total=zero_total)
                # }
            }
        }
        return mapping
