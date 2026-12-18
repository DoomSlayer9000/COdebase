# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Listed Inventory Number" Report
'''
import time

from openerp.tools.translate import _

from report import report_sxw
from osv import osv


class df_listed_inventory_number_report(report_sxw.rml_parse):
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
        super(df_listed_inventory_number_report, self).__init__(cr, uid, name, context=context)
        if context.get('active_ids', False):

            general_report_pool = self.pool.get('df_asset.general.reports')
            wizobj = general_report_pool.browse(self.cr, self.uid, context.get('active_ids', False)[0])
            asset_pool = self.pool.get('account.asset.asset')
            asset_module_pool = self.pool.get('df.asset.module')
            company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
            domain_asset = [('company_id','=',company_id),('state','!=','draft')]
            #domain_asset_module = [('company_id','=',company_id),('state','!=','draft')]

            if wizobj.category_id:
                domain_asset.append(('category_id','=',wizobj.category_id.id))
                #domain_asset_module.append(('category_id','=',wizobj.category_id.id))

            if wizobj.area:
                domain_asset.append(('area', '=', wizobj.area.id))
                #domain_asset_module.append(('area', '=', wizobj.area.id))

            asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)
            #asset_module_ids = asset_module_pool.search(self.cr, self.uid, domain_asset_module)

            if len(asset_ids) == 0:
                raise osv.except_osv(_('Information'), _('Not exists any registered asset.'))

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

    def _get_asset_ids(self, wizobj):
        '''
        Function _get_asset_ids:Returns a list with the id of fixed assets that meet the criteria selected in the wizard.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return:List of account.asset.asset objects.
                type:list
        '''
        wizobj= wizobj[0]

        asset_pool = self.pool.get('account.asset.asset')
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        domain_asset = [('company_id','=',company_id),('state','!=','draft')]
        if wizobj.category_id:
            domain_asset.append(('category_id','=',wizobj.category_id.id))
        if wizobj.area:
            domain_asset.append(('area', '=', wizobj.area.id))

        asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)

        return asset_ids

    def _get_module_ids(self, wizobj):

        wizobj= wizobj[0]

        asset_module_pool = self.pool.get('df.asset.module')
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        domain_asset = [('company_id','=',company_id),('state','!=','draft')]
        domain_asset_module = [('company_id','=',company_id),('state','!=','draft')]

        if wizobj.category_id:
            domain_asset_module.append(('category_id','=',wizobj.category_id.id))

        if wizobj.area:
            domain_asset_module.append(('area', '=', wizobj.area.id))

        asset_module_ids = asset_module_pool.search(self.cr, self.uid, domain_asset_module)

        return asset_module_ids

    def _get_assets(self, wizobj):
        '''
        Function _get_assets:Returns with asset data a dictionary as a list of id
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return:
                type:dict
        '''
        listIds = []
        listmodIds = []
        result = []
        values = {}
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')
        asset_ids = self._get_asset_ids(wizobj)
        modules_ids = self._get_module_ids(wizobj)
        if asset_ids:
            for asset in asset_obj.browse(self.cr,self.uid, asset_ids):
                values['name'] = asset.name
                values['inventory_number'] = asset.inventory_number
                values['category_id'] = asset.category_id.name
                values['asset_module_id'] = asset.asset_module_id.name
                values['purchase_value'] = asset.purchase_value
                values['purchase_date'] = asset.purchase_date
                result.append(values)
                values = {}
        # if modules_ids:
        #     for module in asset_module_obj.browse(self.cr,self.uid, modules_ids):
        #         values['name'] = module.name
        #         values['inventory_number'] = module.inventory_number
        #         values['category_id'] = module.category_id.name
        #         values['asset_module_id'] = module.category_id.name
        #         values['purchase_value'] = module.purchase_value
        #         values['purchase_date'] = module.purchase_date
        #         result.append(values)
        #         values = {}
        return result


report_sxw.report_sxw('report.listed_inventory_number', 'df_asset.general.reports',
                      'addons/df_asset_reports/report/df_listed_inventory_number_report.rml', parser=df_listed_inventory_number_report,
                      header=False)


