# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Month Depreciation Register" Report
'''
import time

from openerp.tools.translate import _

from report import report_sxw
from osv import osv
from datetime import datetime


class df_month_depreciation_register(report_sxw.rml_parse):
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
        super(df_month_depreciation_register, self).__init__(cr, uid, name, context=context)
        if context.get('active_ids', False):

            general_report_pool = self.pool.get('df_asset.general.reports')
            wizobj = general_report_pool.browse(self.cr, self.uid, context.get('active_ids', False)[0])
            asset_pool = self.pool.get('account.asset.asset')
            asset_module_pool = self.pool.get('df.asset.module')
            company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
            domain_asset = [('company_id','=',company_id),('state','!=','draft')]
            #domain_asset_module = [('company_id','=',company_id),('state','!=','draft')]
            asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)
            asset_entries_pool = self.pool.get('df.monthly.depreciation.entries')
            asset_entries_line_pool = self.pool.get('df.monthly.depreciation.entries.lines')
            if len(asset_ids) == 0:
                raise osv.except_osv(_('Information'), _('Not exists any registered asset.'))
            if wizobj.asset_report:
                asset_entries_ids = asset_entries_pool.search(self.cr, self.uid, [('asset_id', '=', wizobj.asset_report.id)])
                asset_entries_line_ids = asset_entries_line_pool.search(self.cr, self.uid, [('depreciation_entries_id', '=', asset_entries_ids[0])])
                if not asset_entries_line_ids:
                    raise osv.except_osv(_('Information'), _('Not exists despreciations asent.'))
            elif wizobj.asset_module_report:
                asset_module_entries_ids = asset_entries_pool.search(self.cr, self.uid, [('asset_module_id', '=', wizobj.asset_module_report.id)])
                asset_module_entries_line_ids = asset_entries_line_pool.search(self.cr, self.uid, [('depreciation_entries_id', '=', asset_module_entries_ids[0])])
                if not asset_module_entries_line_ids:
                    raise osv.except_osv(_('Information'), _('Not exists despreciations asent.'))
            else:
                if asset_ids:
                    asset_entries_ids = asset_entries_pool.search(self.cr, self.uid, [('asset_id', 'in',asset_ids)])
                    asset_entries_line_ids = asset_entries_line_pool.search(self.cr, self.uid, [('depreciation_entries_id', 'in', asset_entries_ids)])
                    if not asset_entries_line_ids:
                        raise osv.except_osv(_('Information'), _('Not exists despreciations asent.'))

        self.localcontext.update({
            'time': time,
            'get_entity': self._get_entity,
            'get_asset': self._get_asset,
            'get_entity_code': self._get_entity_code,
            'get_account_analytic': self._get_account_analytic,
            'get_subtotal': self._get_subtotal,
            'get_acumulate': self._get_acumulate,
            'get_asset_module': self._get_asset_module




        })


    def _get_entity(self):
        '''
        Function _get_entity: Returns the company name.
        @param self: the self object of class Python.
                     default value: False
        @return: Returns a company name.
                 type: string
        '''
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        if company_id:
            return self.pool.get('res.company').browse(self.cr, self.uid, company_id).name

        return '_'

    def _get_entity_code(self):
        '''
        Function _get_entity_code: Returns the company code.
        @param self: the self object of class Python.
                     default value: False
        @return: Returns a company code.
                 type: char
        '''
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        if company_id:
            return self.pool.get('res.company').browse(self.cr, self.uid, company_id).code

        return '_'


    def _get_asset(self, wizobj):
       '''
        Function _get_asset:Returns a list containing 3 dictionaries, one with information asset,
         one with the values ​​of the subtotals and other with grand totals of each page of the report.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return: Returns a list containing 3 dictionaries with corresponding information.
                type:list
        '''
       asset_res = []
       total = []
       a= 0
       a1=0
       sum = 0.0
       values = {}
       aux = {}
       sum_acumulate = 0.0
       b = 0
       b1 = 0
       counter=0
       if wizobj.asset_report[0].id != False or wizobj.asset_module_report[0].id != False:
            asset_entries_obj = self.pool.get('df.monthly.depreciation.entries')
            asset_entries_line_obj = self.pool.get('df.monthly.depreciation.entries.lines')
            historys_obj = self.pool.get('account.asset.history')
            result = {}
            if wizobj.asset_report[0]:
                state = wizobj.asset_report.state
                account_analytic_name = wizobj.asset_report.area.account_analytic_id.name
                name = wizobj.asset_report.name[0]
                purchase_value = wizobj.asset_report.purchase_value[0]
                tax = wizobj.asset_report.depreciation_tax[0]
                value_residual= wizobj.asset_report.value_residual[0]
                inventory_number = wizobj.asset_report.inventory_number[0]
                domain = [('asset_id', '=', wizobj.asset_report.id[0])]
            elif wizobj.asset_module_report[0]:
                state = wizobj.asset_module_report.state
                account_analytic_name = wizobj.asset_module_report.area.account_analytic_id.name
                wizobj.asset_module_report.area.account_analytic_id.name
                name = wizobj.asset_module_report.name[0]
                purchase_value = wizobj.asset_module_report.purchase_value[0]
                tax = wizobj.asset_module_report.depreciation_tax[0]
                value_residual= wizobj.asset_module_report.value_residual[0]
                inventory_number = wizobj.asset_module_report.inventory_number[0]
                domain = [('asset_module_id', '=',wizobj.asset_module_report.id[0])]
            asset_entries_ids = asset_entries_obj.search(self.cr, self.uid, domain)
            historys_ids = historys_obj.search(self.cr, self.uid, domain)
            if asset_entries_ids:
                asset_entries = asset_entries_obj.browse(self.cr, self.uid, asset_entries_ids[0])
                domain_1 = [('depreciation_entries_id', '=', asset_entries_ids[0])]
                asset_entries_line_ids = asset_entries_line_obj.search(self.cr, self.uid, domain_1)
                if asset_entries_line_ids:
                    if state != 'draft':
                        result['account_analytic'] = account_analytic_name
                        result['name'] = name
                        result['inventory_number'] = inventory_number
                        result['purchase_value'] = purchase_value
                        result['value_residual'] = value_residual
                        result['depreciation_tax'] = tax
                        a = float(format(((purchase_value * tax) / 100) / 12, '.2f'))
                        result['depreciar_monthly'] = a
                        a1= ( purchase_value - value_residual)
                        result['total_deprec_acum'] = a1
                        if asset_entries.date_high:
                                result['date_high'] = datetime.strptime(asset_entries.date_high, '%Y-%m-%d %H:%M:%S').strftime('%d-%m-%Y')
                        else:
                                result['date_high'] = asset_entries.date_high
                            # result['date_high'] = asset_entries.date_high
                        if asset_entries.date_low:
                                result['date_low'] = datetime.strptime(asset_entries.date_low, '%Y-%m-%d %H:%M:%S').strftime('%d-%m-%Y')
                        else:
                                result['date_low'] = asset_entries.date_low
                        result['asset_entries_id'] = asset_entries.id
                        for lines in asset_entries_line_obj.browse(self.cr, self.uid, asset_entries_line_ids):
                            if (datetime.now().year == int(lines.year)):
                                if lines.month_line.number == '01':
                                    sum+= lines.depreciation_value
                                    result['enero'] = lines.depreciation_value
                                elif lines.month_line.number == '02':
                                    sum+= lines.depreciation_value
                                    result['febrero'] = lines.depreciation_value
                                elif lines.month_line.number == '03':
                                    sum+= lines.depreciation_value
                                    result['marzo'] = lines.depreciation_value
                                elif lines.month_line.number == '04':
                                    sum+= lines.depreciation_value
                                    result['abril'] = lines.depreciation_value
                                elif lines.month_line.number == '05':
                                    sum+= lines.depreciation_value
                                    result['mayo'] = lines.depreciation_value
                                elif lines.month_line.number == '06':
                                    sum+= lines.depreciation_value
                                    result['junio'] = lines.depreciation_value
                                elif lines.month_line.number == '07':
                                    sum+= lines.depreciation_value
                                    result['julio'] = lines.depreciation_value
                                elif lines.month_line.number == '08':
                                    sum+= lines.depreciation_value
                                    result['agosto'] = lines.depreciation_value
                                elif lines.month_line.number == '09':
                                    sum+= lines.depreciation_value
                                    result['septiembre'] = lines.depreciation_value
                                elif lines.month_line.number == '10':
                                    sum+= lines.depreciation_value
                                    result['octubre'] = lines.depreciation_value
                                elif lines.month_line.number == '11':
                                    sum+= lines.depreciation_value
                                    result['noviembre'] = lines.depreciation_value
                                elif lines.month_line.number == '12':
                                    sum+= lines.depreciation_value
                                    result['diciembre'] = lines.depreciation_value
                        result['sum']= sum
                        a = historys_obj.browse(self.cr, self.uid, historys_ids)
                        date_split= a[0].date.split('-')
                        date_split_result= date_split[0]
                        if (datetime.now().year == int(date_split_result)):
                            sum_acumulate= a[0].amount_depreciation_accum + sum
                            result['accumulated'] = sum_acumulate
                asset_res.append(result)
            if asset_res:
                values['items'] = asset_res
                values['total'] = self._get_subtotal(asset_res)
                values['general_total'] = self._get_acumulate(aux, self._get_subtotal(asset_res))
                total.append(values)
            return total
       else:
           asset_obj = self.pool.get('account.asset.asset')
           asset_entries_obj = self.pool.get('df.monthly.depreciation.entries')
           asset_entries_line_obj = self.pool.get('df.monthly.depreciation.entries.lines')
           company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
           asset_ids = asset_obj.search(self.cr, self.uid, [('company_id', '=', company_id), ('state', '!=','draft'), ('asset_module_id', '=',False), ('asset_category_code','not in', ('04','05'))])
           historys_obj = self.pool.get('account.asset.history')
           if asset_ids:
               for ass in asset_obj.browse(self.cr, self.uid, asset_ids):
                    sum = 0.0
                    result = {}
                    asset_entries_ids = asset_entries_obj.search(self.cr, self.uid, [('asset_id', '=', ass.id)])
                    historys_ids = historys_obj.search(self.cr, self.uid, [('asset_id', '=',ass.id)])
                    if asset_entries_ids:
                        asset_entries = asset_entries_obj.browse(self.cr, self.uid, asset_entries_ids[0])
                        asset_entries_line_ids = asset_entries_line_obj.search(self.cr, self.uid, [('depreciation_entries_id', '=', asset_entries_ids)])
                        if asset_entries_line_ids:
                                result['account_analytic'] = ass.area.account_analytic_id.name
                                result['name'] = ass.name
                                result['inventory_number'] = ass.inventory_number
                                result['purchase_value'] = ass.purchase_value
                                result['value_residual'] = ass.value_residual
                                result['depreciation_tax'] = ass.depreciation_tax
                                a = float(format(((ass.purchase_value * ass.depreciation_tax) / 100) / 12, '.2f'))
                                result['depreciar_monthly'] = a
                                result['total_deprec_acum'] = (ass.purchase_value - ass.value_residual)
                                if asset_entries.date_high:
                                    result['date_high'] = datetime.strptime(asset_entries.date_high, '%Y-%m-%d %H:%M:%S').strftime('%d-%m-%Y')
                                else:
                                    result['date_high'] = asset_entries.date_high
                                # result['date_high'] = asset_entries.date_high
                                if asset_entries.date_low:
                                    result['date_low'] = datetime.strptime(asset_entries.date_low, '%Y-%m-%d %H:%M:%S').strftime('%d-%m-%Y')
                                else:
                                    result['date_low'] = asset_entries.date_low
                                result['asset_entries_id'] = asset_entries.id
                                for lines in asset_entries_line_obj.browse(self.cr, self.uid, asset_entries_line_ids):
                                    if (datetime.now().year == int(lines.year)):
                                        if lines.month_line.number == '01':
                                            sum+= lines.depreciation_value
                                            result['enero'] = lines.depreciation_value
                                        elif lines.month_line.number == '02':
                                            sum+= lines.depreciation_value
                                            result['febrero'] = lines.depreciation_value
                                        elif lines.month_line.number == '03':
                                            sum+= lines.depreciation_value
                                            result['marzo'] = lines.depreciation_value
                                        elif lines.month_line.number == '04':
                                            sum+= lines.depreciation_value
                                            result['abril'] = lines.depreciation_value
                                        elif lines.month_line.number == '05':
                                            sum+= lines.depreciation_value
                                            result['mayo'] = lines.depreciation_value
                                        elif lines.month_line.number == '06':
                                            sum+= lines.depreciation_value
                                            result['junio'] = lines.depreciation_value
                                        elif lines.month_line.number == '07':
                                            sum+= lines.depreciation_value
                                            result['julio'] = lines.depreciation_value
                                        elif lines.month_line.number == '08':
                                            sum+= lines.depreciation_value
                                            result['agosto'] = lines.depreciation_value
                                        elif lines.month_line.number == '09':
                                            sum+= lines.depreciation_value
                                            result['septiembre'] = lines.depreciation_value
                                        elif lines.month_line.number == '10':
                                            sum+= lines.depreciation_value
                                            result['octubre'] = lines.depreciation_value
                                        elif lines.month_line.number == '11':
                                            sum+= lines.depreciation_value
                                            result['noviembre'] = lines.depreciation_value
                                        elif lines.month_line.number == '12':
                                            sum+= lines.depreciation_value
                                            result['diciembre'] = lines.depreciation_value
                                result['sum']= sum
                                a = historys_obj.browse(self.cr, self.uid, historys_ids)
                                date_split= a[0].date.split('-')
                                date_split_result= date_split[0]
                                if (datetime.now().year == int(date_split_result)):
                                    sum_acumulate= a[0].amount_depreciation_accum + sum
                                    result['accumulated'] = sum_acumulate
                                asset_res.append(result)
                    if asset_res.__len__() == 30:
                        values['items'] = asset_res
                        values['total'] = self._get_subtotal(asset_res)
                        values['general_total'] = self._get_acumulate(aux, self._get_subtotal(asset_res))
                        aux = values['general_total']
                        total.append(values)
                        asset_res = []
                        values = {}
               # if asset_res:
               #     values['items'] = asset_res
               #     values['total'] = self._get_subtotal(asset_res)
               #     values['general_total'] = self._get_acumulate(aux, self._get_subtotal(asset_res))
               #     total.append(values)

           #asset_res = []
           #values = {}
           asset_module_obj = self.pool.get('df.asset.module')
           asset_entries_obj = self.pool.get('df.monthly.depreciation.entries')
           asset_entries_line_obj = self.pool.get('df.monthly.depreciation.entries.lines')
           company_module_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.asset.module')
           asset_module_ids = asset_module_obj.search(self.cr, self.uid, [('company_id', '=', company_module_id), ('state', '!=','draft')])
           historys_obj = self.pool.get('account.asset.history')
           if asset_module_ids:
               for mod in asset_module_obj.browse(self.cr, self.uid, asset_module_ids):
                   sum = 0.0
                   result = {}
                   asset_entries_ids = asset_entries_obj.search(self.cr, self.uid, [('asset_module_id', '=', mod.id)])
                   historys_ids = historys_obj.search(self.cr, self.uid, [('asset_module_id', '=', mod.id)])
                   if asset_entries_ids:
                       asset_entries = asset_entries_obj.browse(self.cr, self.uid, asset_entries_ids[0])
                       asset_entries_line_ids = asset_entries_line_obj.search(self.cr, self.uid, [('depreciation_entries_id', '=', asset_entries_ids)])
                       if asset_entries_line_ids:
                            result['name'] = mod.name
                            result['inventory_number'] = mod.inventory_number
                            result['purchase_value'] = mod.purchase_value
                            result['value_residual'] = mod.value_residual
                            result['depreciation_tax'] = mod.depreciation_tax
                            a = float(format(((mod.purchase_value * mod.depreciation_tax) / 100) / 12, '.2f'))
                            result['depreciar_monthly'] = a
                            result['total_deprec_acum'] = (mod.purchase_value - mod.value_residual)

                            if asset_entries.date_high:
                                result['date_high'] = datetime.strptime(asset_entries.date_high, '%Y-%m-%d %H:%M:%S').strftime('%d-%m-%Y')
                            else:
                                result['date_high'] = asset_entries.date_high
                            # result['date_high'] = asset_entries.date_high
                            if asset_entries.date_low:
                                result['date_low'] = datetime.strptime(asset_entries.date_low, '%Y-%m-%d %H:%M:%S').strftime('%d-%m-%Y')
                            else:
                                result['date_low'] = asset_entries.date_low
                            result['asset_entries_id'] = asset_entries.id
                            for lines in asset_entries_line_obj.browse(self.cr, self.uid, asset_entries_line_ids):
                                if (datetime.now().year == int(lines.year)):
                                    if lines.month_line.number == '01':
                                        sum+= lines.depreciation_value
                                        result['enero'] = lines.depreciation_value
                                    elif lines.month_line.number == '02':
                                        sum+= lines.depreciation_value
                                        result['febrero'] = lines.depreciation_value
                                    elif lines.month_line.number == '03':
                                        sum+= lines.depreciation_value
                                        result['marzo'] = lines.depreciation_value
                                    elif lines.month_line.number == '04':
                                        sum+= lines.depreciation_value
                                        result['abril'] = lines.depreciation_value
                                    elif lines.month_line.number == '05':
                                        sum+= lines.depreciation_value
                                        result['mayo'] = lines.depreciation_value
                                    elif lines.month_line.number == '06':
                                        sum+= lines.depreciation_value
                                        result['junio'] = lines.depreciation_value
                                    elif lines.month_line.number == '07':
                                        sum+= lines.depreciation_value
                                        result['julio'] = lines.depreciation_value
                                    elif lines.month_line.number == '08':
                                        sum+= lines.depreciation_value
                                        result['agosto'] = lines.depreciation_value
                                    elif lines.month_line.number == '09':
                                        sum+= lines.depreciation_value
                                        result['septiembre'] = lines.depreciation_value
                                    elif lines.month_line.number == '10':
                                        sum+= lines.depreciation_value
                                        result['octubre'] = lines.depreciation_value
                                    elif lines.month_line.number == '11':
                                        sum+= lines.depreciation_value
                                        result['noviembre'] = lines.depreciation_value
                                    elif lines.month_line.number == '12':
                                        sum+= lines.depreciation_value
                                        result['diciembre'] = lines.depreciation_value
                            result['sum']= sum
                            a = historys_obj.browse(self.cr, self.uid, historys_ids)
                            date_split= a[0].date.split('-')
                            date_split_result= date_split[0]
                            if (datetime.now().year == int(date_split_result)):
                               sum_acumulate= a[0].amount_depreciation_accum + sum
                               result['accumulated'] = sum_acumulate
                            asset_res.append(result)
                   if asset_res.__len__() == 30:
                        values['items'] = asset_res
                        values['total'] = self._get_subtotal(asset_res)
                        values['general_total'] = self._get_acumulate(aux, self._get_subtotal(asset_res))
                        aux = values['general_total']
                        total.append(values)
                        asset_res = []
                        values = {}
           if asset_res:
                values['items'] = asset_res
                values['total'] = self._get_subtotal(asset_res)
                values['general_total'] = self._get_acumulate(aux, self._get_subtotal(asset_res))
                total.append(values)
           return total


    def _get_acumulate(self, aux, subtotal):
        '''
        Function _get_acumulate:It is a helper method that given subtotals of the leaves returns the grand total of the sheet.
        '''
        result = {}
        if aux:
            for key, value in aux.items():
                for key1, value1 in subtotal.items():
                    if key == key1:
                        result[key] = value + value1
                        #break
            return result
        else:
            return subtotal

    def _get_account_analytic(self, wizobj):
        '''
        Function _get_account_analytic:Returns a char variable with the name of the cost center to which the asset is associated.t.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return: Returns the name of the cost center
                type:char
        '''
        asset_res = []
        result = {}
        a = '_'
        asset_obj = self.pool.get('account.asset.asset')
        # asset_ids = asset_obj.search(self.cr, self.uid, [])
        asset_entries_obj = self.pool.get('df.monthly.depreciation.entries')
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        asset_ids = asset_obj.search(self.cr, self.uid, [('company_id', '=', company_id)])
        for ass in asset_obj.browse(self.cr, self.uid, asset_ids):
            asset_entries_ids = asset_entries_obj.search(self.cr, self.uid, [('asset_id', '=', ass.id)])
            if asset_entries_ids:
                asset_entries = asset_entries_obj.browse(self.cr, self.uid, asset_entries_ids[0])
                if (ass.state != 'draft'):
                  a = ass.area.account_analytic_id.name

        return a

    def _get_subtotal(self, asset_res):
        '''
        Function _get_subtotal:Returns the sum of all values ​​to show the active parameter inserted by.
        @param asset_res:Object active fixed type.
                    type: account.asset.asset
                    default value: False
        @return: Returns the sum of values.
                type:dict
        '''
        sum_purchase_value = 0.0
        sum_value_residual = 0.0
        sum_jan = 0.0
        sum_feb = 0.0
        sum_marz = 0.0
        sum_abr = 0.0
        sum_may = 0.0
        sum_jun= 0.0
        sum_jul= 0.0
        sum_ago= 0.0
        sum_sep= 0.0
        sum_oct= 0.0
        sum_nov= 0.0
        sum_dic= 0.0
        sum_total_deprec_acum= 0.0
        sum_acumulate= 0.0
        sum = 0.0

        for ass in asset_res:
          result = {}
          sum_purchase_value+= ass['purchase_value']
          sum_value_residual+= ass['value_residual']
          sum_total_deprec_acum+= ass['sum']
          sum_acumulate+= ass['accumulated']
          if ass.has_key('enero'):
           sum_jan+= ass['enero']
          if ass.has_key('febrero'):
           sum_feb+= ass['febrero']
          if ass.has_key('marzo'):
           sum_marz+= ass['marzo']
          if ass.has_key('abril'):
           sum_abr+= ass['abril']
          if ass.has_key('mayo'):
           sum_may+= ass['mayo']
          if ass.has_key('junio'):
           sum_jun+= ass['junio']
          if ass.has_key('julio'):
           sum_jul+= ass['julio']
          if ass.has_key('agosto'):
           sum_ago+= ass['agosto']
          if ass.has_key('septiembre'):
           sum_sep+= ass['septiembre']
          if ass.has_key('octubre'):
            sum_oct+= ass['octubre']
          if ass.has_key('noviembre'):
            sum_nov+= ass['noviembre']
          if ass.has_key('diciembre'):
            sum_dic+= ass['diciembre']

        result['total_purchase_value'] = sum_purchase_value
        result['total_value_residual'] = sum_value_residual
        result['total_deprec_acum'] = sum_total_deprec_acum
        result['total_enero'] = sum_jan
        result['total_febrero'] = sum_feb
        result['total_marzo'] = sum_marz
        result['total_abril'] = sum_abr
        result['total_mayo'] = sum_may
        result['total_junio'] = sum_jun
        result['total_julio'] = sum_jul
        result['total_agosto'] = sum_ago
        result['total_septiembre'] = sum_sep
        result['total_octubre'] = sum_oct
        result['total_noviembre'] = sum_nov
        result['total_diciembre'] = sum_dic
        result['total_accumulated'] = sum_acumulate
        return  result

    def _get_asset_module(self, wizobj):
        '''
        Function _get_asset_module:Returns a list containing 3 dictionaries, one with information module,
         one with the values ​​of the subtotals and other with grand totals of each page of the report.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return: Returns a list containing 3 dictionaries with corresponding information.
                type:list
        '''
        asset_res = []
        total = []
        a= 0
        a1=0
        sum = 0.0
        values = {}
        aux = {}
        sum_acumulate = 0.0
        b = 0
        b1 = 0
        counter=0
        if wizobj.asset_module_report[0].id != False:
            asset_entries_obj = self.pool.get('df.monthly.depreciation.entries')
            asset_entries_line_obj = self.pool.get('df.monthly.depreciation.entries.lines')
            historys_obj = self.pool.get('account.asset.history')
            result = {}
            purchase_value = wizobj.asset_module_report.purchase_value[0]
            tax = wizobj.asset_module_report.depreciation_tax[0]
            value_residual= wizobj.asset_module_report.value_residual[0]
            domain = [('asset_module_id', '=', wizobj.asset_module_report.id[0])]
            asset_entries_ids = asset_entries_obj.search(self.cr, self.uid, domain)
            historys_ids = historys_obj.search(self.cr, self.uid, domain)
            if asset_entries_ids:
                asset_entries = asset_entries_obj.browse(self.cr, self.uid, asset_entries_ids[0])
                domain_1 = [('depreciation_entries_id', '=', asset_entries_ids[0])]
                asset_entries_line_ids = asset_entries_line_obj.search(self.cr, self.uid, domain_1)
                if asset_entries_line_ids:
                    if (wizobj.asset_module_report.state != 'draft'):
                        result['name'] = wizobj.asset_module_report.name[0]
                        result['inventory_number'] = wizobj.asset_module_report.inventory_number[0]
                        result['purchase_value'] = wizobj.asset_module_report.purchase_value[0]
                        result['value_residual'] = wizobj.asset_module_report.value_residual[0]
                        result['depreciation_tax'] = wizobj.asset_module_report.depreciation_tax[0]
                        a = float(format(((purchase_value * tax) / 100) / 12, '.2f'))
                        result['depreciar_monthly'] = a
                        a1= ( purchase_value - value_residual)
                        result['total_deprec_acum'] = a1
                        b= asset_entries.date_high.split('-')
                        b1 = b[2] + '-'+ b[1] +'-'+ b[0]
                        result['date_high'] = b1
                        # result['date_high'] = asset_entries.date_high
                        result['date_low'] = asset_entries.date_low
                        result['asset_entries_id'] = asset_entries.id
                        for lines in asset_entries_line_obj.browse(self.cr, self.uid, asset_entries_line_ids):
                            if (datetime.now().year == int(lines.year)):
                                if lines.month_line.number == '01':
                                    sum+= lines.depreciation_value
                                    result['enero'] = lines.depreciation_value
                                elif lines.month_line.number == '02':
                                    sum+= lines.depreciation_value
                                    result['febrero'] = lines.depreciation_value
                                elif lines.month_line.number == '03':
                                    sum+= lines.depreciation_value
                                    result['marzo'] = lines.depreciation_value
                                elif lines.month_line.number == '04':
                                    sum+= lines.depreciation_value
                                    result['abril'] = lines.depreciation_value
                                elif lines.month_line.number == '05':
                                    sum+= lines.depreciation_value
                                    result['mayo'] = lines.depreciation_value
                                elif lines.month_line.number == '06':
                                    sum+= lines.depreciation_value
                                    result['junio'] = lines.depreciation_value
                                elif lines.month_line.number == '07':
                                    sum+= lines.depreciation_value
                                    result['julio'] = lines.depreciation_value
                                elif lines.month_line.number == '08':
                                    sum+= lines.depreciation_value
                                    result['agosto'] = lines.depreciation_value
                                elif lines.month_line.number == '09':
                                    sum+= lines.depreciation_value
                                    result['septiembre'] = lines.depreciation_value
                                elif lines.month_line.number == '10':
                                    sum+= lines.depreciation_value
                                    result['octubre'] = lines.depreciation_value
                                elif lines.month_line.number == '11':
                                    sum+= lines.depreciation_value
                                    result['noviembre'] = lines.depreciation_value
                                elif lines.month_line.number == '12':
                                    sum+= lines.depreciation_value
                                    result['diciembre'] = lines.depreciation_value
                        result['sum']= sum
                        a = historys_obj.browse(self.cr, self.uid, historys_ids)
                        date_split= a[0].date.split('-')
                        date_split_result= date_split[0]
                        if (datetime.now().year == int(date_split_result)):
                            sum_acumulate= a[0].amount_depreciation_accum + sum
                            result['accumulated'] = sum_acumulate
                asset_res.append(result)
            if asset_res:
                values['items'] = asset_res
                values['total'] = self._get_subtotal(asset_res)
                values['general_total'] = self._get_acumulate(aux, self._get_subtotal(asset_res))
                total.append(values)
            return total
        else:
            asset_module_obj = self.pool.get('df.asset.module')
            asset_entries_obj = self.pool.get('df.monthly.depreciation.entries')
            asset_entries_line_obj = self.pool.get('df.monthly.depreciation.entries.lines')
            company_module_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'df.asset.module')
            asset_module_ids = asset_module_obj.search(self.cr, self.uid, [('company_id', '=', company_module_id), ('state', '!=','draft')])
            historys_obj = self.pool.get('account.asset.history')
            for mod in asset_module_obj.browse(self.cr, self.uid, asset_module_ids):
                sum = 0.0
                result = {}
                asset_entries_ids = asset_entries_obj.search(self.cr, self.uid, [('asset_module_id', '=', mod.id)])
                historys_ids = historys_obj.search(self.cr, self.uid, [('asset_module_id', '=',mod.id)])
                if asset_entries_ids:
                    asset_entries = asset_entries_obj.browse(self.cr, self.uid, asset_entries_ids[0])
                    asset_entries_line_ids = asset_entries_line_obj.search(self.cr, self.uid, [('depreciation_entries_id', '=', asset_entries_ids)])
                    if asset_entries_line_ids:
                        result['name'] = mod.name
                        result['inventory_number'] = mod.inventory_number
                        result['purchase_value'] = mod.purchase_value
                        result['value_residual'] = mod.value_residual
                        result['depreciation_tax'] = mod.depreciation_tax
                        a = float(format(((mod.purchase_value * mod.depreciation_tax) / 100) / 12, '.2f'))
                        result['depreciar_monthly'] = a
                        result['total_deprec_acum'] = (mod.purchase_value - mod.value_residual)
                        if asset_entries.date_high:
                            b= asset_entries.date_high.split('-')
                            b1 = b[2] + '-'+ b[1] +'-'+ b[0]
                            result['date_high'] = b1
                        else:
                            result['date_high'] = asset_entries.date_high
                            # result['date_high'] = asset_entries.date_high
                        result['date_low'] = asset_entries.date_low
                        result['asset_entries_id'] = asset_entries.id
                        for lines in asset_entries_line_obj.browse(self.cr, self.uid, asset_entries_line_ids):
                            if (datetime.now().year == int(lines.year)):
                                if lines.month_line.number == '01':
                                    sum+= lines.depreciation_value
                                    result['enero'] = lines.depreciation_value
                                elif lines.month_line.number == '02':
                                    sum+= lines.depreciation_value
                                    result['febrero'] = lines.depreciation_value
                                elif lines.month_line.number == '03':
                                    sum+= lines.depreciation_value
                                    result['marzo'] = lines.depreciation_value
                                elif lines.month_line.number == '04':
                                    sum+= lines.depreciation_value
                                    result['abril'] = lines.depreciation_value
                                elif lines.month_line.number == '05':
                                    sum+= lines.depreciation_value
                                    result['mayo'] = lines.depreciation_value
                                elif lines.month_line.number == '06':
                                    sum+= lines.depreciation_value
                                    result['junio'] = lines.depreciation_value
                                elif lines.month_line.number == '07':
                                    sum+= lines.depreciation_value
                                    result['julio'] = lines.depreciation_value
                                elif lines.month_line.number == '08':
                                    sum+= lines.depreciation_value
                                    result['agosto'] = lines.depreciation_value
                                elif lines.month_line.number == '09':
                                    sum+= lines.depreciation_value
                                    result['septiembre'] = lines.depreciation_value
                                elif lines.month_line.number == '10':
                                    sum+= lines.depreciation_value
                                    result['octubre'] = lines.depreciation_value
                                elif lines.month_line.number == '11':
                                    sum+= lines.depreciation_value
                                    result['noviembre'] = lines.depreciation_value
                                elif lines.month_line.number == '12':
                                    sum+= lines.depreciation_value
                                    result['diciembre'] = lines.depreciation_value
                        result['sum']= sum
                        a = historys_obj.browse(self.cr, self.uid, historys_ids)
                        date_split= a[0].date.split('-')
                        date_split_result= date_split[0]
                        if (datetime.now().year == int(date_split_result)):
                            sum_acumulate= a[0].amount_depreciation_accum + sum
                            result['accumulated'] = sum_acumulate
                asset_res.append(result)
                if asset_res.__len__() == 30:
                    values['items'] = asset_res
                    values['total'] = self._get_subtotal(asset_res)
                    values['general_total'] = self._get_acumulate(aux, self._get_subtotal(asset_res))
                    aux = values['general_total']
                    total.append(values)
                    asset_res = []
                    values = {}
            if asset_res:
                values['items'] = asset_res
                values['total'] = self._get_subtotal(asset_res)
                values['general_total'] = self._get_acumulate(aux, self._get_subtotal(asset_res))
                total.append(values)
            return values








report_sxw.report_sxw('report.month_depreciation_register', 'df_asset.general.reports',
                      'addons/df_asset_reports/report/df_month_depreciation_register.rml',
                      parser=df_month_depreciation_register,
                      header=False)


