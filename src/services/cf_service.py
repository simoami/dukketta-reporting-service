from time import time
from typing import Sequence
from math import ceil
from src.utils.common import element, diff_month, parse_ymd, find_by_id
from src.models import InputProjectContainer, InputFlowContainer, ReportOutput, ReportOutputItem, ReportFlow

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
    find_create_assembly_tree, \
    sum_lists, \
    apply_offset


class CFService:

    def build_project_report(self, project_container: InputProjectContainer, period: str) -> ReportOutput:

        start = time()

        offsets = [flow.start_period or 0 for flow in project_container.flows]
        years_to_forecast = [get_forecast_length(flow) + ceil(offset / 12) for flow, offset in zip(project_container.flows, offsets)]
        years_to_forecast = ceil(max(project_container.min_years, *years_to_forecast))

        # 1. initialize the report components (categories and subcategories and zero totals)

        mapping = self.build_report_mapping('monthly', years_to_forecast)

        operating = mapping['operating']['category']
        investing = mapping['investing']['category']
        financing = mapping['financing']['category']

        operating_subcategories = mapping['operating']['subcategories']
        investing_subcategories = mapping['investing']['subcategories']
        financing_subcategories = mapping['financing']['subcategories']

        # 2. build report

        operating.items.extend(operating_subcategories.values())
        investing.items.extend(investing_subcategories.values())
        financing.items.extend(financing_subcategories.values())

        # 3. Generate report for each flow and aggregate totals

        for flow in project_container.flows:

            # determine project to flow date offset
            offset = flow.start_period or 0

            flow_container = InputFlowContainer(min_years=years_to_forecast, flow=flow)
            # get all monthly periods
            flow_report = self.build_flow_report(flow_container, period='monthly', total_decimals=8, offset=offset)
            flow_report_operating = find_by_id(flow_report.data, 'operating')
            flow_report_investing = find_by_id(flow_report.data, 'investing')
            flow_report_financing = find_by_id(flow_report.data, 'financing')

            # add totals
            if flow_report_operating:
                operating.total = sum_lists(operating.total, flow_report_operating.total)
                for flow_report_subcategory in flow_report_operating.items:
                    report_subcategory = find_by_id(operating.items, flow_report_subcategory.id)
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

            if flow_report_investing:
                investing.total = sum_lists(investing.total, flow_report_investing.total, offset)
                for flow_report_subcategory in flow_report_investing.items:
                    report_subcategory = find_by_id(investing.items, flow_report_subcategory.id)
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

            if flow_report_financing:
                financing.total = sum_lists(financing.total, flow_report_financing.total)
                for flow_report_subcategory in flow_report_financing.items:
                    report_subcategory = find_by_id(financing.items, flow_report_subcategory.id)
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
        if period == 'yearly':
            len = years_to_forecast
            for category in [operating, investing, financing]:
                category.total = fix_length(round_list(aggregate_to_yearly(category.total), 0), len)
                for line in category.items:
                    line.total = fix_length(round_list(aggregate_to_yearly(line.total), 0), len)
                    for entity in line.items:
                        entity.total = fix_length(round_list(aggregate_to_yearly(entity.total), 0), len)
                        for assembly in entity.items:
                            assembly.total = fix_length(round_list(aggregate_to_yearly(assembly.total), 0), len)
                            for flow in assembly.flows:
                                flow.total = fix_length(round_list(aggregate_to_yearly(flow.total), 0), len)

        elif period == 'quarterly':
            len = years_to_forecast * 4
            for category in [operating, investing, financing]:
                category.total = fix_length(round_list(aggregate_to_quarterly(category.total), 0), len)
                for line in category.items:
                    line.total = fix_length(round_list(aggregate_to_quarterly(line.total), 0), len)
                    for entity in line.items:
                        entity.total = fix_length(round_list(aggregate_to_quarterly(entity.total), 0), len)
                        for assembly in entity.items:
                            assembly.total = fix_length(round_list(aggregate_to_quarterly(assembly.total), 0), len)
                            for flow in assembly.flows:
                                flow.total = fix_length(round_list(aggregate_to_quarterly(flow.total), 0), len)

        elif period == 'monthly':
            len = years_to_forecast * 12
            for category in [operating, investing, financing]:
                category.total = fix_length(round_list(category.total, 0), len)
                for line in category.items:
                    line.total = fix_length(round_list(line.total, 0), len)
                    for entity in line.items:
                        entity.total = fix_length(round_list(entity.total, 0), len)
                        for assembly in entity.items:
                            assembly.total = fix_length(round_list(assembly.total, 0), len)
                            for flow in assembly.flows:
                                flow.total = fix_length(round_list(flow.total, 0), len)

        else:
            len = 12
            start_month = (int(period)-1) * len
            # end_month = start_month + len
            for category in [operating, investing, financing]:
                category.total = fix_length(round_list(category.total[start_month:], 0), len)
                for line in category.items:
                    line.total = fix_length(round_list(line.total[start_month:], 0), len)
                    for entity in line.items:
                        entity.total = fix_length(round_list(entity.total[start_month:], 0), len)
                        for assembly in entity.items:
                            assembly.total = fix_length(round_list(assembly.total[start_month:], 0), len)
                            for flow in assembly.flows:
                                flow.total = fix_length(round_list(flow.total[start_month:], 0), len)

        # 6. serve back the update BS bucket

        end = time()

        return ReportOutput(
            data=[operating, investing, financing],
            duration=round((end-start)*1000),
            name = project_container.project.name
        )

    def build_flow_report(self, flow_container: InputFlowContainer, period: str, total_decimals: int = 0, offset: int = 0) -> ReportOutput:

        start = time()

        flow = flow_container.flow

        years_to_forecast = max(flow_container.min_years, get_forecast_length(flow) + ceil(offset / 12))

        # 1. initialize the report components (categories and subcategories and zero totals)

        mapping = self.build_report_mapping(period, years_to_forecast)

        operating = mapping['operating']['category']
        investing = mapping['investing']['category']
        financing = mapping['financing']['category']

        operating_subcategories = mapping['operating']['subcategories']
        investing_subcategories = mapping['investing']['subcategories']
        financing_subcategories = mapping['financing']['subcategories']

        # 2. build report

        operating.items.extend(operating_subcategories.values())
        investing.items.extend(investing_subcategories.values())
        financing.items.extend(financing_subcategories.values())

        # 3. do flow calculations


        # cash
        unit_cash = prune_pricing(flow_container.flow, flow.pricing.cash)
        total_cash = apply_offset(self.get_flow_total(flow_container, unit_cash), offset)

        # handle total scaling to requested period
        if period == 'yearly':
            total_cash = fix_length(aggregate_to_yearly(total_cash), years_to_forecast)

        elif period == 'quarterly':
            total_cash = fix_length(aggregate_to_quarterly(total_cash), years_to_forecast * 4)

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
        target_subcategories = mapping[flow.cash_flow]['subcategories']
        subcategory_name = flow.profit_loss_subcategory or flow.balance_sheet_subcategory

        target_subcategory = None

        if subcategory_name in map_to_custom_subcategory and map_to_custom_subcategory[subcategory_name] in target_subcategories:
            target_subcategory = target_subcategories[map_to_custom_subcategory[subcategory_name]]
        elif subcategory_name in target_subcategories:
            target_subcategory = target_subcategories[subcategory_name]

        if target_subcategory:
            total = round_list(total_cash, total_decimals)
            if useful_len(total) > 0:
                target_subcategory.raw_total = total_cash
                target_subcategory.total = total
                target_category.total = total
                category = find_create_assembly_tree(target_subcategory, flow, total)
                category.flows.append(ReportFlow(id=flow.id, name=flow.name, type=flow.type, project_id=flow.project_id, entity_id=flow.entity_id, assembly_id=flow.assembly_id, total=total))

        end = time()

        # return ReportOutput(data=[target_category] if target_category else [])
        return ReportOutput(data=[operating, investing, financing], duration=round((end-start)*1000))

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
            'operating': {
                'category': ReportOutputItem(id='operating', title='Operating', type='group', total_label='Total Operating', total=zero_total),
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
                'category': ReportOutputItem(id='investing', title='Investing', type='group', total_label='Total Investing', total=zero_total),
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
                'category': ReportOutputItem(id='financing', title='Financing', type='group', total_label='Total Financing', total=zero_total),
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
            }
        }
        return mapping
