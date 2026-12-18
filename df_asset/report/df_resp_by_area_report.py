# from chardet.test import count
# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Assets By Area Responsible" Report
'''
import time
from report import report_sxw
from openerp.osv import fields, osv
from openerp.tools.translate import _


class df_resp_by_area_report(report_sxw.rml_parse):
    '''
    This is the class who obtains and process the necessary
    data to show in the report document.
    '''
    unVar = {}

    def __init__(self, cr, uid, name, context):
        '''
        Function __init__: Function to be used by rml file to obtain
        the document style, static data and basic information to be shown
        in PDF document.
        '''
        super(df_resp_by_area_report, self).__init__(cr, uid, name, context=context)
        if context.get('active_ids', False):

            resp_report_pool = self.pool.get('df_account.report.responsibility.act')
            wizobj = resp_report_pool.browse(self.cr, self.uid, context.get('active_ids', False)[0])
            asset_pool = self.pool.get('account.asset.asset')
            company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')

            domain_asset = [('company_id', '= ', company_id)]

            if wizobj.reception_area:
                domain_asset.append(('area', '=', wizobj.reception_area.id))

            if wizobj.receiver_name:
                domain_asset.append(('receiver_name', '=', wizobj.receiver_name.id))

            asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)

            if len(asset_ids) == 0:
                raise osv.except_osv(_('Information'), _('Not exists any registered asset for this area.'))

        self.localcontext.update({
            'time': time,
            'get_asset_data': self._get_asset_data,
            'get_employee_data': self._get_employee_data,
            'get_selected_area': self._get_selected_area,
        })
        self.id_obj = {}

    def _get_mov_ids(self, wizobj):

        wizobj= wizobj[0]

        asset_pool = self.pool.get('account.asset.asset')
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        domain_asset = [('company_id', '=', company_id)]

        if wizobj.reception_area:
            domain_asset.append(('area', '=', wizobj.reception_area.id))

        if wizobj.receiver_name:
            domain_asset.append(('receiver_name', '=', wizobj.receiver_name.id))


        asset_ids = asset_pool.search(self.cr, self.uid, domain_asset)
        return asset_ids

    def _get_employee_data(self, wizard_from_view_obj):
        """
        This method returns the data of the selected employee.

        :param wizard_from_view_obj:
        :return:
        """
        result_list = []
        wizard_obj = self.pool.get('df_account.report.responsibility.act').read(self.cr, self.uid,
                                                                                wizard_from_view_obj.id[0], [])
        result_var = self.pool.get('hr.employee').read(self.cr, self.uid, wizard_obj['receiver_name'][0], ['full_name'])
        result_list.append(result_var)
        return result_var

    def _get_selected_area(self, wizard_from_view_obj):

        wizard_obj = self.pool.get('df_account.report.responsibility.act').read(self.cr, self.uid,
                                                                                wizard_from_view_obj.id[0], [])

        return wizard_obj['reception_area'][1]

    def _get_asset_data(self, data):
        """
        This method returns the data of the assets that belong to the selected area and the recipient's name.

        :param wizard_from_view_obj:
        :return:
        """
        # wizard_obj = self.pool.get('df_account.report.responsibility.act').read(self.cr, self.uid,
        wizard_obj = data['form']                                                                        #wizard_from_view_obj.id[0], [])
        result_list = []
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        id_assets_list = self.pool.get('account.asset.asset').search(self.cr, self.uid,
                                                                     [(
                                                                          'area.id', '=',
                                                                          wizard_obj['reception_area'][0]),('company_id.id','=',company_id)])
        for auxiliar_var in id_assets_list:
            auxiliar_var1 = self.pool.get('account.asset.asset').read(self.cr, self.uid, auxiliar_var, [])
            if auxiliar_var1['receiver_name'][1]:
                if auxiliar_var1['receiver_name'][1] == wizard_obj['receiver_name'][1]:
                    result_list.append(
                        {'name': str(auxiliar_var1['name']), 'inventory_number': auxiliar_var1['inventory_number'], 'purchase_value': auxiliar_var1['purchase_value']})
        return result_list


report_sxw.report_sxw('report.df_resp_by_area_report', 'df_account.report.responsibility.act',
                      'addons/df_asset/report/df_resp_by_area_report.rml',
                      parser=df_resp_by_area_report,
                      header=False)
# header=False)
# header="internal")







