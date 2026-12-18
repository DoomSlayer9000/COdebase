# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Responsibility Act Fixing Material" Report
'''
# from chardet.test import count
import time

from openerp.tools.translate import _

from report import report_sxw
from osv import osv


class df_asset_report(report_sxw.rml_parse):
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
        super(df_asset_report, self).__init__(cr, uid, name, context=context)
        asset_obj = self.pool.get('account.asset.asset')

        if context.get('active_ids', False):
            for asset in asset_obj.browse(cr, uid, context.get('active_ids'), context=context):
                if not asset.receiver_name:
                    raise osv.except_osv(_('Error !'),
                                         _('You can not generate asset report without responsible assigned.'))

        self.localcontext.update({
            'time': time,
            'get_area_data': self._get_area_data,
            'get_entity': self._get_entity,
            'amount_of_active': self._amount_of_active,
            'get_assets': self._get_assets,
            #'get_entity_for_single_asset': self._get_entity_for_single_asset,

        })
        self.id_obj = {}


    def _amount_of_active(self, selected_assets):
        '''
        Function _amount_of_active:Returns a dictionary with the values ​​none, one or more depending
        on the amount of assets that have been selected in the tree.
        @param selected_assets:List of items with one or more selected fixed assets in the tree.
                    type: list
                    default value: False
        @return: Values none, one or much.
                type:dictionary
        '''
        cant = 0
        for varAux in selected_assets:
            condition = self.pool.get('account.asset.asset').read(self.cr, self.uid, [varAux.id], ['receiver_name'])[0][
                'receiver_name']
            if condition:
                cant += 1

        str_result = {}
        if cant == 0:
            str_result['name'] = 'no'
        if cant == 1:
            str_result['name'] = 'one'
        else:
            str_result['name'] = 'more'
        return str_result

    def _get_assets(self, objetAssets):
        '''
        Function _get_assets:Return a list of fixed assets having liable.
        @param objetAssets:List of items with one or more selected fixed assets in the tree.
                    type: list
                    default value: False
        @return:List of fixed assets
                type:list
        '''
        listIds = []
        for varAux in objetAssets:
            if self.pool.get('account.asset.asset').read(self.cr, self.uid, [varAux.id], ['receiver_name'])[0][
                'receiver_name']:
                listIds.append(varAux.id)
        return self.pool.get('account.asset.asset').read(self.cr, self.uid, listIds, [])

    #def _get_entity_for_single_asset(self, asset_objects):
    #    """
    #    This method returns the entity for a single selected asset.
    #    :param asset_object:
    #    :return:
    #    """
    #    if asset_objects.partner_id.name:
    #        return asset_objects.partner_id.name
    #    return '_'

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

    #def _get_entity(self, assets_objects):
    #    """
    #    This method returns the entity for several selected assets
    #    :param assets_objects:
    #    :return:
    #    """
    #    if assets_objects['company_id'][1]:
    #        return assets_objects['company_id'][1]
    #    return '_'

    def _get_area_data(self, area_id):
        '''
        Function _get_area_data:Given the identifier of an area of ​​responsibility
        returns all information pertaining to it.
        @param area_id:Identifier of an area of ​​responsibility
                    type: list
                    default value: False
        @return:List of df.resp.area objects.
                type:list
        '''
        result = {}
        obj_result = self.pool.get('df.resp.area').read(self.cr, self.uid, area_id, [])
        return obj_result


report_sxw.report_sxw('report.resp_act', 'account.asset.asset',
                      'addons/df_asset/report/df_asset_report.rml', parser=df_asset_report,
                      header=False)

