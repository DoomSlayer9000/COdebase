# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Asset by responsibility area" Report
'''
import time

from openerp.tools.translate import _

from report import report_sxw
from osv import osv


class df_asset_by_area_report(report_sxw.rml_parse):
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
        super(df_asset_by_area_report, self).__init__(cr, uid, name, context=context)
        if context.get('active_ids', False):

            general_report_pool = self.pool.get('df_asset.general.reports')
            wizobj = general_report_pool.browse(self.cr, self.uid, context.get('active_ids', False)[0])
            asset_pool = self.pool.get('account.asset.asset')
            company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')

            domain_asset = [('company_id','=',company_id),('state','!=','draft')]

            if wizobj.area:
                domain_asset.append(('area', '=', wizobj.area.id))

            asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)

            if len(asset_ids) == 0:
                raise osv.except_osv(_('Information'), _('Not exists any registered asset.'))
            else:

                asset_check = {}
                depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
                for a in self.pool.get('account.asset.asset').browse(cr,uid,asset_ids,context=context):
                    domain_depreciation = [('asset_id','=',a.id)]
                    depreciation_ids = depreciation_lin_obj.search(self.cr, self.uid, domain_depreciation)
                    depreciation_objs = depreciation_lin_obj.browse(cr, uid, depreciation_ids, context)
                    for d in depreciation_objs:
                        if d.move_id.state == 'posted':
                            asset_check[a.id] = True
                            break
#                if not len(asset_check):
#                    raise osv.except_osv(_('Information'), _('The depreciation are not accounted for.'))
       

        self.localcontext.update({
            'time': time,
            'get_entity': self._get_entity,
            'get_assets': self._get_assets,
            'get_area': self._get_area,
            'get_sum': self._get_sum,
            #'get_total': self._get_total,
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

    def _get_assets(self,area, wizobj):
        '''
        Function _get_assets: Returns the assets belonging to a specified area of responsibility.
        @param area: Area of ​​responsibility which want to get their assets.
                     type:string
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return: Returns a list of all the assets belonging to the area.
                type:list
        '''
        wizobj= wizobj[0]
        asset_pool = self.pool.get('account.asset.asset')
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')

        domain_asset = [('company_id','=',company_id),('state','!=','draft')]

        if wizobj.area:
            domain_asset.append(('area', '=', wizobj.area.id))

        asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)
        asset_check = {} #los k estan posteados
        asset_data = [] #lo k se imprime
        depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')

        for a in self.pool.get('account.asset.asset').browse(self.cr, self.uid, asset_ids):
            if a.area.id == area:
                depreciation_line_ids = depreciation_lin_obj.search(self.cr, self.uid,[('asset_id', '=', a.id)])
                depreciation_objs = depreciation_lin_obj.browse(self.cr, self.uid, depreciation_line_ids) #obtengo los objetos de las lineas de depreciaciond el activo
                data_temp = {}
                data_temp = asset_pool.read(self.cr, self.uid, a.id, [])
                dep_sum = 0
                for d in depreciation_objs:
                    if d.move_id.state == 'posted':
                        asset_check[a.id] = True
                        dep_sum += d.amount
                
#                if asset_check.get(a.id, False):
                data_temp['amount'] = dep_sum
                asset_data.append(data_temp)

        return asset_data

    #def check_move_posted_area(self, area, wizobj):
    #    wizobj= wizobj[0]
    #    asset_pool = self.pool.get('account.asset.asset')
    #    company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
    #
    #    domain_asset = [('company_id','=',company_id)]
    #
    #    if wizobj.area:
    #        domain_asset.append(('area', '=', wizobj.area.id))
    #
    #    asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)
    #    # asset_obj = self.pool.get('account.asset.asset')
    #    # company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
    #    # asset_ids = asset_obj.search(self.cr, self.uid,[('company_id','=',company_id)])
    #    asset_check = {} #los k estan posteados
    #    asset_data = [] #lo k se imprime
    #    depreciation_lin_obj = self.pool.get('account.asset.depreciation.line')
    #    for a in self.pool.get('account.asset.asset').browse(self.cr, self.uid, asset_ids):
    #        if a.area.id == area:
    #            depreciation_line_ids = depreciation_lin_obj.search(self.cr, self.uid,[('asset_id', '=', a.id)])
    #            depreciation_objs = depreciation_lin_obj.browse(self.cr, self.uid, depreciation_line_ids) #obtengo los objetos de las lineas de depreciaciond el activo
    #            data_temp = {}
    #            data_temp = asset_pool.read(self.cr, self.uid, a.id, [])
    #            dep_sum = 0
    #            for d in depreciation_objs:
    #                if d.move_id.state == 'posted':
    #                    asset_check[a.id] = True
    #                    dep_sum += d.amount
    #
    #            if asset_check.get(a.id, False):
    #                return True
    #    return False

    def _get_sum(self,area, wizobj):
        '''
        Function _get_sem: Returns the sum of the values ​​and depreciation of all assets belonging to the area of responsibility.
        @param area: Area of ​​responsibility which want to get their assets.
                    type: string
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return: Returns a list of values ​​and depreciation.
                type:list
        '''
        asset = self._get_assets(area, wizobj)
        dep_sum = 0
        purc_sum = 0
        for a in asset:
            dep_sum += a['amount']
            purc_sum += a['purchase_value']


        return [dep_sum, purc_sum]

    #def _get_total(self, wizobj):
    #    '''
    #    Function _get_total: Returns a total balance of an account.
    #    @param pos: a number that indicates the position in a list of account balance.
    #                type: integer
    #                default value: 0
    #    @return: Returns a total balance.
    #            type: integer
    #    '''
    #    areas = self._get_area(wizobj)
    #    dep_total = 0
    #    purc_total = 0
    #
    #    for resp in areas:
    #        sum = self._get_sum(resp.id, wizobj)
    #        dep_total += sum[0]
    #        purc_total += sum[1]
    #
    #    return [dep_total, purc_total]

    def _get_area(self,wizobj):
        '''
        Function _get_area:Returns the area of responsibility that responds to the selected parameters in the wizard.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return: Returns a list of area of responsibility.
                 type:list
        '''
        area_res = []
        asset_obj = self.pool.get('account.asset.asset')
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        asset_ids = asset_obj.search(self.cr, self.uid,[('company_id','=',company_id)])
        area_check = {}
        for ass in asset_obj.browse(self.cr,self.uid, asset_ids):
            if ass.area and area_check.get(ass.area.id, False) == False:
                if not wizobj[0].area:                    
#                    if self.check_move_posted_area(ass.area.id, wizobj):
                    area_res.append(ass.area)
                    area_check[ass.area.id] = True
                else:
                    if wizobj[0].area.id== ass.area.id:
#                        if self.check_move_posted_area(ass.area.id, wizobj):
                        area_res.append(ass.area)
                        area_check[ass.area.id] = True
                        break
        return area_res

report_sxw.report_sxw('report.assets_by_responsibility_area', 'df_asset.general.reports',
                      'addons/df_asset_reports/report/df_asset_by_area_report.rml', parser=df_asset_by_area_report,
                      header=False)
