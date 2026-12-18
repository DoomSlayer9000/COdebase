# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Sub-Ledger" Report
'''
import time

from openerp.tools.translate import _

from openerp.report import report_sxw
from osv import osv


class df_sub_ledger_report(report_sxw.rml_parse):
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
        super(df_sub_ledger_report, self).__init__(cr, uid, name, context=context)

        if context.get('active_ids', False):

            submay_report_pool = self.pool.get('df_asset.sub.ledger.reports')
            wizobj = submay_report_pool.browse(self.cr, self.uid, context.get('active_ids', False)[0])

            asset_category_pool = self.pool.get('account.asset.category')

            if not wizobj.category_id:
                cat = asset_category_pool.search(self.cr, self.uid, [('groups', '=', wizobj.groups)])
            else:
                cat = [wizobj.category_id.id]

            asset_pool = self.pool.get('account.asset.asset')
            if cat:
                company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
                domain_asset = [('company_id', '=', company_id), ('category_id', 'in', tuple(cat))]
                if wizobj.area:
                    domain_asset.append(('area', '=', wizobj.area.id))

                asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)

                if len(asset_ids) == 0:
                    raise osv.except_osv(_('Information'), _('Not exists any registered sub-ledger asset.'))
                else:
                    asset_module_ids = []
                    asset_list = []
                    for asset_id in asset_ids:
                        asset = asset_pool.browse(self.cr, self.uid, asset_id)
                        if asset.asset_module_id:
                            if asset.asset_module_id.id not in asset_module_ids:
                                asset_module_ids.append(asset.asset_module_id.id)
                        else:
                            asset_list.append(asset_id)
                    asset_ids = asset_list

                    # move_asset_pool = self.pool.get('df.asset.move')
                    # domain_move = [('state', '=', 'confirmed'), ('account_asset_asset_id', 'in', tuple(asset_ids))]
                    # domain_move_module = [('state', '=', 'confirmed'), ('asset_module_id', 'in', tuple(asset_module_ids))]
                    # if wizobj.period_start and wizobj.period_end:
                    #     domain_move.append(('date', '>=', wizobj.period_start.date_start))
                    #     domain_move.append(('date', '<=', wizobj.period_end.date_stop))
                    #     domain_move_module.append(('date', '>=', wizobj.period_start.date_start))
                    #     domain_move_module.append(('date', '<=', wizobj.period_end.date_stop))

                    move_asset_pool = self.pool.get('account.asset.history')
                    domain_move = [('asset_id', 'in', tuple(asset_ids))]
                    domain_move_module = [('asset_module_id', 'in', tuple(asset_module_ids))]
                    if wizobj.period_start and wizobj.period_end:
                        domain_move.append(('date', '>=', wizobj.period_start.date_start))
                        domain_move.append(('date', '<=', wizobj.period_end.date_stop))
                        domain_move_module.append(('date', '>=', wizobj.period_start.date_start))
                        domain_move_module.append(('date', '<=', wizobj.period_end.date_stop))

                    move_ids = []
                    if asset_ids:
                        for move_id in move_asset_pool.search(self.cr, self.uid, domain_move):
                            move_ids.append(move_id)
                    if asset_module_ids:
                        for move_id in move_asset_pool.search(self.cr, self.uid, domain_move_module):
                            move_ids.append(move_id)
                    if not move_ids:
                        raise osv.except_osv(_('Information'), _('Not exists any registered sub-ledger asset.'))

                    # asset_check = {}
                    # for a in move_asset_pool.browse(self.cr, self.uid, move_ids):
                    #     for movc in a.account_move_ids:
                    #         if movc.state == 'draft':
                    #             asset_check[a.id] = True
                    #
                    # if len(asset_check) >= len(move_ids):
                    #     raise osv.except_osv(_('Information'), _('Not exists any registered sub-ledger asset.'))

        self.id_obj = {}
        self.localcontext.update({
            'time': time,
            'get_assets': self._get_assets,
            'get_company_reeup': self._get_company_reeup,
            'get_company_nae': self._get_company_nae,
            'get_entity': self._get_entity,
            'get_entity_code': self._get_entity_code,
            'get_document_number': self._get_document_number,
            'get_internal_move': self._get_internal_move,
            'group_of_active': self._group_of_active,
            'get_move': self._get_move,
            'get_asset_module_objects': self._get_asset_module_objects,
            'get_asset_module_other': self._get_asset_module_other,
            'get_inicial_value': self._get_inicial_value,


            #'get_sum_depreciation_line': self._get_sum_depreciation_line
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

    def _get_company_reeup(self):
        '''
        Function _get_company_reeup: Returns the company's REEUP code.
        @param self: the self object of class Python
        @return: Returns the company's REEUP code.
        '''
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        if company_id:
            return self.pool.get('res.company').browse(self.cr, self.uid, company_id).reup_code

        return ''

    def _get_company_nae(self):
        '''
        Function _get_company_nae: Returns the company's NAE.
        @param self: the self object of class Python
        @return: Returns the company's NAE.
        '''
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        if company_id:
            return self.pool.get('res.company').browse(self.cr, self.uid, company_id).nae

        return ''

    def _get_document_number(self, datas):
        '''
        Function _get_document_number:Returns a data dictionary with values ​​assigned
         to the different groups in the category of fixed assets.
        @param datas:Data to generate.
        @return:
                type:dictionary
        '''
        if datas[0].groups == '01': return '02'
        if datas[0].groups == '02': return '03'
        if datas[0].groups == '03': return '04'
        if datas[0].groups == '04': return '05'
        if datas[0].groups == '05': return '06'
        if datas[0].groups == '06': return '07'

    def _get_internal_move(self, asset_id):
        '''
        Function _get_internal_move:Returns a data dictionary information rate movements: internal transfer have been made
        to the asset that belongs introduced as a parameter identifier.
        @param asset_id:
        @return:Data dictionary with values ​​assigned to information movement.
                type:dictionary
        '''
        move_asset_pool = self.pool.get('df.asset.move')
        area_pool = self.pool.get('df.resp.area')
        asset_move_category_pool = self.pool.get('df.asset.move.category')

        internal_categ_ids = asset_move_category_pool.search(self.cr, self.uid, [('code', '=', '10')])
        int_mov = []
        if internal_categ_ids:
            domain_move = [('state', '=', 'confirmed'), ('account_asset_asset_id', '=', asset_id),
                           ('asset_move_category_id', '=', internal_categ_ids[0])]
            internal_move_ids = move_asset_pool.search(self.cr, self.uid, domain_move)

            for mv in move_asset_pool.browse(self.cr, self.uid, internal_move_ids):
                at = {}
                at['move_number'] = mv.emission_number
                at['move_date'] = mv.date
                origin_area = area_pool.browse(self.cr, self.uid, mv.account_asset_asset_id.old_area)
                at['origin_area'] = origin_area.code
                at['final_area'] = mv.reception_area.code
                int_mov.append(at)
        return int_mov

    def _get_assets(self, datas):
        """
         This method returns the entity for a single asset.
         :param asset_object:
         :return:
         """
        mov_asset_ids = []
        arr_asset_id = []
        name = ""
        asset_category_pool = self.pool.get('account.asset.category')
        asset_pool = self.pool.get('account.asset.asset')
        asset_module_pool = self.pool.get('df.asset.module')
        move_asset_pool = self.pool.get('df.asset.move')
        area_pool = self.pool.get('df.resp.area')
        asset_id_history = []
        move_history_ids = []
        module_history_ids = []
        asset_id_move = []
        historys = self.pool.get('account.asset.history').search(self.cr, self.uid, [])
        for history in self.pool.get('account.asset.history').browse(self.cr, self.uid, historys):
            if history.asset_id:
                asset_id_history.append(history.asset_id.id)
            if history.move_id:
                move_history_ids.append(history.move_id.id)
            if history.asset_module_id:
                module_history_ids.append(history.asset_module_id.id)

        domain = [('id', 'in', tuple(asset_id_history))]
        #domain_move = [('id', 'in', tuple(move_history_ids))]
        if module_history_ids:
            domain_module = [('id', 'in',tuple(module_history_ids)),('state', '!=', 'draft')]
        else:
            domain_module = [('state', '!=', 'draft')]
        #domain_move = [('id', 'in', tuple(move_history_ids))]

        if not datas[0].category_id:
            cat = asset_category_pool.search(self.cr, self.uid, [('groups', '=', datas[0].groups)])
        else:
            cat = [datas[0].category_id.id]
            # cat = datas[0].reports.id
        if cat:
            company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
            domain.append(('category_id', 'in', tuple(cat)))
            domain_module.append(('category_id', 'in', tuple(cat)))
            domain.append(('company_id', '=', company_id))
            if datas[0].area or (datas[0].period_start and datas[0].period_end):
                if datas[0].area:
                    domain.append(('area', '=', datas[0].area.id))

            if datas[0].period_start and datas[0].period_end:
                domain.append(('date', '>=', datas[0].period_start.date_start))
                domain.append(('date', '<=', datas[0].period_end.date_stop))

        domain.append(('asset_module_id','=',False))
        asset_ids = asset_pool.search(self.cr, self.uid, domain)
        asset_module_ids = asset_module_pool.search(self.cr, self.uid, domain_module)

        asset_data = []
        asset_data = asset_pool.read(self.cr, self.uid, asset_ids, [])
        asset_module_data = asset_module_pool.read(self.cr, self.uid, asset_module_ids, [])

        asset_move_category_pool = self.pool.get('df.asset.move.category')
        higth_categ_ids = asset_move_category_pool.search(self.cr, self.uid, [('groups', '=', 'alta')])
        low_categ_ids = asset_move_category_pool.search(self.cr, self.uid, [('groups', '=', 'baja')])

        for a in asset_data:
            a_obj = asset_pool.browse(self.cr, self.uid, a['id'])

            a['sub_account_code'] = a_obj.category_id.account_asset_id.code
            a['sub_account_name'] = a_obj.category_id.account_asset_id.name
            a['line_ids'] = len(a['depreciation_line_ids'])/12
            a['asset_name'] = False

            if a_obj.category_id.groups == '01':
                a['space'] = a['space_area']

            if a_obj.category_id.groups == '02':
                a['country'] = a['transport_country']
                a['space'] = a['transport_space_add']
                a['model'] = a['transport_model']
                a['Marca'] = a['transport_mark']
                a['Tipo'] = a['equipment_type']
                a['No. Serie'] = a['transport_serial_number']
                a['Potencia'] = a['transport_power']
                a['Tonnage'] = a['transport_tonnage']
                a['No.Chassis'] = a['transport_chassis_number']
                a['model'] = a['transport_model']
                a['mark'] = a['transport_mark']
                a['type'] = a['equipment_type']
                a['serial_number'] = a['transport_serial_number']
                a['power'] = a['transport_power']
                a['tonnage'] = a['transport_tonnage']
                a['chassis_number'] = a['transport_chassis_number']
                a['motor_number'] = a['transport_number_motor']
                a['fecha_fabricacion'] = a['transport_manufacture_date']
                a['fuel_type'] = a['transport_fuel_type']
                a['chapa'] = a['transport_chapa']

            if a_obj.category_id.groups == '03':
                a['country'] = a['furniture_country']
                a['model'] = a['furniture_model']
                a['Marca'] = a['furniture_mark']
                a['No. Serie:'] = a['furniture_serial_number']
                a['Tipo'] = a['furniture_type']
                a['model'] = a['furniture_model']
                a['mark'] = a['furniture_mark']
                a['serial_number'] = a['furniture_serial_number']
                a['type'] = a['furniture_type']
                a['space'] = a['rel_space']

            if a_obj.category_id.groups == '04':
                a['purpose'] = a['animals_purpose']
                a['identification_number'] = a['identification_number']

        for module in asset_module_data:
            module_obj = asset_module_pool.browse(self.cr, self.uid, module['id'])
            name = []
            for asset in asset_pool.browse(self.cr, self.uid, module['account_asset_asset_ids']):
                name.append(asset.name)
            module['asset_name'] = name
            if module_obj.category_id.groups == '03':
                module['country'] = False
                module['model'] = False
                module['Marca'] = False
                module['No. Serie:'] = False
                module['Tipo'] = False
                module['model'] = False
                module['mark'] = False
                module['serial_number'] = False
                module['type'] = False
                module['space'] = False

            asset_data.append(module)
        return asset_data

    def _get_asset_module_objects(self, list):
        result = []

        if list.has_key('account_asset_asset_ids') != False:
            modules = self.pool.get('df.asset.module').browse(self.cr, self.uid, list['id'])
            if modules and modules.category_id.groups == '03':
                for asset_module in modules.account_asset_asset_ids:
                    result.append(asset_module.name)
                name = ', '.join(result)
                return name
        return result

    def _get_asset_module_other(self, list):
        result = []
        if list.has_key('account_asset_asset_ids') != False:
            modules = self.pool.get('df.asset.module').browse(self.cr, self.uid, list['id'])
            if modules and modules.category_id.groups == '06':
                for asset_module in modules.account_asset_asset_ids:
                    result.append(asset_module.name)
                name = ', '.join(result)
                return name
        return result

    def _get_move(self, list):
        if list.has_key('asset_module_id') == True and list['asset_module_id'] == False:
             historys_ids = self.pool.get('account.asset.history').search(self.cr, self.uid, [('asset_id', '=', list['id'])],
                                                                          order='date desc')
             if historys_ids:
                return self.pool.get('account.asset.history').read(self.cr, self.uid, historys_ids, [])
        elif list.has_key('account_asset_asset_ids') != False:
            historys_ids = self.pool.get('account.asset.history').search(self.cr, self.uid, [('asset_module_id', '=', list['id'])],
                                                                         order='date desc')
            if historys_ids:
                return self.pool.get('account.asset.history').read(self.cr, self.uid, historys_ids, [])
        return []



    def _group_of_active(self, datas):
        '''
        Function _group_of_active:Returns a data dictionary with the values ​​of the categories
         of fixed assets to create sections in rml file.
        @param datas:Data to generate.
        @return:Values ​​of the categories of fixed assets
                type:dictionary
        '''
        str_result = {}
        if datas[0].groups == '01':
            str_result['name'] = 'Building and construction'
        elif datas[0].groups == '02':
            str_result['name'] = 'Machine, equipment and transport'
        elif datas[0].groups == '03':
            str_result['name'] = 'Furniture and other objects'
        elif datas[0].groups == '04':
            str_result['name'] = 'Animals for work and productive use'
        elif datas[0].groups == '05':
            str_result['name'] = 'Permanent plantations'
        else:
            str_result['name'] = 'Others'

        return str_result

    def _get_inicial_value(self,data):
        if data.has_key('asset_module_id') == True and data['asset_module_id'] == False:
             historys_ids = self.pool.get('account.asset.history').search(self.cr, self.uid, [('asset_id', '=', data['id'])])
             if historys_ids:
                return self.pool.get('account.asset.history').read(self.cr, self.uid, historys_ids[0], [])
        elif data.has_key('account_asset_asset_ids') != False:
            historys_ids = self.pool.get('account.asset.history').search(self.cr, self.uid, [('asset_module_id', '=', data['id'])])
            if historys_ids:
                return self.pool.get('account.asset.history').read(self.cr, self.uid, historys_ids[0], [])


report_sxw.report_sxw('report.sub_ledger_report', 'df_asset.sub.ledger.reports',
                      'addons/df_asset_reports/report/df_sub_ledger_report.rml', parser=df_sub_ledger_report,
                      header=False)


