# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Asset Control" Report
'''
# from chardet.test import count
import time
from datetime import datetime

from openerp.tools.translate import _

from report import report_sxw
from osv import osv


class df_asset_control_report(report_sxw.rml_parse):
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

        super(df_asset_control_report, self).__init__(cr, uid, name, context=context)

#        if context.get('active_ids', False):
#
#            asset_obj = self.pool.get('account.asset.asset')
#            # company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
#            # domain_asset = [('company_id','=',company_id)]
#            assets_id = asset_obj.search(self.cr, self.uid, [('area', '=',context.get('active_ids'))])
#            if len(assets_id) == 0:
#                raise osv.except_osv(_('Information'), _('Not exists any registered asset.'))

            # for asset in asset_obj.browse(cr, uid, assets_id, context=context):
            #     if not asset.receiver_name:
            #         raise osv.except_osv(_('Error !'),
            #                              _('You can not generate asset report without responsible assigned.'))


        self.localcontext.update({
            'time': time,
            'datetime': datetime,
            'str': str,
            'get_area_data': self._get_area_data,
            'get_entity': self._get_entity,
            # 'amount_of_active': self._amount_of_active,
            'get_assets': self._get_assets,
            'get_company_reeup': self._get_company_reeup,
            'get_company_nae': self._get_company_nae,
            'get_movh_date_data':self._get_movh_date_data,
            'get_movl_date_data':self._get_movl_date_data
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
            return self.pool.get('res.company').browse(self.cr, self.uid, company_id)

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

    def _amount_of_active(self, selected_assets):
        """
        This method returns the number of selected assets that have the parameter receiver_name.
        :param selected_assets:
        :return:
        """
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

#    def _get_assets(self, objetArea):
#        """
#         This method is used when a single asset is selected or when several.
#        :param objetAssets:
#        :return: List of account.asset.asset objects.
#        """
#        listIds = []
#        control_obj = self.pool.get('df.asset.control')
#        asset_obj = self.pool.get('account.asset.asset')
#
#        #for varAux in objetArea:
#        assets_id = asset_obj.search(self.cr, self.uid, [('area', '=',objetArea.id)])
#        for asset in asset_obj.browse(self.cr, self.uid, assets_id):
#                for control in asset.asset_control_ids:
#                    listIds.append(control.id)
#        return control_obj.browse(self.cr, self.uid, listIds)
    def _get_assets(self, objetArea):

        '''
        Function _get_assets: This method is used when a single area of responsibility is selected or when several.
        @param objetArea:Contains the selected area of responsibility.
                    type: list
                    default value: False
        @return: Returns the selected area of responsibility fixed assets.
                type:list
        '''
        listIds = []
        asset_obj = self.pool.get('account.asset.asset')

        #for varAux in objetArea:
        assets_id = asset_obj.search(self.cr, self.uid, [('area', '=',objetArea.id),('state', 'in',('open','idler'))])
        for asset in asset_obj.browse(self.cr, self.uid, assets_id):
            listIds.append(asset.id)
        return asset_obj.browse(self.cr, self.uid, listIds)

    def _get_area_data(self, area_id):
        """
        This method returns the data in a given area identifier.
        :param area_id:
        :return:
        """
        result = {}
        obj_result = self.pool.get('df.resp.area').read(self.cr, self.uid, area_id.id, [])
        return obj_result

    def _get_movh_date_data(self, asset):
        '''
        Function _get_movh_date_data:Returns the date and the number of high emission of movement of an asset belonging to a specific area.
        @param asset:Fixed assets belonging to a specific area of responsibility.
                    type: object
        @return: Returns the date of discharge from active movement as well as the number of emission of the movement.
                type:list
        '''
        #retorna una lista con la fecha de alta del activo asi como el numero de emision del movimiento
        list = {}
        if asset.initial_load_id:
            history_obj = self.pool.get('account.asset.history')
            history_id = history_obj.search(self.cr, self.uid,[('asset_id', '=', asset.id)])
            history_asset_objs = history_obj.browse(self.cr, self.uid, history_id)
            for history in history_asset_objs:
                if history.asset_initial_load_id:
                    list['date'] = history_asset_objs[0].date
                    list['emission_number'] = history_asset_objs[0].emission_number
            return list
        else:
            move_asset_ids = self.pool.get('df.asset.move').search(self.cr, self.uid,
                                                        [('account_asset_asset_id', '=', asset.id), ('state', '=','confirmed')])
            move_asset_objs = self.pool.get('df.asset.move').browse(self.cr, self.uid, move_asset_ids)
            for move in move_asset_objs:
                if move.asset_move_category_id.groups == 'alta':
                    list['date'] = move.date
                    list['emission_number'] = move.emission_number
                    return list
                    #return self.pool.get('df.asset.move').read(self.cr, self.uid, move.id, [])
        return ''

    def _get_movl_date_data(self,asset):
        '''
        Function _get_movl_date_data:Returns the data of the low movement of an asset belonging to a specific area of responsibility.
        @param asset:Fixed assets belonging to a specific area of responsibility.
                    type: object
        @return: Returns a dict that contains the data of the low movement.
                type:dictionary
        '''
        move_asset_ids = self.pool.get('df.asset.move').search(self.cr, self.uid,
                                                    [('account_asset_asset_id', '=',asset.id),('state', '=','confirmed')])
        move_asset_objs = self.pool.get('df.asset.move').browse(self.cr, self.uid,move_asset_ids)
        for move in move_asset_objs:
            if move.asset_move_category_id.groups == 'baja':
                return self.pool.get('df.asset.move').read(self.cr, self.uid, move.id, [])            
        return ''


report_sxw.report_sxw('report.asset_control', 'df.resp.area',
                      'addons/df_asset_reports/report/df_asset_control_report.rml', parser=df_asset_control_report,
                      header=False)

