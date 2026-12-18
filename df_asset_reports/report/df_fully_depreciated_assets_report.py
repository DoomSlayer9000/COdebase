# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Fully Depreciated Assets" Report
'''
import time

from openerp.tools.translate import _

from report import report_sxw
from osv import osv


class df_fully_depreciated_assets_report(report_sxw.rml_parse):
    '''
    This is the class who obtains and process the necessary
    data to show in the report document.
    '''
    def __init__(self, cr, uid, name, context):
        super(df_fully_depreciated_assets_report, self).__init__(cr, uid, name, context=context)
        var = []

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
                depreciation_asset_pool = self.pool.get('account.asset.depreciation.line')
                domain_depreciation = [('asset_id','in',tuple(asset_ids))]
                if wizobj.period_start and wizobj.period_end:
                    domain_depreciation.append(('depreciation_date','>=',wizobj.period_start.date_start))
                    domain_depreciation.append(('depreciation_date','<=',wizobj.period_end.date_stop))

                depreciation_ids = depreciation_asset_pool.search(self.cr, self.uid, domain_depreciation)

                if not depreciation_ids:
                    raise osv.except_osv(_('Information'), _('Not exists any registered depreciation asset.'))

                for row in asset_pool.browse(self.cr,self.uid, asset_ids):
                    if row.value_residual == 0:
                        var.append(row.id)
                        break

        if(len(var) == 0):
            raise osv.except_osv(_('Information'), _('Not exists any asset fully depreciated.'))

        self.localcontext.update({
            'time': time,
            'get_entity': self._get_entity,
            'get_assets': self._get_assets,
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

    def _get_assets(self,wizobj):
        '''
        Function _get_assets:Returns a list of all assets that have completed their useful life.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return:List of account.asset.asset objects.
                type:list
        '''
        wizobj=wizobj[0]
        asset_pool = self.pool.get('account.asset.asset')
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')



        domain_asset = [('company_id','=',company_id)]

        if wizobj.area:
            domain_asset.append(('area', '=', wizobj.area.id))

        if wizobj.category_id:
            domain_asset.append(('category_id','=',wizobj.category_id.id))

        asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)

        if asset_ids:

            depreciation_asset_pool = self.pool.get('account.asset.depreciation.line')
            domain_depreciation = [('asset_id','in',tuple(asset_ids))]
            if wizobj.period_start and wizobj.period_end:
                domain_depreciation.append(('depreciation_date','>=',wizobj.period_start.date_start))
                domain_depreciation.append(('depreciation_date','<=',wizobj.period_end.date_stop))

            depreciation_ids = depreciation_asset_pool.search(self.cr, self.uid, domain_depreciation)

            if depreciation_ids:
                listIds = []
                asset_obj = self.pool.get('account.asset.asset')
                asset_ids = self.pool.get('account.asset.asset').search(self.cr, self.uid,[])
                for asset in asset_obj.browse(self.cr,self.uid, asset_ids):
                    if asset.value_residual == 0:
                        listIds.append(asset.id)
        return asset_obj.read(self.cr, self.uid, listIds, [])


report_sxw.report_sxw('report.fully_depreciated_assets', 'df_asset.general.reports',
                      'addons/df_asset_reports/report/df_fully_depreciated_assets_report.rml', parser=df_fully_depreciated_assets_report,
                      header=False)


