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
from lxml import etree
from datetime import datetime
from dateutil.relativedelta import relativedelta

class df_asset_module_link(osv.osv):
    _name = 'df.asset.module.link'
    _description = "Link Assets to a Module"
    _rec_name = 'id'

    #def _get_default_close_ok(self, cr, uid, context=None):
    #    company_obj = self.pool.get('res.company')
    #    company_id = company_obj._company_default_get(cr,uid,'res.users',context=context)
    #    company = company_obj.browse(cr,uid,company_id)
    #
    #    return company.asset_opening_done
    # def _get_asset_module_domain_ids(self, cr, uid, context=None):
    #    account_asset_asset_obj = self.pool.get('account.asset.asset')
    #    active_ids = context.get('active_ids', False)
    #    if active_ids:
    #        is_code = self._get_default_case(cr, uid,context)
    #        asset_module_ids = ''
    #        domain = False
    #        if is_code == 0:
    #            account_asset_assets = account_asset_asset_obj.browse(cr, uid, active_ids,context=context)
    #            domain = "('area', '=', "+ str(account_asset_assets[0].area.id) +"),('receiver_name', '=', "+ str(account_asset_assets[0].receiver_name.id) +")"
    #    return domain
    def _get_default_asset(self, cr, uid, context=None):
        #account_asset_asset_obj = self.pool.get('account.asset.asset')
        #category_id = False
        #asset_init_load_list = []
        if context.get('active_ids', False):
            #for account_asset_asset in account_asset_asset_obj.browse(cr, uid, context.get('active_ids', False),
            #                                                          context=context):
            #    if account_asset_asset.state != 'draft':
            #        return False
            #    if account_asset_asset.initial_load_id:
            #        asset_init_load_list.append(account_asset_asset.id)
            #    if account_asset_asset.category_id:
            #        if account_asset_asset.category_id.code not in ('05','07'):
            #            return False
            #    if category_id and category_id != account_asset_asset.category_id.id:
            #        return False
            #    elif not category_id:
            #        category_id = account_asset_asset.category_id.id
            #    if account_asset_asset.asset_module_id:
            #        return False
            #if len(asset_init_load_list) != len(context.get('active_ids', False)) and asset_init_load_list:
            #    return False
            return context.get('active_ids', False)
        return False

    def _get_default_case(self, cr, uid, context=None):
        account_asset_asset_obj = self.pool.get('account.asset.asset')
        account_asset_category_obj = self.pool.get('account.asset.category')
        df_asset_move_obj = self.pool.get('df.asset.move')
        category_id = False
        area_id = False
        receiver_name = False
        asset_init_load_list = []
        state = False
        if context.get('active_ids', False):
            account_asset_category_ids =  account_asset_category_obj.search(cr, uid, [('register_module', '=', True)])
            for account_asset_asset in account_asset_asset_obj.browse(cr, uid, context.get('active_ids', False),
                                                                      context=context):
                #if state and account_asset_asset.state != state:
                #    return 1
                #else:
                #    if account_asset_asset.state != 'draft' and account_asset_asset.state != 'open':
                #        return 1
                #    elif account_asset_asset.state == 'open':
                #        if account_asset_asset.purchase_value != account_asset_asset.value_residual:
                #            return 1
                if account_asset_asset.asset_module_link_id:
                    asset_move = df_asset_move_obj.search(cr, uid, [('is_linking_module', '=', True),('account_asset_asset_id','=',account_asset_asset.id)])
                    if len(asset_move) % 2 > 0:
                        return 3
                if account_asset_asset.state != 'open':
                    return 1
                #if account_asset_asset.initial_load_id:
                #    asset_init_load_list.append(account_asset_asset.id)
                if account_asset_asset.category_id:
                    if account_asset_asset.category_id.id not in account_asset_category_ids:
                        return 2
                #if (category_id and category_id != account_asset_asset.category_id.id) or not account_asset_asset.category_id.id:
                #    return 3
                #elif not category_id:
                #    category_id = account_asset_asset.category_id.id
                #else:
                #    return 3
                if account_asset_asset.asset_module_id:
                    return 4
                if account_asset_asset.area:
                    if not area_id:
                        area_id = account_asset_asset.area.id
                    elif area_id != account_asset_asset.area.id:
                        return 6
                    if not receiver_name:
                        receiver_name = account_asset_asset.receiver_name.id
                    elif receiver_name != account_asset_asset.receiver_name.id:
                        return 6
            #if len(asset_init_load_list) != len(context.get('active_ids', False)) and asset_init_load_list:
            #    return 5
        return 0

    #def _get_default_options(self, cr, uid, context=None):
    #    account_asset_asset_obj = self.pool.get('account.asset.asset')
    #    no_create = False
    #    if context.get('active_ids', False):
    #        for account_asset_asset in account_asset_asset_obj.browse(cr, uid, context.get('active_ids', False),
    #                                                                  context=context):
    #            if account_asset_asset.state == 'open':
    #                no_create = '{"nocreate": true}'
    #    return no_create


    _columns = {
        'account_asset_asset_ids': fields.one2many('account.asset.asset', 'asset_module_link_id', 'Asset'),
        'asset_module_id': fields.many2one('df.asset.module', 'Asset module'),
        #'asset_module_domain_id': fields.function(_get_asset_module_domain_ids, method=True, string='Filtered asset module', type='char',store=True),
        #'asset_module_domain_id':fields.char('Filtered asset module', size=255 ),
        'case': fields.integer('Case', size=1),
    }
    _defaults = {
    #    'company_id': lambda self, cr, uid, c: self.pool.get('res.company').\
    #                    _company_default_get(cr,uid,'res.users',context=c),
    #    'asset_opening_done': _get_default_close_ok,
        'account_asset_asset_ids': _get_default_asset,
        'case':_get_default_case,
        #'asset_module_domain_id':_get_asset_module_domain_ids,
    }
    #def onchange_asset_module_id(self,cr,uid,ids,asset_module_id, account_asset_asset_ids, context):
    #    res = {'value':{}}
    #
    #    if asset_module_id:
    #        module=self.pool.get('df.asset.module').browse(cr,uid,asset_module_id)
    #        account_asset_asset_obj = self.pool.get('account.asset.asset')
    #        category_id = False
    #        for account_asset_asset_id in account_asset_asset_ids:
    #            account_asset_asset = account_asset_asset_obj.browse(cr,uid,account_asset_asset_id[1])
    #            if account_asset_asset.category_id:
    #                category_id = account_asset_asset.category_id.id
    #        if module.category_id and module.category_id.id != account_asset_asset.category_id.id:
    #            res['value']['asset_module_id'] = False
    #            warning = {'title': _('Warning!'),
    #                           'message': _('No se puede seleccionar este modulo porque no tiene la misma categoria de los activos seleccionados')
    #                    }
    #            res['warning'] = warning
    #
    #        #if module.category_id
    #        #res = {'value':{
    #        #            'company_id':company_id,
    #        #            'asset_opening_done':company.asset_opening_done
    #        #            }}
    #
    #    return res
    # def fields_view_get(self, cr, uid, view_id=None, view_type=False,
    #                        context=None, toolbar=False, submenu=False):
    #    if context is None:
    #        context = {}
    #    account_asset_asset_obj = self.pool.get('account.asset.asset')
    #    context['view_mode'] = True
    #    res = super(df_asset_module_link, self).fields_view_get(cr, uid,
    #    view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
    #    if view_type in ['form']:
    #        domain = self._get_asset_module_domain_ids(cr, uid, context)
    #        # case = self._get_default_case(cr, uid, context)
    #        # options = self._get_default_options(cr, uid, context)
    #        doc = etree.XML(res['arch'])
    #        node = doc.xpath("//field[@name='asset_module_id']")[0]
    #        if domain:
    #            node.set('domain', domain)
    #        # if case == 0 and options:
    #        #     node.set('options', '{"nocreate": true}')
    #        res['arch'] = etree.tostring(doc)
    #    return res
    #def onchange_account_asset(self, cr, uid, ids, asset_module_id, account_asset_asset_ids, context=None):
    #    res = {'value': {}}
    #    case = 0
    #    asset_module = False
    #    account_asset_asset = False
    #    if asset_module_id and account_asset_asset_ids:
    #        asset_module = self.pool.get('df.asset.module').browse(cr, uid, asset_module_id,context=context)
    #        account_asset_asset_list = []
    #        for account_asset_asset_id in account_asset_asset_ids:
    #            account_asset_asset_list.append(account_asset_asset_id[1])
    #        account_asset_assets = self.pool.get('account.asset.asset').browse(cr, uid, account_asset_asset_list,context=context)
    #        if asset_module.initial_load_id:
    #            case = 1
    #        elif not asset_module.initial_load_id and asset_module.account_asset_asset_ids:
    #            case = 2
    #        for account_asset_asset in account_asset_assets:
    #            if case == 1 and not account_asset_asset.initial_load_id:
    #                warning = {'title': _('Warning!'),
    #                       'message': _('The selected module is recorded in the initial charge so its assets must also be registered under the same concept.')
    #                }
    #
    #                return {'value': {'asset_module_id': False}, 'warning': warning}
    #            elif case == 2 and account_asset_asset.initial_load_id:
    #                warning = {'title': _('Warning!'),
    #                       'message': _('The selected module is not recorded in the initial charge so its assets must not be registered under the same concept.')
    #                }
    #
    #                return {'value': {'asset_module_id': False}, 'warning': warning}
    #    return res

    def create_assets_module(self, cr, uid, ids, context=None):
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        account_asset_asset_obj = self.pool.get('account.asset.asset')
        df_asset_move_obj = self.pool.get('df.asset.move')
        df_asset_module = self.pool.get('df.asset.module')
        alta_move_id= self.pool.get('df.asset.move.category').search(cr, uid, [('code', '=', '28')])
        baja_move_id= self.pool.get('df.asset.move.category').search(cr, uid, [('code', '=', '29')])
        account_asset_asset_list = []
        if context is None:
            context = {}
        data = self.read(cr, uid, ids, [], context=context)
        result = mod_obj.get_object_reference(cr, uid, 'df_asset', 'df_action_asset_move')
        id = result and result[1] or False
        result = act_obj.read(cr, uid, [id], context=context)[0]
        area = False
        receiver_name = False
        category_id = False
        depreciation_tax = 0
        purchase_value = 0
        inventory_number = False
        initial_load_id = False
        value_amount_depreciation = 0.0
        purchase_date = False
        state = 'draft'
        if data[0]['account_asset_asset_ids']:
            if data[0]['asset_module_id'][0]:
                asset_module = df_asset_module.browse(cr, uid, data[0]['asset_module_id'][0],
                                                                      context=context)
                #if asset_module.account_asset_asset_ids:
                #    account_asset_asset_list = asset_module.account_asset_asset_ids
                #if asset_module.account_asset_asset_ids:
                #    for account_asset_asset_module in asset_module.account_asset_asset_ids:
                if asset_module.category_id:
                    category_id = asset_module.category_id.id
                if asset_module.purchase_value:
                    purchase_value = asset_module.purchase_value
                if asset_module.depreciation_tax:
                    depreciation_tax = asset_module.depreciation_tax
                if asset_module.value_amount_depreciation:
                    value_amount_depreciation = asset_module.value_amount_depreciation
                if asset_module.inventory_number:
                    inventory_number = asset_module.inventory_number
                if asset_module.purchase_date:
                    purchase_date = asset_module.purchase_date

            for account_asset_asset in account_asset_asset_obj.browse(cr, uid, data[0]['account_asset_asset_ids'],
                                                                      context=context):

                move_vals = {
                   'account_asset_asset_id': account_asset_asset.id,
                   'asset_move_category_id': baja_move_id[0],
                   'move_description': "Movimiento de baja para vincular el activo en ejecucion a un modulo",
                   'date':datetime.now().strftime('%Y-%m-%d'),
                   'company_id':account_asset_asset.company_id.id,
                   'asset_move_category_code':'29',
                   'is_linking_module':True,
                   }
                asset_move = df_asset_move_obj.create(cr, uid, move_vals,context)
                depreciation_tax = 0
                depreciation_date = False
                if asset_module.state == 'draft':
                    depreciation_tax = account_asset_asset.depreciation_tax
                    if not asset_module.depreciation_date:
                        depreciation_date = (datetime.now() + relativedelta(months=1)).strftime('%Y-%m-%d')
                    else:
                        depreciation_date = asset_module.depreciation_date
                elif asset_module.state == 'open':
                    depreciation_tax = asset_module.depreciation_tax
                    depreciation_date = (datetime.now() + relativedelta(months=1)).strftime('%Y-%m-%d')
                activos_vals = {
                   # 'asset_picking_line_id': asset_picking_line.id,
                   'category_id': account_asset_asset.category_id.id,
                   'name': account_asset_asset.name,
                   'code':asset_module.code,
                   'inventory_number':asset_module.inventory_number,
                   'purchase_value': account_asset_asset.value_residual,
                   'asset_category_code': account_asset_asset.category_id.groups,
                   'depreciation_tax': depreciation_tax,
                   'depreciation_date': depreciation_date,
                   'method_end': account_asset_asset_obj.method_end(cr, uid, depreciation_date, depreciation_tax, account_asset_asset.value_residual),
                   'method_period': asset_module.method_period,
                   'method_time': asset_module.method_time,
                   'method': 'linear',
                   'tec_state':account_asset_asset.tec_state.id,
                   'area': asset_module.area.id,
                   'receiver_name': asset_module.receiver_name.id,
                   'asset_module_id': asset_module.id,
                   'origin_asset_link_module': account_asset_asset.id,
                   'is_module': True
                }
                asset_ids = account_asset_asset_obj.create(cr, uid, activos_vals, context=context)
                move_vals = {
                   'account_asset_asset_id': asset_ids,
                   'asset_move_category_id': alta_move_id[0],
                   'move_description': "Movement from high tying an asset running a module",
                   'reception_date': datetime.now().strftime('%Y-%m-%d'),
                   'date': datetime.now().strftime('%Y-%m-%d'),
                   'depreciation_date': depreciation_date,
                   'company_id': account_asset_asset.company_id.id,
                   'reception_area': asset_module.area.id,
                   'receiver_name': asset_module.receiver_name.id,
                   'tec_state':account_asset_asset.tec_state.id,
                   'asset_move_category_code': '28',
                   'is_linking_module': True,
                   }
                df_asset_move_obj.create(cr, uid, move_vals)
                #if account_asset_asset.value_amount_depreciation:
                #    account_asset_asset_obj.compute_depreciation_board(cr, uid, [account_asset_asset.id],
                #    account_asset_asset.purchase_value - account_asset_asset.value_amount_depreciation, context=context)
                #account_asset_asset_obj.write(cr, uid, account_asset_asset.id,  {'asset_module_id': data[0]['asset_module_id'][0]}, context)
                #account_asset_asset_list.append([4,account_asset_asset.id,False])
                #if account_asset_asset.category_id:
                #    #if not category_id:
                #    #    category_id = account_asset_asset.category_id.id
                #    #if not inventory_number:
                #    #    inventory_number = str(account_asset_asset.category_id.code) + '-'
                #    if account_asset_asset.depreciation_tax and account_asset_asset.depreciation_tax > depreciation_tax:
                #        depreciation_tax = account_asset_asset.depreciation_tax
                #if account_asset_asset.initial_load_id.id:
                #    initial_load_id = account_asset_asset.initial_load_id.id
                #if account_asset_asset.value_amount_depreciation:
                #    value_amount_depreciation += account_asset_asset.value_amount_depreciation
                if not asset_module.area:
                    area = account_asset_asset.area.id
                    receiver_name = account_asset_asset.receiver_name.id
                else:
                    area = asset_module.area.id
                    receiver_name = asset_module.receiver_name.id
                #purchase_value = purchase_value + account_asset_asset.value_residual
                depreciation_date_module = asset_module.depreciation_date
                depreciation_tax_module = asset_module.depreciation_tax
                if not asset_module.account_asset_asset_ids:
                    depreciation_date_module = (datetime.now() + relativedelta(months=1)).strftime('%Y-%m-%d')
                    depreciation_tax_module = depreciation_tax
                    account_asset_asset_obj.write(cr, uid, asset_ids, {'bigger_permanence':True}, context=context)
                method_end = asset_module.method_end
                #if asset_module.state == 'open':
                #    method_end = account_asset_asset_obj.method_end( cr, uid, depreciation_date_module, depreciation_tax_module, purchase_value,asset_module.value_amount_depreciation, context)


                #company_id = account_asset_asset.company_id.id
                #if account_asset_asset.state == 'draft':
                #    df_asset_move_ids = df_asset_move_obj.search(cr, uid, [('account_asset_asset_id', '=', account_asset_asset.id)])
                #    if df_asset_move_ids:
                #        df_asset_move_obj.write(cr, uid, df_asset_move_ids,{'asset_module_id': data[0]['asset_module_id'][0]}, context)

            #if asset_module.depreciation_date:
            #    method_end = account_asset_asset_obj.method_end( cr, uid, asset_module.depreciation_date, depreciation_tax, purchase_value, context)
            #else:
            #    method_end = account_asset_asset_obj.method_end( cr, uid, purchase_date, depreciation_tax, purchase_value, context)
            context_1 = context
            context_1['is_link_asset_module'] = True
            df_asset_module.write(cr, uid, data[0]['asset_module_id'][0],{'area':area,'receiver_name':receiver_name,
                                   'depreciation_tax':depreciation_tax_module,'depreciation_date_module':depreciation_date_module}, context_1)
            #df_asset_module.compute_depreciation_board(cr, uid, [asset_module.id],
            #            asset_module.purchase_value - asset_module.value_amount_depreciation, context=context)
        result['res_id'] = int(asset_move)
        return result
df_asset_module_link

class df_asset_module_unlink(osv.osv):
    _name = 'df.asset.module.unlink'
    _description = "Unlink Assets to a Module"
    _rec_name = 'id'

    def _get_default_asset(self, cr, uid, context=None):
        if context.get('account_asset_asset_id', False):
            return context.get('account_asset_asset_id', False)
        return False


    _columns = {
        'account_asset_asset_id': fields.many2one('account.asset.asset','Asset'),
        #'asset_module_id': fields.many2one('df.asset.module', 'Asset module'),
        ##'asset_module_domain_id': fields.function(_get_asset_module_domain_ids, method=True, string='Filtered asset module', type='char',store=True),
        ##'asset_module_domain_id':fields.char('Filtered asset module', size=255 ),
        #'case':fields.integer('Case', size=1),
    }
    _defaults = {
    #    'company_id': lambda self, cr, uid, c: self.pool.get('res.company').\
    #                    _company_default_get(cr,uid,'res.users',context=c),
    #    'asset_opening_done': _get_default_close_ok,
        'account_asset_asset_id': _get_default_asset,
        #'case':_get_default_case,
        #'asset_module_domain_id':_get_asset_module_domain_ids,
    }

    def create_assets_move(self, cr, uid, ids, context=None):
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        account_asset_asset_obj = self.pool.get('account.asset.asset')
        df_asset_move_obj = self.pool.get('df.asset.move')
        df_asset_module = self.pool.get('df.asset.module')
        alta_move_id= self.pool.get('df.asset.move.category').search(cr, uid, [('code', '=', '28')])
        baja_move_id= self.pool.get('df.asset.move.category').search(cr, uid, [('code', '=', '29')])
        account_asset_asset_list = []
        if context is None:
            context = {}
        data = self.read(cr, uid, ids, [], context=context)
        result = mod_obj.get_object_reference(cr, uid, 'df_asset', 'df_action_asset_move')
        id = result and result[1] or False
        result = act_obj.read(cr, uid, [id], context=context)[0]
        area = False
        receiver_name = False
        category_id = False
        depreciation_tax = 0
        purchase_value = 0
        inventory_number = False
        initial_load_id = False
        value_amount_depreciation = 0.0
        purchase_date = False
        state = 'draft'
        if data[0]['account_asset_asset_id']:
            account_asset_asset = account_asset_asset_obj.browse(cr, uid, data[0]['account_asset_asset_id'][0],
                                                                      context=context)
        move_vals = {
           'account_asset_asset_id': account_asset_asset.id,
           'asset_move_category_id': baja_move_id[0],
           'move_description': "Moving down to decouple asset in running a module",
           'date': datetime.now().strftime('%Y-%m-%d'),
           'company_id': account_asset_asset.company_id.id,
           'asset_move_category_code': '29',
           'is_linking_module': True,
           }
        asset_move = df_asset_move_obj.create(cr, uid, move_vals,context)
        #depreciation_tax = 0
        #depreciation_date = False
        #if asset_module.state == 'draft':
        #    depreciation_tax = account_asset_asset.depreciation_tax
        #    if not asset_module.depreciation_date:
        #        (datetime.now() + relativedelta(months=1)).strftime('%Y-%m-%d')
        #    else:
        #        depreciation_date = asset_module.depreciation_date
        #elif asset_module.state == 'open':
        #    depreciation_tax = asset_module.depreciation_tax
        #    depreciation_date = (datetime.now() + relativedelta(months=1)).strftime('%Y-%m-%d')
        date = (datetime.now() + relativedelta(months=1))
        activos_vals = {
           # 'asset_picking_line_id': asset_picking_line.id,
           'category_id': account_asset_asset.category_id.id,
           'name': account_asset_asset.name,
           #'code':asset_module.code,
           #'inventory_number':asset_module.inventory_number,
           'purchase_value': account_asset_asset.value_residual,
           'asset_category_code': account_asset_asset.category_id.groups,
           'depreciation_tax': account_asset_asset.category_id.depreciation_tax,
           'method_end': account_asset_asset_obj.method_end(cr, uid,date.strftime('%Y-%m-%d'), account_asset_asset.category_id.depreciation_tax, account_asset_asset.value_residual),
           'method_period': account_asset_asset.category_id.method_period,
           'method_time': account_asset_asset.category_id.method_time,
           'purchase_date': datetime.now().strftime('%Y-%m-%d'),
           'depreciation_date': date.strftime('%Y-%m-%d'),
           'method': 'linear',
           'tec_state':account_asset_asset.tec_state.id,
           #'area':asset_module.area,
           #'receiver_name':asset_module.receiver_name,
           #'asset_module_id':asset_module.id,
           'origin_asset_link_module': account_asset_asset.id,
           'is_module': True
        }
        asset_ids = account_asset_asset_obj.create(cr, uid, activos_vals, context=context)
        account_asset_asset_obj.write(cr, uid, account_asset_asset.id, {'is_module':False},  context=context)
        move_vals = {
           'account_asset_asset_id': asset_ids,
           'asset_move_category_id': alta_move_id[0],
           'move_description': "Movimiento de alta a partir de la desvinculacion de un activo en ejecucion de un modulo",
           'reception_date': datetime.now().strftime('%Y-%m-%d'),
           'date': datetime.now().strftime('%Y-%m-%d'),
           'depreciation_date': date.strftime('%Y-%m-%d'),
           'company_id': account_asset_asset.company_id.id,
           'tec_state':account_asset_asset.tec_state.id,
           'asset_move_category_code': '28',
           'is_linking_module': True,
           }
        df_asset_move_obj.create(cr, uid, move_vals)
        result['res_id'] = int(asset_move)
        return result
df_asset_module_unlink