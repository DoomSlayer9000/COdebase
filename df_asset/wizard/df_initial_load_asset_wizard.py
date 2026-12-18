# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import osv, fields
from tools.translate import _

class df_initial_load_asset(osv.osv):
    _name = 'df.initial.load.asset'
    _description = "Assets Initial Loading"
    _rec_name = 'id'

    def _get_default_close_ok(self, cr, uid, context=None):
        company_obj = self.pool.get('res.company')
        company_id = company_obj._company_default_get(cr,uid,'res.users',context=context)
        company = company_obj.browse(cr,uid,company_id)

        return company.asset_opening_done

    _columns = {
        'account_asset_asset_ids': fields.one2many('account.asset.asset', 'initial_load_id', 'Asset'),
        #'asset_module_ids': fields.one2many('df.asset.module', 'initial_load_id', 'Asset Module'),
        'company_id':fields.many2one('res.company',
                                       'Company',
                                       required=True),
        'asset_opening_done':fields.boolean('Close Asset Initial Loading')
        #'account_asset_asset_ids': fields.many2many('account.asset.asset',
        #                               'df_asset_initial_relation',
        #                               'initial_load_id', 'account_asset_asset_id','Assets')
        #'account_asset_asset_ids':
        #            fields.related('initial_load_id', 'account_asset_asset_ids',
        #                           type='one2many', relation="account.asset.asset",
        #                           string='Assets'),
        #'account_asset_asset_ids': fields.dummy(string='Assets',
        #                            relation='df.reading.history',
        #                            type='one2many', readonly=True)
    }
    _defaults = {
        'company_id': lambda self, cr, uid, c: self.pool.get('res.company').\
                        _company_default_get(cr,uid,'res.users',context=c),
        'asset_opening_done': _get_default_close_ok,
    }
    def onchange_company_id(self,cr,uid,ids,company_id):
        res = {'value':{'company_id':company_id,
                        }}

        if company_id:
            company=self.pool.get('res.company').browse(cr,uid,company_id)

            res = {'value': {
                        'company_id': company_id,
                        'asset_opening_done': company.asset_opening_done
                        }}

        return res
    def onchange_account_asset_asset_ids(self, cr, uid, ids, account_asset_asset_ids,context=None):
        res = {'value': {}}
        code = []
        if account_asset_asset_ids:
            for account_asset_asset_id in account_asset_asset_ids:
                if account_asset_asset_id[2]:
                    if account_asset_asset_id[2].get('asset_module_id',False):
                        is_code = False
                        for cod in code:
                            if account_asset_asset_id[2].get('code', False) in cod and cod[1] == False \
                                and account_asset_asset_id[2].get('category_id', False) == cod[2]:
                                raise osv.except_osv(_("Error!"),_("The stock number already exists because the code " + account_asset_asset_id[2]['code'] + 'this repeated in the category.'))
                            elif account_asset_asset_id[2].get('code', False) in cod:
                                is_code = True
                        if not is_code:
                            code.append([account_asset_asset_id[2].get('code',False),True,account_asset_asset_id[2].get('category_id',False)])
                    else:
                        is_code = False
                        for cod in code:
                            if account_asset_asset_id[2].get('code',False) in cod and account_asset_asset_id[2].get('category_id',False) == cod[2]:
                                raise osv.except_osv(_("Error!"),_("The stock number already exists because the code " + account_asset_asset_id[2]['code'] + ' this repeated in the category'))
                        if not is_code:
                            code.append([account_asset_asset_id[2].get('code', False), False, account_asset_asset_id[2].get('category_id',False)])
        return res

    def _check_account_asset_asset_ids(self, cr, uid, ids, account_asset_asset_ids,context=None):
        account_asset_asset_obj = self.pool.get('account.asset.asset')
        asset_module_ids = []
        self.onchange_account_asset_asset_ids(cr, uid, ids, account_asset_asset_ids)
        for account_asset_asset_id in account_asset_asset_ids:
            if account_asset_asset_id[2]:
                if account_asset_asset_id[2].get('asset_module_id', False):
                    if account_asset_asset_id[2].get('asset_module_id', False) not in asset_module_ids:
                        account_asset_asset_id[2]['bigger_permanence'] = True
                        asset_module_ids.append(account_asset_asset_id[2].get('asset_module_id',False))
        return account_asset_asset_ids

    def create(self, cr, uid, vals, context=None):
        account_asset_asset_ids = self._check_account_asset_asset_ids(cr, uid,None,vals['account_asset_asset_ids'],context)
        vals['account_asset_asset_ids'] = account_asset_asset_ids
        asset_id = super(df_initial_load_asset, self).create(cr, uid, vals, context)
        return asset_id

    def create_account_asset_asset(self, cr, uid, ids, context=None):
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        account_asset_asset_obj = self.pool.get('account.asset.asset')
        df_asset_module_obj = self.pool.get('df.asset.module')
        if context is None:
            context = {}
        data = self.read(cr, uid, ids, [], context=context)
        result = mod_obj.get_object_reference(cr, uid, 'df_asset', 'df_action_account_asset_asset_form')
        id = result and result[1] or False
        result = act_obj.read(cr, uid, [id], context=context)[0]
        if data[0]['account_asset_asset_ids']:
            asset_module_ids = []
            ##purchase_values = []
            ##value_amount_depreciations = []
            #depreciation_taxs = []
            #depreciation_dates = []
            #bigger_permanence_assets = []
            initial_load_ids = []
            for account_asset_asset in account_asset_asset_obj.browse(cr, uid, data[0]['account_asset_asset_ids'],
                                                                      context=context):
                if not account_asset_asset.category_id.account_asset_id or \
                        not account_asset_asset.category_id.account_depreciation_id:
                    raise osv.except_osv(_("Error!"),_("The asset must configured your asset account and depreciation account.") )
                if account_asset_asset.asset_module_id:
                    if account_asset_asset.asset_module_id.id not in asset_module_ids:
                        asset_module_ids.append(account_asset_asset.asset_module_id.id)
            #            #purchase_value = account_asset_asset.asset_module_id.purchase_value
            #            #value_amount_depreciation = account_asset_asset.asset_module_id.value_amount_depreciation
            #            #if account_asset_asset.purchase_value:
            #            #    purchase_value += account_asset_asset.purchase_value
            #            #purchase_values.append(purchase_value)
            #            #if account_asset_asset.value_amount_depreciation:
            #            #    value_amount_depreciation += account_asset_asset.value_amount_depreciation
            #            #value_amount_depreciations.append(value_amount_depreciation)
            #            depreciation_tax = False
            #            depreciation_date = False
            #            bigger_permanence_asset = False
            #            if account_asset_asset.bigger_permanence:
            #                depreciation_tax = account_asset_asset.depreciation_tax
            #                depreciation_date = account_asset_asset.depreciation_date
            #                bigger_permanence_asset = account_asset_asset.id
            #            depreciation_taxs.append(depreciation_tax)
            #            depreciation_dates.append(depreciation_date)
            #            bigger_permanence_assets.append(bigger_permanence_asset)
                        initial_load_ids.append(account_asset_asset.initial_load_id.id)
            #        else:
            #            i = 0
            #            while i < len(asset_module_ids):
            #                if asset_module_ids[i] == account_asset_asset.asset_module_id.id:
            #                    purchase_values[i] = purchase_values[i] + account_asset_asset.purchase_value
            #                    value_amount_depreciations[i] = value_amount_depreciations[i] + account_asset_asset.value_amount_depreciation
            #                    if account_asset_asset.bigger_permanence:
            #                        depreciation_taxs[i] = account_asset_asset.depreciation_tax
            #                        depreciation_dates[i] = account_asset_asset.depreciation_date
            #                        bigger_permanence_assets[i] = account_asset_asset.bigger_permanence_assets
            #                i+=1
            #
            #        #else:
            #        #    df_asset_module_obj.write(cr, uid, account_asset_asset.asset_module_id.id,{'purchase_value':purchase_value,
            #        #    'value_amount_depreciation':value_amount_depreciation},context)
            #    if account_asset_asset.value_amount_depreciation:
            #        account_asset_asset_obj.compute_depreciation_board(cr, uid, [account_asset_asset.id],
            #        account_asset_asset.purchase_value - account_asset_asset.value_amount_depreciation, context=context)
            i = 0
            while i < len(asset_module_ids):
                df_asset_module_obj.write(cr, uid, asset_module_ids[i],{'initial_load_id': initial_load_ids[i]}, context)
                i+=1
            #    account_asset_asset_obj.write(cr, uid, account_asset_asset.id,  {'state': 'open'}, context)
        return result
df_initial_load_asset
