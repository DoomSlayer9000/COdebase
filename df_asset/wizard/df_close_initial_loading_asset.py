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
import decimal_precision as dp
import time
from datetime import datetime

class df_close_initial_loading_asset(osv.osv_memory):
    _name = 'df.close.initial.loading.asset'
    _description = 'Close Asset Initial Loading'


    _columns = {
       'company_id':fields.many2one('res.company',
                                       'Company',
                                       required=True),
       'finish_initial_loading': fields.boolean('Finish Initial Loading')
    }
    _defaults = {
        'company_id': lambda self, cr, uid, c: self.pool.get('res.company').\
                        _company_default_get(cr, uid, 'res.users', context=c)
    }

    def onchange_company_id(self, cr, uid, ids, company_id):
        res = {'value': {'company_id': company_id,
                        'finish_initial_loading':False
                        }}

        if company_id:
            company=self.pool.get('res.company').browse(cr, uid, company_id)

            res = {'value':{
                        'company_id':company_id,
                        'finish_initial_loading': not company.asset_opening_done
                        }}

        return res

	#def round(self,number,digits=0):
	#	x=pow(10,digits)
	#	return round(number*x)/x

    def next(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        mount_precision = dp.get_precision('Account')(cr)[1]
        wizard=self.browse(cr, uid, ids[0])

        company=wizard.company_id

        #----------------------------------------------
        # comprobar el cuadre de las cuentas de
        # inventario con la contabilidad
        #----------------------------------------------
        asset_obj = self.pool.get('account.asset.asset')
        asset_ids = asset_obj.search(cr, uid, [('company_id', '=', company.id), ('state', '=', 'draft'), ('initial_load_id', '!=', False)])
        if asset_ids:
            assets = asset_obj.browse(cr, uid, asset_ids)
            account_balance={}
            line_ids=[]
            transitory_account = []
            asset_account_list = []
            for asset in assets:
                asset_account = asset.category_id.account_asset_id.id
                asset_depreciation_account = asset.category_id.account_depreciation_id.id
                asset_transitory_account = asset.category_id.account_transitory_id.id
                if not asset_account:
                    raise osv.except_osv(_("Error!"), _("Asset '%s' has no asset account configure. Define an asset account for its category.") %asset.name)
                elif not asset_depreciation_account:
                    raise osv.except_osv(_("Error!"), _("Asset '%s' has no depreciation account configure. Define an depreciation account for its category.") %asset.name)
                elif not asset_transitory_account:
                    raise osv.except_osv(_("Error!"), _("Asset '%s' has no transitory account configure. Define an transitory account for its category.") %asset.name)
                else:
                    if account_balance.has_key(asset_account):
                        account_balance[asset_account] = account_balance[asset_account] + asset.purchase_value
                    else:
                        account_balance[asset_account] = asset.purchase_value
                        asset_account_list.append(asset_account)
                    if asset.value_amount_depreciation > 0:
                        if account_balance.has_key(asset_depreciation_account):
                            account_balance[asset_depreciation_account] = account_balance[asset_depreciation_account] + asset.value_amount_depreciation
                        else:
                            account_balance[asset_depreciation_account] = asset.value_amount_depreciation
                    if account_balance.has_key(asset_transitory_account):
                        account_balance[asset_transitory_account] = account_balance[asset_transitory_account] + (asset.purchase_value - asset.value_amount_depreciation)
                    else:
                        account_balance[asset_transitory_account] = asset.purchase_value - asset.value_amount_depreciation
                        transitory_account.append(asset_transitory_account)
            for account_id,amount in account_balance.items():
                account=self.pool.get('account.account').browse(cr,uid,account_id)
                # if amount != abs(account.balance):
                if account_id not in transitory_account:
                    line_ids.append({'account_id': account.id,'asset_balance': round(amount, mount_precision), 'account_balance': abs(account.balance), 'is_visible': True, 'is_debit': False})
                elif account_id not in asset_account_list:
                    line_ids.append({'account_id': account.id,'asset_balance': round(amount, mount_precision), 'account_balance': abs(account.balance), 'is_visible': False, 'is_debit': True})
                else:
                    line_ids.append({'account_id': account.id,'asset_balance': round(amount, mount_precision), 'account_balance': abs(account.balance), 'is_visible': False, 'is_debit': False})
            if line_ids:
                data_obj = self.pool.get('ir.model.data')
                id2 = data_obj._get_id(cr, uid, 'df_asset', 'df_asset_balance_differences_form_view')
                if id2:
                    id2 = data_obj.browse(cr, uid, id2, context=context).res_id

                return {
                        'view_type': 'form',
                        'view_mode': 'form',
                        'res_model': 'df.asset.balance.differences',
                        'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'), (False, 'graph')],
                        'type': 'ir.actions.act_window',
                        'target': 'new',
                        'context': {'line_ids': line_ids}
                   }
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_asset', 'df_asset_close_initial_loading_confirm_form_view')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id

        return {
                    'view_type': 'form',
                    'view_mode': 'form',
                    'res_model': 'df.asset.close.initial.loading.confirm',
                    'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'), (False, 'graph')],
                    'type': 'ir.actions.act_window',
                    'target': 'new',
                    'context': {'company_id': company.id,'close_ok':True}
               }

df_close_initial_loading_asset()

class df_asset_balance_differences_line(osv.osv):
    _name = 'df.asset.balance.differences.line'
    _description = 'Line of Asset Balance Differences'

    def round(self,number,digits=0):
        x=pow(10,digits)
        return round(number*x)/x

    def _difference_calc(self,cr, uid, ids, name, arg, context):
        lines=self.browse(cr,uid,ids)
        res={}
        precision=dp.get_precision('Account')(cr)[1]

        for line in lines:
            res[line.id]=line.account_balance-line.asset_balance

        return res

    _columns = {
       'wizard_id':fields.many2one('df.asset.balance.differences', 'Wizard', required=False),
       'wizard_transitory_id':fields.many2one('df.asset.balance.differences', 'Wizard', required=False),
       'account_id': fields.many2one('account.account', 'Account', required=True),
       'asset_balance': fields.float('Asset balance',digits_compute=dp.get_precision('Account')),
       'account_balance': fields.float('Account balance',digits_compute=dp.get_precision('Account')),
       'is_visible': fields.boolean('Is visible'),
       'is_debit': fields.boolean('Is debit')
       # 'difference': fields.function(_difference_calc,
        # 				 type='float',
        # 				 string="Difference",
        # 				 method=True,
        # 				 store=False,
        # 				 multi=False,
        # 				 arg=None,
        # 				 fnct_inv=None,
        # 				 fnct_inv_arg=None,
        # 				 fnct_search=None,
        # 				 obj=None),
    }
df_asset_balance_differences_line()

class df_asset_balance_differences(osv.osv):
    _name = 'df.asset.balance.differences'
    _description = 'Find Asset balance Differences'

    def _get_lines(self, cr, uid, context=None):
        line_obj = self.pool.get('df.asset.balance.differences.line')
        ctx_key = 'line_ids' if context.get('line_ids') is not None else 'active_ids'
        ids=[]
        for line in context.get(ctx_key,[]):
            if line['is_visible']:
                id = line_obj.create(cr,uid,line,context)
                ids.append([4,id,False])
        return ids

    def _get_transitory_line(self, cr, uid, context=None):
        line_obj = self.pool.get('df.asset.balance.differences.line')
        ctx_key = 'line_ids' if context.get('line_ids') is not None else 'active_ids'
        ids=[]
        for line in context.get(ctx_key,[]):
            if not line['is_visible']:
                id = line_obj.create(cr,uid,line,context)
                ids.append([4,id,False])
        return ids

    def _get_default_case(self, cr, uid, context=None):
        # account_asset_asset_obj = self.pool.get('account.asset.asset')
        # account_asset_category_obj = self.pool.get('account.asset.category')
        ctx_key = 'line_ids' if context.get('line_ids') is not None else 'active_ids'
        ids=[]
        for line in context.get(ctx_key,[]):
            if abs(line['account_balance']) > 0 and line['is_visible']:
                return 1
        return 0

    _columns = {
       'company_id':fields.many2one('res.company',
                                       'Company',
                                       required=True),
       'line_ids': fields.one2many('df.asset.balance.differences.line','wizard_id','Lines'),
       'line_transitory_ids': fields.one2many('df.asset.balance.differences.line','wizard_transitory_id','Lines'),
       'case':fields.integer('Case', size=1),
    }
    _defaults = {
        'company_id': lambda self, cr, uid, c: self.pool.get('res.company').\
                        _company_default_get(cr,uid,'res.users',context=c),
        'line_ids':_get_lines,
        'line_transitory_ids':_get_transitory_line,
        'case':_get_default_case
    }

    #def round(self,number,digits=0):
    #	x=pow(10,digits)
    #	return round(number*x)/x

    def next(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        wizard=self.browse(cr,uid,ids[0])
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_asset', 'df_asset_close_initial_loading_confirm_form_view')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id


        return {
                    'view_type': 'form',
                    'view_mode': 'form',
                    'res_model': 'df.asset.close.initial.loading.confirm',
                    'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'), (False, 'graph')],
                    'type': 'ir.actions.act_window',
                    'target': 'new',
                    'context': {'company_id': wizard.company_id.id,'close_ok':True}}

df_asset_balance_differences()

class df_asset_close_initial_loading_confirm(osv.osv_memory):
    _name = 'df.asset.close.initial.loading.confirm'
    _description = 'Close asset Initial Loading Confirm'

    _columns = {
       'company_id':fields.many2one('res.company',
                                       'Company',
                                       required=True),
       'close_ok': fields.boolean('Can Close?'),
       'insurance': fields.boolean('Confirmation'),
    }

    def _get_default_company(self, cr, uid, context=None):
        return context.get('company_id',False)

    def _get_default_close_ok(self, cr, uid, context=None):
        return context.get('close_ok',False)

    _defaults = {
        'company_id': _get_default_company,
        'close_ok': _get_default_close_ok,
        'insurance': False,
    }
    
    def history_asset(self,cr,uid, assets, asset_modules, context=None):
        history_obj = self.pool.get('account.asset.history')
        year_depreciation_tax = 0
        amount_depreciation_month = 0
        amount_depreciation_accum = 0

        for asset in assets:
            seq = self.pool.get('ir.sequence').get(cr, uid, 'asset_initial_load_sequence')
            asset_module_id = False
            if not asset.asset_module_id:
                history_vals = {
                    'asset_id': asset.id,
                    'company_id': asset.company_id.id,
                    'name': _('Initial Load'),
                    'asset_or_module': asset.category_id.name + '/' + asset.name + '-' + asset.code,
                    'method_time': asset.method_time,
                    'method_number': asset.method_number,
                    'method_period': asset.method_period,
                    'method_end': asset.method_end,
                    'user_id': uid,
                    'date': time.strftime('%Y-%m-%d'),
                    'initial_value': asset.purchase_value,
                    'input_value': asset.purchase_value,
                    'output_value': 0.0,
                    'now_value': asset.purchase_value - asset.value_amount_depreciation,
    #                'year_depreciation_tax': asset.depreciation_tax,
    #                'amount_depreciation_month': amount_depreciation_month,
    #                'amount_depreciation_accum': asset.value_amount_depreciation,
                    'inventory_number': asset.inventory_number,
    #                'move_id': asset_move.id,
    #                'asset_move_category_id': asset_move.asset_move_category_id.id,
                    'operation_name': _('Initial Load'),
                    'asset_module_id': asset_module_id,
                    'emission_number': seq
                    #'date': time.strftime('%Y-%m-%d'),
                }
                history_obj.create(cr, uid, history_vals, context)
        for asset_module in asset_modules:
            seq = self.pool.get('ir.sequence').get(cr, uid, 'asset_initial_load_sequence')
            history_vals = {
                'asset_module_id': asset_module.id,
                'company_id': asset_module.company_id.id,
                'name': _('Initial Load'),
                'asset_or_module': asset_module.category_id.name + '/' + asset_module.name + '-' + asset_module.code,
                'method_time': asset_module.method_time,
                'method_number': asset_module.method_number,
                'method_period': asset_module.method_period,
                'method_end': asset_module.method_end,
                'user_id': uid,
                'date': time.strftime('%Y-%m-%d'),
                'initial_value': asset_module.purchase_value,
                'input_value': asset_module.purchase_value,
                'output_value': 0.0,
                'now_value': asset_module.purchase_value - asset_module.value_amount_depreciation,
                'inventory_number': asset_module.inventory_number,
                'operation_name': _('Initial Load'),
                'emission_number': seq
                #'date': time.strftime('%Y-%m-%d'),
            }
            history_obj.create(cr, uid, history_vals, context)

    def initial_load_create_move(self, cr, uid, context=None):
        mount_precision = dp.get_precision('Account')(cr)[1]
        asset_category_obj = self.pool.get('account.asset.category')
        asset_obj = self.pool.get('account.asset.asset')
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        asset_category_ids = asset_category_obj.search(cr, uid, [])
        period_dep_initial_ids = period_obj.search(cr, uid, [('initial','=',True),('state','=','draft')], context=context)
        period_dep_ids = period_obj.find(cr, uid, datetime.now().strftime('%Y-%m-%d'), context=context)
        if period_dep_initial_ids:
            periods = period_obj.browse(cr, uid, period_dep_initial_ids, context=context)
            date = periods[0].date_start
        else:
            periods = period_obj.browse(cr, uid, period_dep_ids, context=context)
            date = datetime.now().strftime('%Y-%m-%d')
        #periods = period_obj.browse(cr, uid, period_dep_ids, context=context)
        for asset_category in asset_category_obj.browse(cr, uid, asset_category_ids):
            sign = asset_category.journal_id.type = 'purchase' and 1 or -1
            asset_ids = asset_obj.search(cr, uid, [('company_id', '=', asset_category.company_id.id),('state','=','open'),('initial_load_id','!=',False),('category_id','=',asset_category.id)])
            if asset_ids:
                purchase_value = 0.0
                value_amount_depreciation = 0.0
                company_currency = asset_category.company_id.currency_id.id
                partner_id = False
                current_currency = False
                for asset in asset_obj.browse(cr,uid,asset_ids):
                    purchase_value += asset.purchase_value
                    value_amount_depreciation += asset.value_amount_depreciation
                    if not partner_id:
                        partner_id = asset.partner_id.id
                    if not current_currency:
                        current_currency = asset.currency_id.id
                move_vals = {
                        'name': _("Initial loading assets"),
                        'date': date,
                        'ref': asset_category.code,
                        'narration': _('Initial loading of the asset category: ') + asset_category.name ,
                        'period_id': periods and periods[0].id or False,
                        'journal_id': asset_category.journal_id.id,
                        'module': 'df_asset',
                }
                move_id = move_obj.create(cr, uid, move_vals, context=context)
                move_line_obj.create(cr, uid, {
                    'name': "Opening initial assets",
                    'ref': asset_category.code,
                    'move_id': move_id,
                    'account_id': asset_category.account_asset_id.id,
                    'debit': round(purchase_value,mount_precision),
                    'credit': 0.0,
                    'period_id': periods and periods[0].id or False,
                    'journal_id': asset_category.journal_id.id,
                    'partner_id': partner_id,
                    'currency_id': company_currency <> current_currency and current_currency or False,
                    'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                    'date': date,
                    #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                    #'asset_id': move.account_asset_asset_id.id
                }, context=context)
                if value_amount_depreciation > 0:
                    move_line_obj.create(cr, uid, {
                        'name': "Opening initial assets",
                        'ref': asset_category.code,
                        'move_id': move_id,
                        'account_id': asset_category.account_depreciation_id.id,
                        'debit': 0.0,
                        'credit': round(value_amount_depreciation,mount_precision),
                        'period_id': periods and periods[0].id or False,
                        'journal_id': asset_category.journal_id.id,
                        'partner_id': partner_id,
                        'currency_id': company_currency <> current_currency and current_currency or False,
                        'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                        'date': date,
                        #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                        #'asset_id': move.account_asset_asset_id.id
                    }, context=context)
                if purchase_value - value_amount_depreciation > 0:
                    move_line_obj.create(cr, uid, {
                        'name': "Opening initial assets",
                        'ref': asset_category.code,
                        'move_id': move_id,
                        'account_id': asset_category.account_transitory_id.id,
                        'debit': 0.0,
                        'credit': round(purchase_value - value_amount_depreciation,mount_precision),
                        'period_id': periods and periods[0].id or False,
                        'journal_id': asset_category.journal_id.id,
                        'partner_id': asset_category.asset_ids[0].partner_id.id,
                        'currency_id': company_currency <> current_currency and current_currency or False,
                        'amount_currency': company_currency <> current_currency and - sign * 100 or 0.0,
                        'date': date,
                        #'analytic_account_id': move.account_asset_asset_id.category_id.account_analytic_id.id
                        #'asset_id': move.account_asset_asset_id.id
                    }, context=context)


    def confirm(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        wizard=self.browse(cr, uid, ids[0])
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        month_depreciation_entries_obj = self.pool.get('df.monthly.depreciation.entries')
        if wizard.insurance:
            company=wizard.company_id
            date = time.strftime('%Y-%m-%d %H:%M:%S')
            asset_obj = self.pool.get('account.asset.asset')
            asset_module_obj = self.pool.get('df.asset.module')
            asset_ids = asset_obj.search(cr,uid,[('company_id','=',company.id),('state','=','draft'),('initial_load_id','!=',False)])
            asset_module_ids = asset_module_obj.search(cr, uid, [('company_id','=',company.id),('state','=','draft'),('initial_load_id','!=',False)])
            if asset_module_ids:
                for asset_module in asset_module_obj.browse(cr,uid,asset_module_ids):
                    if len(asset_module.account_asset_asset_ids) <= 1:
                        raise osv.except_osv(_('Warning !'), _('The modules must be composed of more than one asset. Check the modules of its initial charge.'))
            if asset_ids:
                assets = asset_obj.browse(cr, uid, asset_ids)
                asset_module_ids = []
                for asset in assets:
                    # asset_obj.write(cr, uid, asset.id,  {'state': 'open'}, context)
                    asset_obj.validate(cr, uid, [asset.id], context=context)
                    if asset.asset_module_id:
                        asset_module_obj.validate_module_asset_confirm(cr, uid, asset.asset_module_id.id, asset.id, time.strftime('%Y-%m-%d'), context)
                    else:
                        asset_obj.compute_depreciation_board(cr, uid, [asset.id],
                            asset.purchase_value - asset.value_amount_depreciation, context=context)
                        #asset_module_ids.append(asset.asset_module_id.id )
                #asset_modules = asset_module_obj.browse(cr,uid,asset_module_ids)
                #for asset_module in asset_modules:
                #    asset_module_obj.write(cr, uid, asset_module.id,  {'state': 'open'}, context)
                #    for asset in asset_module.account_asset_asset_ids:
                #        asset_obj.compute_depreciation_board(cr, uid, [asset.id],
                #        asset.purchase_value - asset.value_amount_depreciation, context=context)
                #        asset_obj.validate(cr, uid, [asset.id], context=context)
                #    asset_module_obj.compute_depreciation_board(cr, uid, [asset_module.id],
                #        asset_module.purchase_value - asset_module.value_amount_depreciation, context=context)

            self.pool.get('res.company').write(cr, uid, [company.id],
                            {
                                'asset_opening_done': True,
                                'asset_opening_date': date,
                            })
            #asset_ids = asset_obj.search(cr, uid, [('initial_load_id','!=',False)], context=context)
            self.history_asset(cr, uid, asset_obj.browse(cr, uid, asset_ids, context=context),
                               asset_module_obj.browse(cr,uid,asset_module_ids), context)
            if asset_ids:
                for asset in assets:
                    if not asset.asset_module_id:
                        month_depreciation_entries_obj.create(cr, uid, {'asset_id': asset.id, 'date_high': time.strftime('%Y-%m-%d')}, context)
                    # else:
                    #     month_depreciation_entries_obj.create(cr, uid, {'asset_module_id':asset.asset_module_id.id,'date_high': asset.asset_module_id.date_high}, context)
            self.initial_load_create_move(cr, uid,context)

        result = mod_obj.get_object_reference(cr, uid, 'account_asset', 'action_account_asset_asset_form')
        id = result and result[1] or False
        result = act_obj.read(cr, uid, [id], context=context)[0]
        return result

df_asset_close_initial_loading_confirm()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
