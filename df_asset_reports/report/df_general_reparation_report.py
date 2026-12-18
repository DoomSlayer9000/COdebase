# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "General Reparation" Report
'''
import time

from openerp.tools.translate import _

from report import report_sxw
from osv import osv


class df_general_reparation_report(report_sxw.rml_parse):
    '''
    This is the class who obtains and process the necessary
    data to show in the report document.
    '''
    _name = "df_general.reparation.report"

    def __init__(self, cr, uid, name, context):
        '''
        Function __init__: Function to be used by rml file to obtain
        the document style, static data and basic information to be shown
        in PDF document.
        '''
        super(df_general_reparation_report, self).__init__(cr, uid, name, context=context)
        # mov_ids = self.pool.get('df.asset.move').search(cr,uid,[])
        arr_asset_id = []
        cant = 0
        date_dict = {}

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

                for mov in self.pool.get('df.asset.move').browse(cr,uid,move_ids,context=context):
                    if mov.asset_move_category_id.code == '22':
                        arr_asset_id.append(mov.account_asset_asset_id.id)
                        if not date_dict.get(mov.account_asset_asset_id.id, False):
                            date_dict[mov.account_asset_asset_id.id] = mov.date

                mov_category_id = self.pool.get('df.asset.move.category').search(cr,uid,[('code','=','13')])
                for asset in self.pool.get('account.asset.asset').browse(cr,uid,arr_asset_id,context=context):

                    domain_movemt = [('state','=','confirmed'), ('account_asset_asset_id','=', asset.id), ('asset_move_category_id','=',mov_category_id[0])]
                    if date_dict.get(asset.id, False) and (asset.old_purchase_value < asset.purchase_value and asset.old_purchase_value > 0):
                        domain_movemt.append(('date', '>=', date_dict.get(asset.id, False)))

                        mov_asset_ids = self.pool.get('df.asset.move').search(cr,uid, domain_movemt)
                        if len(mov_asset_ids) != 0 or asset.old_purchase_value < asset.purchase_value:
                            cant += 1
                if cant == 0:
                    raise osv.except_osv(_('Information'),
                                         _('There are no assets with general repairs to increase their value.'))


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
        Function _get_assets:Returns a list of assets that have suffered overall repair.
        @param wizobj:the form arguments from Wizard like area of responsibility,
                    filter and others.
                    type: dictionary
                    default value: False
        @return:List of account.asset.asset objects.
                type:list
        '''
        asset_obj = self.pool.get('account.asset.asset')
        # mov_ids = self.pool.get('df.asset.move').search(self.cr,self.uid,[])
        arr_asset_id = []
        listIds = []
        date_dict = {}
        mov_ids = self._get_mov_ids(wizobj)
        mov_objs = self.pool.get('df.asset.move')

        for mov in mov_objs.browse(self.cr,self.uid,mov_ids):
            if mov.asset_move_category_id.code == '22':
                arr_asset_id.append(mov.account_asset_asset_id.id)
                if not date_dict.get(mov.account_asset_asset_id.id, False):
                    date_dict[mov.account_asset_asset_id.id] = mov.date

        mov_category_id = self.pool.get('df.asset.move.category').search(self.cr,self.uid,[('code','=','13')])

        for asset in self.pool.get('account.asset.asset').browse(self.cr,self.uid,arr_asset_id):
            domain_move = [('state','=','confirmed'), ('account_asset_asset_id','=', asset.id), ('asset_move_category_id','=',mov_category_id[0])]
            if date_dict.get(asset.id, False) and (asset.old_purchase_value < asset.purchase_value and asset.old_purchase_value > 0):
                domain_move.append(('date', '>=', date_dict.get(asset.id, False)))
                mov_asset_ids = self.pool.get('df.asset.move').search(self.cr, self.uid, domain_move)
                if len(mov_asset_ids) != 0 or asset.old_purchase_value < asset.purchase_value:
                    listIds.append(asset.id)

        return asset_obj.read(self.cr, self.uid, listIds, [])


report_sxw.report_sxw('report.general_reparation', 'df_asset.general.reports',
                      'addons/df_asset_reports/report/df_general_reparation_report.rml', parser=df_general_reparation_report,
                      header=False)



