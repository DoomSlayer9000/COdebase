# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Movement of tangible fixed assets" Report
'''
import time

from osv import osv
from report import report_sxw
from openerp.tools.translate import _
from datetime import datetime


class df_move_report(report_sxw.rml_parse):
    '''
    This is the class who obtains and process the necessary
    data to show in the report document.
    '''
    def __init__(self, cr, uid, name, context):
        '''
        Function __init__: Function to be used by rml file to obtain
        the document style, static data and basic information to be shown
        in PDF document.
        '''
        super(df_move_report, self).__init__(cr, uid, name, context=context)
        # if self.pool.get('df.asset.move').search(self.cr, self.uid,
        #                                          [('id', 'in', context['active_ids']), ('state', '!=', 'confirmed')]):
        #     raise osv.except_osv(('Warning'), _('You can not generate move report with confirmed different state.'))

        self.localcontext.update({
            'time': time,
            'get_asset_data': self._get_asset_data,
            'get_move_data': self._get_move_data,
            'get_area_by_control': self._get_area_by_control,
            'get_type_move':self._get_type_move,                     
            'get_purchase_value':self._get_purchase_value,
            #'get_format_date':self._get_format_date,

            # 'get_depreciation_value': self._get_depreciation_value,
            # 'get_current_value': self._get_current_value,

            })
        self.id_obj = {}

    def _get_asset_data(self, move):
        """
        Function _get_asset_data:Return the asset data.
        :param move:
        :return:
        """
        result = self.pool.get('account.asset.asset').read(self.cr, self.uid, int(move.account_asset_asset_id), [])
        return result

    def _get_move_data(self, move):
        """
        Function _get_move_data: Return the move data.
        :param move:
        :return:
        """
        company_object_list = []
        result_val = {}
        if move.company:
            result_val['company'] = move.company

        if move.company_code:
            result_val['company_code'] = move.company_code

        if move.address:
            result_val['address'] = move.address

        if move.date:
            result_val['date'] = str(move.date)

        if move.id:
            result_val['comp_operations_number'] = move.id
            # comp_numbers = []
            # dict_comp_number = { }
            # for auxilia_var in move.account_move_ids:
            #     if auxilia_var.name and auxilia_var.date:
            #         comp_numbers.append(auxilia_var.name)
            # result_val['comp_operations_number'] = comp_numbers
        if move.account_move_ids:
            result_val['comp_operations_date'] = ''
            for auxilia_var in move.account_move_ids:
                if auxilia_var.date:
                    result_val['comp_operations_date'] = auxilia_var.date

        if move.move_description:
            result_val['move_description'] = str(move.move_description)

        if move.emission_number:
            result_val['emission_number'] = str(move.emission_number)

        if move.area:
            result_val['area'] = str(move.area)

        if move.receiver_name.full_name:
            result_val['receiver_name'] = str(move.receiver_name.full_name)

        if move.reception_area.name:
            result_val['reception_area'] = str(move.reception_area.name)

        company_object_list.append(result_val)
        return company_object_list

    def _get_area_by_control(self, move):
        """
        Function _get_area_by_control: Return the area that correspond to an specific move.
        :param move:
        :return:
        """
        result_area = ''
        if move.account_asset_asset_id.area.name:
            result_area = move.account_asset_asset_id.area.name
        for var in move.account_asset_asset_id.asset_control_ids:
            if var.area_id.name != move.account_asset_asset_id.area.name:
                return var.area_id.name
        return result_area

    def _get_depreciation_value(self, move):
        """
        Function _get_depreciation_value:Calculate the depreciation value of an move.
        :param move:
        :return:
        """
        can_close = False
        context = None
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        currency_obj = self.pool.get('res.currency')
        created_move_ids = []
        asset_id = ''

        operation_date = move.date
        period_ids = period_obj.find(self.cr, self.uid, operation_date, context=None)
        company_currency = move.account_asset_asset_id.company_id.currency_id.id
        current_currency = move.account_asset_asset_id.currency_id.id
        # context.update({'date': operation_date})

        period_objs = period_obj.browse(self.cr, self.uid, period_ids, context)

        depreciation_line_ids = depreciation_lin_obj.search(self.cr, self.uid,
                                                            [('depreciation_date', '=', period_objs[0].date_start),
                                                             ('asset_id', '=', move.account_asset_asset_id.id)])
        depreciation_objs = depreciation_lin_obj.browse(self.cr, self.uid, depreciation_line_ids, context)

        remaining_value = depreciation_objs[0].remaining_value

        return remaining_value

    def _get_current_value(self, move):
        """

        :param move:
        :return:
        """
        result = move.account_asset_asset_id.purchase_value - self._get_depreciation_value(move)
        return result
    def _get_purchase_value(self, asset):
        """

        :param move:
        :return:        """

        return self.pool.get('account.asset.asset').search(self.cr, self.uid,[('id', '=',asset[0])])
    
    def _get_type_move(self, move):
        """
        Function _get_type_move:Saves a data dictionary type code corresponding to the selected move that has movement.
        :param move:
        :return:
        """
        if move.asset_move_category_id.groups == 'alta' and move.asset_move_category_id.code != '18':
            result = 'alta'
        if move.asset_move_category_id.code == '07':
            result = 'venta'
        if move.asset_move_category_id.code == '10':
            result = 'traslado interno'
        if move.asset_move_category_id.code == '18':
            result = 'ajuste por alta de inventario'
        if move.asset_move_category_id.code == '16':
            result = 'ajuste por baja de inventario'
        if move.asset_move_category_id.code == '17':
            result = 'ajuste por perdida'
        if move.asset_move_category_id.code == '23':
            result = 'activo a ocioso'
        if move.asset_move_category_id.code == '27':
            result = 'ocioso a activo'
        if move.asset_move_category_id.code == '21':
            result = 'alquiler'
        if move.asset_move_category_id.code == '22':
            result = 'reparar'
        if move.asset_move_category_id.groups == 'baja' and move.asset_move_category_id.code in ('09','20','12'):
            result = 'baja'
        return result

    # def _get_format_date(self, date):
    #     result = {}
    #     if date:
    #         date = datetime.strptime(date,'%Y-%m-%d')
    #         result['year'] = date.year
    #         result['month'] = date.month
    #         result['day'] = date.day
    #     return result
 

report_sxw.report_sxw('report.df.move', 'df.asset.move', 'addons/df_asset/report/df_move_report.rml',
                      parser=df_move_report,
                      # header="external")
                      header=False)
# header="internal")







