from typing import Sequence
from src.utils.common import element, diff_month, parse_ymd, find_by_id
from src.models import InputProjectContainer, InputFlowContainer, Flow, ReportOutput, ReportOutputCategoryItem, \
    ReportOutputItem, ReportFlow

from src.utils.flow_utils import \
    useful_len, \
    aggregate_to_yearly, \
    aggregate_to_quarterly, \
    add_to_total_with_offset, \
    apply_growth, \
    apply_qty, \
    get_allocation, \
    apply_seasonality, \
    round_list, \
    get_forecast_length, \
    prune_pricing


class CFService:

    def build_project_report(self, project_container: InputProjectContainer, period: str) -> ReportOutput:

        years_to_forecast = [get_forecast_length(flow) for flow in project_container.flows]
        years_to_forecast = max(project_container.min_years, *years_to_forecast)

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
        dividends_subcategories = mapping['dividends']['subcategories']

        # 2. build report

        direct.items.extend(direct_subcategories.values())
        indirect.items.extend(indirect_subcategories.values())
        non_operating.items.extend(non_operating_subcategories.values())
        taxes.items.extend(taxes_subcategories.values())
        dividends.items.extend(dividends_subcategories.values())

        # 3. Generate report for each flow and aggregate totals

        for flow in project_container.flows:

            # determine project to flow date offset
            offset = 0
            if project_container.project.start_period and flow.start_period:
                d1 = parse_ymd(project_container.project.start_period)
                d2 = parse_ymd(flow.start_period)
                offset = diff_month(d2, d1)

            flow_container = InputFlowContainer(min_years=0, flow=flow)
            # get all monthly periods
            flow_report = self.build_flow_report(flow_container, period='monthly', total_decimals=8)
            flow_report_direct = find_by_id(flow_report.report, 'direct')
            flow_report_indirect = find_by_id(flow_report.report, 'indirect')
            flow_report_non_operating = find_by_id(flow_report.report, 'non-operating')
            flow_report_taxes = find_by_id(flow_report.report, 'taxes')
            flow_report_dividends = find_by_id(flow_report.report, 'dividends')

            # add totals
            if flow_report_direct:
                direct.total = add_to_total_with_offset(direct.total, flow_report_direct.total, offset)
                for i, line in enumerate(flow_report_direct.items):
                    direct.items[i].total = add_to_total_with_offset(direct.items[i].total, line.total, offset)
                    direct.items[i].flows.extend(line.flows)

            if flow_report_indirect:
                indirect.total = add_to_total_with_offset(indirect.total, flow_report_indirect.total, offset)
                for i, line in enumerate(flow_report_indirect.items):
                    indirect.items[i].total = add_to_total_with_offset(indirect.items[i].total, line.total, offset)
                    indirect.items[i].flows.extend(line.flows)

            if flow_report_non_operating:
                non_operating.total = add_to_total_with_offset(non_operating.total, flow_report_non_operating.total, offset)
                for i, line in enumerate(flow_report_non_operating.items):
                    non_operating.items[i].total = add_to_total_with_offset(non_operating.items[i].total, line.total, offset)
                    indirect.items[i].flows.extend(line.flows)

            if flow_report_taxes:
                taxes.total = add_to_total_with_offset(taxes.total, flow_report_taxes.total, offset)
                for i, line in enumerate(flow_report_taxes.items):
                    taxes.items[i].total = add_to_total_with_offset(taxes.items[i].total, line.total, offset)
                    taxes.items[i].flows.extend(line.flows)

            if flow_report_dividends:
                dividends.total = add_to_total_with_offset(dividends.total, flow_report_dividends.total, offset)
                for i, line in enumerate(flow_report_taxes.items):
                    dividends.items[i].total = add_to_total_with_offset(dividends.items[i].total, line.total, offset)
                    dividends.items[i].flows.extend(line.flows)

        # crop or aggregate totals to the requested period
        if period == 'yearly':
            for category in [direct, indirect, non_operating, taxes, dividends]:
                category.total = round_list(aggregate_to_yearly(category.total), 0)
                for i, line in enumerate(category.items):
                    line.total = round_list(aggregate_to_yearly(line.total), 0)
                    for flow in line.flows:
                        flow.total = round_list(aggregate_to_yearly(flow.total), 0)

        elif period == 'quarterly':
            for category in [direct, indirect, non_operating, taxes, dividends]:
                category.total = round_list(aggregate_to_quarterly(category.total), 0)
                for i, line in enumerate(category.items):
                    line.total = round_list(aggregate_to_quarterly(line.total), 0)
                    for flow in line.flows:
                        flow.total = round_list(aggregate_to_quarterly(flow.total), 0)

        elif period != 'monthly':
            start_month = (int(period)-1) * 12
            end_month = start_month + 12
            for category in [direct, indirect, non_operating, taxes, dividends]:
                category.total = round_list(category.total[start_month:end_month], 0)
                for i, line in enumerate(category.items):
                    line.total = round_list(line.total[start_month:end_month], 0)
                    for flow in line.flows:
                        flow.total = round_list(flow.total[start_month:end_month], 0)

        # 6. serve back the update BS bucket

        return ReportOutput(report=[direct, indirect, non_operating, taxes, dividends])

    def build_flow_report(self, flow_container: InputFlowContainer, period: str, total_decimals: int = 0) -> ReportOutput:

        flow = flow_container.flow

        years_to_forecast = max(flow_container.min_years, get_forecast_length(flow))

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
        dividends_subcategories = mapping['dividends']['subcategories']

        # 2. build report

        direct.items.extend(direct_subcategories.values())
        indirect.items.extend(indirect_subcategories.values())
        non_operating.items.extend(non_operating_subcategories.values())
        taxes.items.extend(taxes_subcategories.values())
        dividends.items.extend(dividends_subcategories.values())

        # 3. do flow calculations

        unit_recognition = prune_pricing(flow_container.flow, flow.pricing.recognition)

        # recognition
        total_recognition = self.get_flow_total(flow_container, unit_recognition)

        # retained earnings
        total_retained_earnings = total_recognition

        # handle total scaling to requested period
        if period == 'yearly':
            total_retained_earnings = aggregate_to_yearly(total_recognition)

        elif period == 'quarterly':
            total_retained_earnings = aggregate_to_quarterly(total_recognition)

        elif period != 'monthly':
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
                'dividends': dividends_subcategories
            }
            target_category = mapping[flow.profit_loss]['category']
            target_subcategory = map_to_subcategory[flow.profit_loss][flow.profit_loss_subcategory]
            if target_subcategory:
                total = round_list(total_retained_earnings, total_decimals)
                target_subcategory.raw_total = total_retained_earnings
                target_subcategory.total = total
                target_category.total = total
                target_subcategory.flows.append(ReportFlow(id=flow.id, name=flow.name, type=flow.type, total=total))

        return ReportOutput(report=[target_category])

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

        length = years_to_forecast if period == 'yearly' else years_to_forecast * 4 if period == 'quarterly' else years_to_forecast * 12 if period == 'monthly' else 12
        zero_total = [0] * length

        mapping = {
            'operating': {
                'category': ReportOutputCategoryItem(id='operating', title='Operating', total_label='Total Operating', total=zero_total),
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
                'category': ReportOutputCategoryItem(id='investing', title='Investing', total_label='Total Investing', total=zero_total),
                'subcategories': {
                    'capital-expenditure': ReportOutputItem(id='capital-expenditure', title='Capital Expenditure', total=zero_total, raw_total=zero_total),
                    'interest-income': ReportOutputItem(id='interest-income', title='Interest Income', total=zero_total, raw_total=zero_total),
                    'interest-expense': ReportOutputItem(id='interest-expense', title='Interest Expense', total=zero_total, raw_total=zero_total),
                    'other-income': ReportOutputItem(id='other-income', title='Other Income', total=zero_total, raw_total=zero_total),
                    'other-expense': ReportOutputItem(id='other-expense', title='Other Expense', total=zero_total, raw_total=zero_total),
                    'non-operating-interest-income': ReportOutputItem(id='non-operating-interest-income', title='Interest Income', total=zero_total, raw_total=zero_total),
                    'non-operating-interest-expense': ReportOutputItem(id='non-operating-interest-expense', title='Interest Expense', total=zero_total, raw_total=zero_total),
                    'securities': ReportOutputItem(id='securities', title='Securities', total=zero_total, raw_total=zero_total),
                    'other-assets': ReportOutputItem(id='other-assets', title='Other Assets', total=zero_total, raw_total=zero_total),
                    'other-liabilities': ReportOutputItem(id='other-liabilities', title='Other Liabilities', total=zero_total, raw_total=zero_total),
                    'taxes-investing': ReportOutputItem(id='taxes-investing', title='Investing Taxes', total=zero_total, raw_total=zero_total)
                }
            },
            'financing': {
                'category': ReportOutputCategoryItem(id='financing', title='Financing', total_label='Total Financing', total=zero_total),
                'subcategories': {
                    'interest-income': ReportOutputItem(id='interest-income', title='Interest Income', total=zero_total, raw_total=zero_total),
                    'interest-expense': ReportOutputItem(id='interest-expense', title='Interest Expense', total=zero_total, raw_total=zero_total),
                    'other-income': ReportOutputItem(id='other-income', title='Other Income', total=zero_total, raw_total=zero_total),
                    'other-expense': ReportOutputItem(id='other-expense', title='Other Expense', total=zero_total, raw_total=zero_total),
                    'non-operating-interest-income': ReportOutputItem(id='non-operating-interest-income', title='Interest Income', total=zero_total, raw_total=zero_total),
                    'non-operating-interest-expense': ReportOutputItem(id='non-operating-interest-expense', title='Interest Expense', total=zero_total, raw_total=zero_total),
                    'securities': ReportOutputItem(id='securities', title='Securities', total=zero_total, raw_total=zero_total),
                    'other-assets': ReportOutputItem(id='other-assets', title='Other Assets', total=zero_total, raw_total=zero_total),
                    'other-liabilities': ReportOutputItem(id='other-liabilities', title='Other Liabilities', total=zero_total, raw_total=zero_total),
                    'taxes-financing': ReportOutputItem(id='taxes-financing', title='Financing Taxes', total=zero_total, raw_total=zero_total),
                    'funding': ReportOutputItem(id='funding', title='Funding', total=zero_total, raw_total=zero_total),
                    'dividends': ReportOutputItem(id='dividends', title='Dividends', total=zero_total, raw_total=zero_total),
                    'debt': ReportOutputItem(id='debt', title='Debt', total=zero_total, raw_total=zero_total),
                }
            }
        }
        return mapping
