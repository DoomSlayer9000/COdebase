# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Hig an Low" Report
'''
import time

from openerp.tools.translate import _

from report import report_sxw
from osv import osv


class df_high_and_low_report(report_sxw.rml_parse):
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
        super(df_high_and_low_report, self).__init__(cr, uid, name, context=context)

        if context.get('active_ids', False):

            general_report_pool = self.pool.get('df_asset.general.reports')
            wizobj = general_report_pool.browse(self.cr, self.uid, context.get('active_ids', False)[0])
            asset_pool = self.pool.get('account.asset.asset')
            company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
            domain_asset = [('company_id','=',company_id)]

            if wizobj.category_id:
                domain_asset.append(('category_id','=',wizobj.category_id.id))

            if wizobj.area:
                domain_asset.append(('area', '=', wizobj.area.id))

            asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)

            if len(asset_ids) == 0:
                raise osv.except_osv(_('Information'), _('Not exists any registered asset.'))
            else:
                move_asset_pool = self.pool.get('df.asset.move')
                domain_move = [('state','=','confirmed'), ('account_asset_asset_id','in',tuple(asset_ids))]
                if wizobj.period_start and wizobj.period_end:
                    domain_move.append(('date','>=',wizobj.period_start.date_start))
                    domain_move.append(('date','<=',wizobj.period_end.date_stop))

                move_ids = move_asset_pool.search(self.cr, self.uid, domain_move)

                if not move_ids:
                    raise osv.except_osv(_('Information'), _('Not exists any movements registered.'))

                arr_asset_id = []
                for mov in self.pool.get('df.asset.move').browse(cr,uid,move_ids,context=context):
                    if mov.asset_move_category_id.groups == 'alta' or mov.asset_move_category_id.groups == 'baja':
                        arr_asset_id.append(mov.account_asset_asset_id.id)

                if len(arr_asset_id) == 0:
                    raise osv.except_osv(_('Information'),
                                         _('There are no high or low movements.'))

        self.localcontext.update({
            'time': time,
            'get_entity': self._get_entity,
            'get_mov_high':self._get_mov_high,
            'get_mov_low':self._get_mov_low,
            'cant_low_mov':self._cant_low_mov,
            'cant_high_mov':self._cant_high_mov,
            'get_assets_data':self._get_assets_data,
            'get_company_reeup': self._get_company_reeup,
            'get_company_nae': self._get_company_nae


            })
        self.id_obj = {}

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

    def _get_mov_ids(self, wizobj):
        '''
        Function _get_mov_ids:Returns a list of the movements that you meet the parameters entered in the wizard.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return:List of df.asset.move objects.
                type:list
        '''
        result= []
        wizobj= wizobj[0]

        asset_pool = self.pool.get('account.asset.asset')
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        domain_asset = [('company_id','=',company_id)]

        if wizobj.category_id:
            domain_asset.append(('category_id','=',wizobj.category_id.id))

        if wizobj.area:
            domain_asset.append(('area', '=', wizobj.area.id))

        asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)

        domain_move = [('state','=','confirmed'), ('account_asset_asset_id','in',tuple(asset_ids))]
        if wizobj.period_start and wizobj.period_end:
            domain_move.append(('date','>=',wizobj.period_start.date_start))
            domain_move.append(('date','<=',wizobj.period_end.date_stop))

        mov_objs = self.pool.get('df.asset.move')
        mov_ids = mov_objs.search(self.cr,self.uid, domain_move )
        return mov_ids

    def _get_mov_high(self, wizobj):
        '''
        Function _get_mov_high:Returns a list with high movements who are confirmed.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return:List of df.asset.move objects.
                type:list
        '''
        result= []

        mov_ids = self._get_mov_ids(wizobj)
        mov_objs = self.pool.get('df.asset.move')
        for mov in mov_objs.browse(self.cr,self.uid, mov_ids):
            if mov.asset_move_category_id.groups == 'alta':
                result.append(mov.id)
        return mov_objs.read(self.cr, self.uid, result, [])

    def _get_mov_low(self, wizobj):
        '''
        Function _get_mov_low:Returns a list with low movements who are confirmed.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return:List of df.asset.move objects.
                type:list
        '''
        result= []
        mov_ids = self._get_mov_ids(wizobj)
        mov_objs = self.pool.get('df.asset.move')
        for mov in self.pool.get('df.asset.move').browse(self.cr,self.uid,mov_ids):
            if mov.asset_move_category_id.groups == 'baja' and mov.state == 'confirmed':
                result.append(mov.id)
        prueba = mov_objs.read(self.cr, self.uid, result, [])
        return mov_objs.read(self.cr, self.uid, result, [])



    def _get_assets_data(self, objs):
        '''
        Function _get_assets_data:Returns a data of an asset in an array given an id.
        @param obj:
                    type: dictionary
                    default value: False
        @return:List of account.asset.asset objects.
                type:list
        '''
        return self.pool.get('account.asset.asset').read(self.cr, self.uid, objs, [])

    def _cant_low_mov(self, wizobj):
        '''
        Function _get_low_mov:Returns a dictionary with values none or much in the case there are no movements or low.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return:
                type:dictionary
        '''
        # cant = 0
        # condition = self.pool.get('account.asset.asset')
        mov_asset_ids = []
        mov_ids = self._get_mov_ids(wizobj)
        mov_objs = self.pool.get('df.asset.move')
        arr_asset_id = []
        cant = 0
        for mov in mov_objs.browse(self.cr,self.uid,mov_ids):
            if mov.asset_move_category_id.groups == 'baja' and mov.state == 'confirmed':
                cant = 1
        str_result = {}
        if cant == 0:
            str_result['name'] = 'none'
        else:
            str_result['name'] = 'more'
        return str_result

    def _cant_high_mov(self, wizobj):
        '''
        Function _get_high_mov:Returns a dictionary with values none or much in the case there are no movements or high.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return:
                type:dictionary
        '''
        mov_ids = self._get_mov_ids(wizobj)
        mov_objs = self.pool.get('df.asset.move')
        arr_asset_id = []
        cant = 0
        for mov in mov_objs.browse(self.cr,self.uid,mov_ids):
            if mov.asset_move_category_id.groups == 'alta' and mov.state == 'confirmed':
                cant += 1
        str_result = {}
        if cant == 0:
            str_result['name'] = 'none'
        else:
            str_result['name'] = 'more'
        return str_result



report_sxw.report_sxw('report.reports_of_high_and_low', 'df_asset.general.reports',
                      'addons/df_asset_reports/report/df_high_and_low_report.rml', parser=df_high_and_low_report,
                      header=False)





