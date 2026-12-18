# -*- coding: utf-8 -*-
'''
    This file contains the code to print the "Account Balances-Subaccount" Report
'''
import time

from openerp.tools.translate import _

from report import report_sxw
from osv import osv


class df_account_balances_subaccount_report(report_sxw.rml_parse):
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
        super(df_account_balances_subaccount_report, self).__init__(cr, uid, name, context=context)
        category_ids = self.pool.get('account.asset.category').search(self.cr,self.uid,[])
        var = True
        if category_ids:
            for category in self.pool.get('account.asset.category').browse(self.cr,self.uid,category_ids):
                if category.account_asset_id or\
                    category.account_depreciation_id or\
                    category.account_expense_depreciation_id or\
                    category.account_purchase_id or\
                    category.account_dependencia_pass_id or\
                    category.account_dependencia_act_id or\
                    category.account_inversiones_id or \
                    category.account_ajust_falt_id or \
                    category.account_ajust_perd_id or \
                    category.account_ajust_sobr_id or\
                    category.account_donationre_id or\
                    category.account_donationee_id or\
                    category.account_donationrn_id or\
                    category.account_donationen_id or\
                    category.account_expense_depreciation_id:
                    var = False
        if var:
            raise osv.except_osv(_('Information'),
                                 _('There is no account registered.'))


        self.localcontext.update({
            'time': time,
            'get_entity': self._get_entity,
            'account_category': self._account_category,
            'get_currency': self._get_currency,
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

    def _get_currency(self, line):
       '''
       Function _get_currency: Returns the currency symbol of the configured accounts.
       @param line:Data an account.
                  type: dictionary
       @return: Returns Currency symbol.
                type: string
       '''
       account_obj = self.pool.get('account.account'). \
            browse(self.cr, self.uid, line['id'])
       currency = account_obj.currency_id.name
       if not currency:
            currency = account_obj.company_id.currency_id.name
       return currency

    def _account_category(self, wizobj):
        '''
       Function _account_category:This method loops through all categories of assets and stored in a data dictionary accounts who are configured.
       @param self:the self object of class Python
       @return: Account data that are configured.
                type: dictionary
       '''
        arr = []
        category_ids = self.pool.get('account.asset.category').search(self.cr,self.uid,[])
        result = []
        model = self.pool.get('ir.model.fields')

        def find_path(account,path):
            if account['code'] == '0':
                path.append(account)
            else:
                res = {
                    'id': account['parent_id'].id,
                    'type': account['parent_id'].type,
                    'code': account['parent_id'].code,
                    'name': account['parent_id'].name,
                    'level': account['parent_id'].level,
                    'debit': account['parent_id'].debit,
                    'credit': account['parent_id'].credit,
                    'balance': account['parent_id'].balance,
                    'parent_id': account['parent_id'].parent_id,
                    'bal_type': '',
                    }
                find_path(res,path)
                path.append(account)
        company_id = self.pool.get('res.company')._company_default_get(self.cr, self.uid, 'account.asset.asset')
        for category in self.pool.get('account.asset.category').browse(self.cr,self.uid,category_ids):

            if category.account_asset_id:
                if category.account_asset_id.company_id.id == company_id:
                    res = {
                        'id': category.account_asset_id.id,
                        'type': category.account_asset_id.type,
                        'code': category.account_asset_id.code,
                        'name': category.account_asset_id.name,
                        'level': category.account_asset_id.level,
                        'debit': category.account_asset_id.debit,
                        'credit': category.account_asset_id.credit,
                        'balance': category.account_asset_id.balance,
                        'parent_id': category.account_asset_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)
            if model.search(self.cr,self.uid, [('model', '=', 'account.asset.category'),( 'name','=', 'alternative_account_asset_id')]):
                if category.alternative_account_asset_id:
                    if category.account_asset_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_asset_id.id,
                            'type': category.alternative_account_asset_id.type,
                            'code': category.alternative_account_asset_id.code,
                            'name': category.alternative_account_asset_id.name,
                            'level': category.alternative_account_asset_id.level,
                            'debit': category.alternative_account_asset_id.debit,
                            'credit': category.alternative_account_asset_id.credit,
                            'balance': category.alternative_account_asset_id.balance,
                            'parent_id': category.alternative_account_asset_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)
            if category.account_depreciation_id:
                if category.account_depreciation_id.company_id.id == company_id:
                    res = {
                        'id': category.account_depreciation_id.id,
                        'type': category.account_depreciation_id.type,
                        'code': category.account_depreciation_id.code,
                        'name': category.account_depreciation_id.name,
                        'level': category.account_depreciation_id.level,
                        'debit': category.account_depreciation_id.debit,
                        'credit': category.account_depreciation_id.credit,
                        'balance': category.account_depreciation_id.balance,
                        'parent_id': category.account_depreciation_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)
            if category.account_expense_depreciation_id:
                if category.account_expense_depreciation_id.company_id.id == company_id:
                    res = {
                        'id': category.account_expense_depreciation_id.id,
                        'type': category.account_expense_depreciation_id.type,
                        'code': category.account_expense_depreciation_id.code,
                        'name': category.account_expense_depreciation_id.name,
                        'level': category.account_expense_depreciation_id.level,
                        'debit': category.account_expense_depreciation_id.debit,
                        'credit': category.account_expense_depreciation_id.credit,
                        'balance': category.account_expense_depreciation_id.balance,
                        'parent_id': category.account_expense_depreciation_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)

            if model.search(self.cr,self.uid, [('model', '=', 'account.asset.category'),( 'name','=', 'alternative_account_expense_depreciation_id')]):
                if category.alternative_account_expense_depreciation_id:
                    if category.account_expense_depreciation_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_expense_depreciation_id.id,
                            'type': category.alternative_account_expense_depreciation_id.type,
                            'code': category.alternative_account_expense_depreciation_id.code,
                            'name': category.alternative_account_expense_depreciation_id.name,
                            'level': category.alternative_account_expense_depreciation_id.level,
                            'debit': category.alternative_account_expense_depreciation_id.debit,
                            'credit': category.alternative_account_expense_depreciation_id.credit,
                            'balance': category.alternative_account_expense_depreciation_id.balance,
                            'parent_id': category.alternative_account_expense_depreciation_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)

            if category.account_purchase_id:
                if category.account_purchase_id.company_id.id == company_id:
                    res = {
                        'id': category.account_purchase_id.id,
                        'type': category.account_purchase_id.type,
                        'code': category.account_purchase_id.code,
                        'name': category.account_purchase_id.name,
                        'level': category.account_purchase_id.level,
                        'debit': category.account_purchase_id.debit,
                        'credit': category.account_purchase_id.credit,
                        'balance': category.account_purchase_id.balance,
                        'parent_id': category.account_purchase_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)

            if model.search(self.cr,self.uid, [('model', '=', 'account.asset.category'),( 'name','=', 'alternative_account_purchase_id')]):
                if category.alternative_account_purchase_id:
                    if category.account_purchase_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_purchase_id.id,
                            'type': category.alternative_account_purchase_id.type,
                            'code': category.alternative_account_purchase_id.code,
                            'name': category.alternative_account_purchase_id.name,
                            'level': category.alternative_account_purchase_id.level,
                            'debit': category.alternative_account_purchase_id.debit,
                            'credit': category.alternative_account_purchase_id.credit,
                            'balance': category.alternative_account_purchase_id.balance,
                            'parent_id': category.alternative_account_purchase_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)
            if category.account_dependencia_pass_id:
                if category.account_dependencia_pass_id.company_id.id == company_id:
                    res = {
                        'id': category.account_dependencia_pass_id.id,
                        'type': category.account_dependencia_pass_id.type,
                        'code': category.account_dependencia_pass_id.code,
                        'name': category.account_dependencia_pass_id.name,
                        'level': category.account_dependencia_pass_id.level,
                        'debit': category.account_dependencia_pass_id.debit,
                        'credit': category.account_dependencia_pass_id.credit,
                        'balance': category.account_dependencia_pass_id.balance,
                        'parent_id': category.account_dependencia_pass_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)

            if model.search(self.cr,self.uid, [('model','=','account.asset.category'),( 'name','=', 'alternative_account_dependencia_pass_id')]):
                if category.alternative_account_dependencia_pass_id:
                    if category.account_dependencia_pass_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_dependencia_pass_id.id,
                            'type': category.alternative_account_dependencia_pass_id.type,
                            'code': category.alternative_account_dependencia_pass_id.code,
                            'name': category.alternative_account_dependencia_pass_id.name,
                            'level': category.alternative_account_dependencia_pass_id.level,
                            'debit': category.alternative_account_dependencia_pass_id.debit,
                            'credit': category.alternative_account_dependencia_pass_id.credit,
                            'balance': category.alternative_account_dependencia_pass_id.balance,
                            'parent_id': category.alternative_account_dependencia_pass_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)
            if category.account_dependencia_act_id:
                if category.account_dependencia_act_id.company_id.id == company_id:
                    res = {
                        'id': category.account_dependencia_act_id.id,
                        'type': category.account_dependencia_act_id.type,
                        'code': category.account_dependencia_act_id.code,
                        'name': category.account_dependencia_act_id.name,
                        'level': category.account_dependencia_act_id.level,
                        'debit': category.account_dependencia_act_id.debit,
                        'credit': category.account_dependencia_act_id.credit,
                        'balance': category.account_dependencia_act_id.balance,
                        'parent_id': category.account_dependencia_act_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)
            if model.search(self.cr,self.uid, [('model', '=', 'account.asset.category'),( 'name','=', 'alternative_account_dependencia_act_id')]):
                if category.alternative_account_dependencia_act_id:
                    if category.account_dependencia_act_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_dependencia_act_id.id,
                            'type': category.alternative_account_dependencia_act_id.type,
                            'code': category.alternative_account_dependencia_act_id.code,
                            'name': category.alternative_account_dependencia_act_id.name,
                            'level': category.alternative_account_dependencia_act_id.level,
                            'debit': category.alternative_account_dependencia_act_id.debit,
                            'credit': category.alternative_account_dependencia_act_id.credit,
                            'balance': category.alternative_account_dependencia_act_id.balance,
                            'parent_id': category.alternative_account_dependencia_act_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)
            if category.account_inversiones_id:
                if category.account_inversiones_id.company_id.id == company_id:
                    res = {
                        'id': category.account_inversiones_id.id,
                        'type': category.account_inversiones_id.type,
                        'code': category.account_inversiones_id.code,
                        'name': category.account_inversiones_id.name,
                        'level': category.account_inversiones_id.level,
                        'debit': category.account_inversiones_id.debit,
                        'credit': category.account_inversiones_id.credit,
                        'balance': category.account_inversiones_id.balance,
                        'parent_id': category.account_inversiones_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)
            if model.search(self.cr,self.uid, [('model', '=', 'account.asset.category'),( 'name','=', 'alternative_account_inversiones_id')]):
                if category.alternative_account_inversiones_id:
                    if category.account_inversiones_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_inversiones_id.id,
                            'type': category.alternative_account_inversiones_id.type,
                            'code': category.alternative_account_inversiones_id.code,
                            'name': category.alternative_account_inversiones_id.name,
                            'level': category.alternative_account_inversiones_id.level,
                            'debit': category.alternative_account_inversiones_id.debit,
                            'credit': category.alternative_account_inversiones_id.credit,
                            'balance': category.alternative_account_inversiones_id.balance,
                            'parent_id': category.alternative_account_inversiones_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)
            if category.account_ajust_falt_id:
                if category.account_ajust_falt_id.company_id.id == company_id:
                    res = {
                        'id': category.account_ajust_falt_id.id,
                        'type': category.account_ajust_falt_id.type,
                        'code': category.account_ajust_falt_id.code,
                        'name': category.account_ajust_falt_id.name,
                        'level': category.account_ajust_falt_id.level,
                        'debit': category.account_ajust_falt_id.debit,
                        'credit': category.account_ajust_falt_id.credit,
                        'balance': category.account_ajust_falt_id.balance,
                        'parent_id': category.account_ajust_falt_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)
            if model.search(self.cr,self.uid, [('model', '=', 'account.asset.category'),( 'name','=', 'alternative_account_ajust_falt_id')]):
                if category.alternative_account_ajust_falt_id:
                    if category.account_ajust_falt_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_ajust_falt_id.id,
                            'type': category.alternative_account_ajust_falt_id.type,
                            'code': category.alternative_account_ajust_falt_id.code,
                            'name': category.alternative_account_ajust_falt_id.name,
                            'level': category.alternative_account_ajust_falt_id.level,
                            'debit': category.alternative_account_ajust_falt_id.debit,
                            'credit': category.alternative_account_ajust_falt_id.credit,
                            'balance': category.alternative_account_ajust_falt_id.balance,
                            'parent_id': category.alternative_account_ajust_falt_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)

            if category.account_ajust_perd_id:
                if category.account_ajust_perd_id.company_id.id == company_id:
                    res = {
                        'id': category.account_ajust_perd_id.id,
                        'type': category.account_ajust_perd_id.type,
                        'code': category.account_ajust_perd_id.code,
                        'name': category.account_ajust_perd_id.name,
                        'level': category.account_ajust_perd_id.level,
                        'debit': category.account_ajust_perd_id.debit,
                        'credit': category.account_ajust_perd_id.credit,
                        'balance': category.account_ajust_perd_id.balance,
                        'parent_id': category.account_ajust_perd_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)
            if model.search(self.cr,self.uid, [('model', '=', 'account.asset.category'),( 'name','=', 'alternative_account_ajust_perd_id')]):
                if category.alternative_account_ajust_perd_id:
                    if category.account_ajust_perd_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_ajust_perd_id.id,
                            'type': category.alternative_account_ajust_perd_id.type,
                            'code': category.alternative_account_ajust_perd_id.code,
                            'name': category.alternative_account_ajust_perd_id.name,
                            'level': category.alternative_account_ajust_perd_id.level,
                            'debit': category.alternative_account_ajust_perd_id.debit,
                            'credit': category.alternative_account_ajust_perd_id.credit,
                            'balance': category.alternative_account_ajust_perd_id.balance,
                            'parent_id': category.alternative_account_ajust_perd_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)
            if category.account_ajust_sobr_id:
                if category.account_ajust_sobr_id.company_id.id == company_id:
                    res = {
                        'id': category.account_ajust_sobr_id.id,
                        'type': category.account_ajust_sobr_id.type,
                        'code': category.account_ajust_sobr_id.code,
                        'name': category.account_ajust_sobr_id.name,
                        'level': category.account_ajust_sobr_id.level,
                        'debit': category.account_ajust_sobr_id.debit,
                        'credit': category.account_ajust_sobr_id.credit,
                        'balance': category.account_ajust_sobr_id.balance,
                        'parent_id': category.account_ajust_sobr_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)
            if model.search(self.cr,self.uid, [('model','=','account.asset.category'),( 'name','=','alternative_account_ajust_sobr_id')]):
                if category.alternative_account_ajust_sobr_id:
                    if category.account_ajust_sobr_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_ajust_sobr_id.id,
                            'type': category.alternative_account_ajust_sobr_id.type,
                            'code': category.alternative_account_ajust_sobr_id.code,
                            'name': category.alternative_account_ajust_sobr_id.name,
                            'level': category.alternative_account_ajust_sobr_id.level,
                            'debit': category.alternative_account_ajust_sobr_id.debit,
                            'credit': category.alternative_account_ajust_sobr_id.credit,
                            'balance': category.alternative_account_ajust_sobr_id.balance,
                            'parent_id': category.alternative_account_ajust_sobr_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)
            if category.account_donationre_id:
                if category.account_donationre_id.company_id.id == company_id:
                    res = {
                        'id': category.account_donationre_id.id,
                        'type': category.account_donationre_id.type,
                        'code': category.account_donationre_id.code,
                        'name': category.account_donationre_id.name,
                        'level': category.account_donationre_id.level,
                        'debit': category.account_donationre_id.debit,
                        'credit': category.account_donationre_id.credit,
                        'balance': category.account_donationre_id.balance,
                        'parent_id': category.account_donationre_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)
            if model.search(self.cr,self.uid, [('model', '=', 'account.asset.category'),( 'name','=', 'alternative_account_donationre_id')]):
                if category.alternative_account_donationre_id:
                    if category.account_donationre_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_donationre_id.id,
                            'type': category.alternative_account_donationre_id.type,
                            'code': category.alternative_account_donationre_id.code,
                            'name': category.alternative_account_donationre_id.name,
                            'level': category.alternative_account_donationre_id.level,
                            'debit': category.alternative_account_donationre_id.debit,
                            'credit': category.alternative_account_donationre_id.credit,
                            'balance': category.alternative_account_donationre_id.balance,
                            'parent_id': category.alternative_account_donationre_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)
            if category.account_donationee_id:
                if category.account_donationee_id.company_id.id == company_id:
                    res = {
                        'id': category.account_donationee_id.id,
                        'type': category.account_donationee_id.type,
                        'code': category.account_donationee_id.code,
                        'name': category.account_donationee_id.name,
                        'level': category.account_donationee_id.level,
                        'debit': category.account_donationee_id.debit,
                        'credit': category.account_donationee_id.credit,
                        'balance': category.account_donationee_id.balance,
                        'parent_id': category.account_donationee_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)
            if model.search(self.cr,self.uid, [('model', '=', 'account.asset.category'),( 'name','=', 'alternative_account_donationee_id')]):
                if category.alternative_account_donationee_id:
                    if category.account_donationee_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_donationee_id.id,
                            'type': category.alternative_account_donationee_id.type,
                            'code': category.alternative_account_donationee_id.code,
                            'name': category.alternative_account_donationee_id.name,
                            'level': category.alternative_account_donationee_id.level,
                            'debit': category.alternative_account_donationee_id.debit,
                            'credit': category.alternative_account_donationee_id.credit,
                            'balance': category.alternative_account_donationee_id.balance,
                            'parent_id': category.alternative_account_donationee_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)
            if category.account_donationrn_id:
                if category.account_donationrn_id.company_id.id == company_id:
                    res = {
                        'id': category.account_donationrn_id.id,
                        'type': category.account_donationrn_id.type,
                        'code': category.account_donationrn_id.code,
                        'name': category.account_donationrn_id.name,
                        'level': category.account_donationrn_id.level,
                        'debit': category.account_donationrn_id.debit,
                        'credit': category.account_donationrn_id.credit,
                        'balance': category.account_donationrn_id.balance,
                        'parent_id': category.account_donationrn_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)
            if model.search(self.cr,self.uid, [('model', '=', 'account.asset.category'),( 'name','=', 'alternative_account_donationrn_id')]):
                if category.alternative_account_donationrn_id:
                    if category.account_donationee_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_donationrn_id.id,
                            'type': category.alternative_account_donationrn_id.type,
                            'code': category.alternative_account_donationrn_id.code,
                            'name': category.alternative_account_donationrn_id.name,
                            'level': category.alternative_account_donationrn_id.level,
                            'debit': category.alternative_account_donationrn_id.debit,
                            'credit': category.alternative_account_donationrn_id.credit,
                            'balance': category.alternative_account_donationrn_id.balance,
                            'parent_id': category.alternative_account_donationrn_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)
            if category.account_donationen_id:
                if category.account_donationen_id.company_id.id == company_id:
                    res = {
                        'id': category.account_donationen_id.id,
                        'type': category.account_donationen_id.type,
                        'code': category.account_donationen_id.code,
                        'name': category.account_donationen_id.name,
                        'level': category.account_donationen_id.level,
                        'debit': category.account_donationen_id.debit,
                        'credit': category.account_donationen_id.credit,
                        'balance': category.account_donationen_id.balance,
                        'parent_id': category.account_donationen_id.parent_id,
                        'bal_type': '',
                        }
                    if arr.count(res) == 0:
                        arr.append(res)
            if model.search(self.cr,self.uid, [('model', '=', 'account.asset.category'),( 'name','=', 'alternative_account_donationen_id')]):
                if category.alternative_account_donationen_id:
                    if category.account_donationen_id.company_id.id == company_id:
                        res = {
                            'id': category.alternative_account_donationen_id.id,
                            'type': category.alternative_account_donationen_id.type,
                            'code': category.alternative_account_donationen_id.code,
                            'name': category.alternative_account_donationen_id.name,
                            'level': category.alternative_account_donationen_id.level,
                            'debit': category.alternative_account_donationen_id.debit,
                            'credit': category.alternative_account_donationen_id.credit,
                            'balance': category.alternative_account_donationen_id.balance,
                            'parent_id': category.alternative_account_donationen_id.parent_id,
                            'bal_type': '',
                            }
                        if arr.count(res) == 0:
                            arr.append(res)
        for ar in arr:
            path = []
            find_path(ar,path)
            for it in path:
                if result.count(it) == 0:
                    result.append(it)
        return  result

report_sxw.report_sxw('report.account_balances_subaccount', 'df_asset.general.reports',
                      'addons/df_asset_reports/report/df_account_balances_subaccount_report.rml', parser=df_account_balances_subaccount_report,
                      header=False)




