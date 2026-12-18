# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Valuation" Report
'''
import time

from openerp.tools.translate import _

from report import report_sxw
from osv import osv


class df_valuation_report(report_sxw.rml_parse):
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
        super(df_valuation_report, self).__init__(cr, uid, name, context=context)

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
                    if mov.asset_move_category_id.code == '13':
                        arr_asset_id.append(mov.account_asset_asset_id.id)
                if len(arr_asset_id) == 0:
                    raise osv.except_osv(_('Information'),
                                         _('There are no assets with reevaluation by Appraisals.'))

        self.localcontext.update({
            'time': time,
            'get_entity': self._get_entity,
            'get_assets': self._get_assets,
            'get_company_reeup': self._get_company_reeup,
            'get_company_nae': self._get_company_nae,
            'get_area_code': self._get_area_code,

            })
        self.id_obj = {}

    def _get_area_code(self,area):
        '''
        Function _get_area_code: Returns given an area of ​​responsibility their code.
        @param area:List of df.resp.area objects.
                     default value: False
        @return: Returns a code.
                 type: char
        '''
        return self.pool.get('df.resp.area').browse(self.cr, self.uid, area[0]).code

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

    def _get_assets(self, wizobj):
        '''
        Function _get_assets:Returns a list of assets that has made ​​him a valuation.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return:List of account.asset.asset objects.
                type:list
        '''
        mov_ids = self._get_mov_ids(wizobj)
        mov_objs = self.pool.get('df.asset.move')
        asset_obj = self.pool.get('account.asset.asset')
        arr_asset_id = []
        for mov in mov_objs.browse(self.cr,self.uid,mov_ids):
            if mov.asset_move_category_id.code == '13':
                arr_asset_id.append(mov.account_asset_asset_id.id)
        return asset_obj.read(self.cr, self.uid, arr_asset_id, [])


report_sxw.report_sxw('report.Reevaluation', 'df_asset.general.reports',
                      'addons/df_asset_reports/report/df_valuation_report.rml', parser=df_valuation_report,
                      header=False)




