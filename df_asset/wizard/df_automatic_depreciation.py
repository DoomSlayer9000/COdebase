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
import netsvc

class df_automatic_depreciation_asset(osv.osv_memory):
    _name = 'df.automatic.depreciation.asset'
    _description = 'Automatic Asset Depreciation'


    _columns = {
       'company_id':fields.many2one('res.company',
                                       'Company',
                                       required=True),
    }
    _defaults = {
        'company_id': lambda self, cr, uid, c: self.pool.get('res.company').\
                        _company_default_get(cr, uid, 'res.users', context=c)
    }

    def onchange_company_id(self, cr, uid, ids, company_id):
        res = {'value': {'company_id': company_id,
                        }}

        if company_id:
            company=self.pool.get('res.company').browse(cr, uid, company_id)

        res = {'value': {'company_id': company_id,
                        }}

        return res

	#def round(self,number,digits=0):
	#	x=pow(10,digits)
	#	return round(number*x)/x
    def period_close(self, cr, uid, ids, context=None):
        period_obj = self.pool.get('account.period')
        now_date = time.strftime('%Y-%m-%d %H:%M:%S')
        period_ids = period_obj.find(cr, uid, now_date, context=context)
        if period_ids:
            for period_obj in period_obj.browse(cr, uid, period_ids, context):
                if not period_obj.special:
                    if period_obj.state == 'draft':
                        return True
        return False
    def next(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        wizard=self.browse(cr,uid,ids[0])

        company=wizard.company_id

        #----------------------------------------------
        # comprobar el cuadre de las cuentas de
        # inventario con la contabilidad
        #----------------------------------------------
        asset_obj = self.pool.get('account.asset.asset')
        asset_module_obj = self.pool.get('df.asset.module')
        asset_depreciation_line_obj = self.pool.get('account.asset.depreciation.line')
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_asset', 'df_asset_depreciation_error_form_view')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id
        message = 1
        result_context = {}
        asset_ids = asset_obj.search(cr, uid, [('company_id', '=', company.id), ('state', 'in', ['open', 'idler']),('asset_module_id','=',False)])
        asset_module_ids = asset_module_obj.search(cr, uid, [('company_id', '=', company.id), ('state', 'in', ['open', 'idler'])])
        if asset_ids or asset_module_ids:
            period_close = self.period_close(cr, uid, ids, context)
            if not period_close:
                raise osv.except_osv(_('Warning !'),
                                 _('You can not create move of depreciation in period close.'))
            depreciation_line_ids = []
            depreciation_line_error_ids = []
            now_date = datetime.now()
            initial_date = datetime(now_date.year, now_date.month, 1)
            if asset_ids:
                assets = asset_obj.browse(cr, uid, asset_ids)
                for asset in assets:
                    is_depreciation = False
                    depreciation_line_id = -1
                    for depreciation in asset.depreciation_line_ids:
                        if datetime.strptime(depreciation.depreciation_date, '%Y-%m-%d') == initial_date and depreciation.state == 'draft':
                            is_depreciation = True
                            depreciation_line_id = depreciation.id
                    if is_depreciation:
                        before_period_posted = asset_depreciation_line_obj.before_period_posted(cr, uid, [depreciation_line_id], context=context)
                        if not before_period_posted:
                            depreciation_line_ids.append(depreciation_line_id)
                        elif before_period_posted:
                            depreciation_line_error_ids.append(depreciation_line_id)
            if asset_module_ids:
                asset_modules = asset_module_obj.browse(cr, uid, asset_module_ids)
                for asset_module in asset_modules:
                    is_depreciation = False
                    depreciation_line_id = -1
                    for depreciation in asset_module.depreciation_line_ids:
                        if datetime.strptime(depreciation.depreciation_date, '%Y-%m-%d') == initial_date and depreciation.state == 'draft':
                            is_depreciation = True
                            depreciation_line_id = depreciation.id
                    if is_depreciation:
                        before_period_posted = asset_depreciation_line_obj.before_period_posted(cr, uid, [depreciation_line_id], context=context)
                        if not before_period_posted:
                            depreciation_line_ids.append(depreciation_line_id)
                        elif before_period_posted:
                            depreciation_line_error_ids.append(depreciation_line_id)
            if depreciation_line_ids:
                #asset_depreciation_line_obj.create_move(cr, uid, depreciation_line_ids, context)
                for depreciation_line_id in depreciation_line_ids:
                    wf_service = netsvc.LocalService("workflow")
                    wf_service.trg_validate(uid, 'account.asset.depreciation.line',
                    depreciation_line_id, 'move_ready', cr)
            if depreciation_line_error_ids:

                return {
                        'view_type': 'form',
                        'view_mode': 'form',
                        'res_model': 'df.asset.depreciation.error',
                        'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'), (False, 'graph')],
                        'type': 'ir.actions.act_window',
                        'target': 'new',
                        'context': {'depreciation_line_error_ids': depreciation_line_error_ids}
                   }
            elif not depreciation_line_ids:
                message = 1

            else:
                message = 2

                #self.pool.get("df.contract").message_append(cr, uid, assets, message )
        #result = mod_obj.get_object_reference(cr, uid, 'account_asset', 'action_account_asset_asset_form')
        #id = result and result[1] or False
        #result = act_obj.read(cr, uid, [id], context=context)[0]
        #result_context.update({'message': message})
        #result['context'] = result_context
        ##asset_obj.log(cr, uid, asset_ids[0], message, context=context)

        return {
                        'view_type': 'form',
                        'view_mode': 'form',
                        'res_model': 'df.asset.depreciation.error',
                        'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'), (False, 'graph')],
                        'type': 'ir.actions.act_window',
                        'target': 'new',
                        'context': {'message': message}
                   }
        return result

df_automatic_depreciation_asset()



class df_asset_depreciation_error(osv.osv):
    _name = 'df.asset.depreciation.error'
    _description = 'The Depreciation line with error'
    _rec_name = 'id'

    def _get_lines_depreciation(self, cr, uid, context=None):
        ids=[]
        if context.get('depreciation_line_error_ids', False):
            ctx_key = 'depreciation_line_error_ids' if context.get('depreciation_line_error_ids', False) else []
            for line in context.get(ctx_key, []):
                ids.append(line)
        return ids

    _columns = {
       'company_id':fields.many2one('res.company',
                                       'Company',
                                       required=True),
       #'depreciation_line_id': fields.one2many('account.asset.depreciation.line','wizard_id','The Depreciation Lines'),
       'depreciation_line_ids': fields.dummy(string='The Depreciation Lines',
                                    relation='account.asset.depreciation.line',
                                    type='one2many', readonly=True),
       'state': fields.selection([('one', 'One'), ('two', 'Two'), ('three', 'Three')], 'State')

    }
    _defaults = {
        'company_id': lambda self, cr, uid, c: self.pool.get('res.company').\
                        _company_default_get(cr, uid, 'res.users', context=c)
    }
    def default_get(self, cr, uid, fields, context=None):
        res = super(df_asset_depreciation_error, self).default_get(cr, uid,
                                                    fields, context=context)
        depreciation_pool = self.pool.get('account.asset.depreciation.line')
        if context is None:
            context = {}
        if context.get('depreciation_line_error_ids', False):
            depreciation_ids = context.get('depreciation_line_error_ids',[])
            res['depreciation_line_ids'] = depreciation_ids
            res['state'] = 'one'
        elif context.get('message', False):
            if context['message'] == 1:
                res['state'] = 'two'
            elif context['message'] == 2:
                res['state'] = 'three'
        return res

    def go_account_asset_asset(self, cr, uid, ids, context=None):
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        if context is None:
            context = {}
        data = self.read(cr, uid, ids, [], context=context)
        result = mod_obj.get_object_reference(cr, uid, 'account_asset', 'action_account_asset_asset_form')
        id = result and result[1] or False
        result = act_obj.read(cr, uid, [id], context=context)[0]
        return result



df_asset_depreciation_error()

