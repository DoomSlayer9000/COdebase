# -*- coding: utf-8 -*-
from osv import osv, fields
from tools.translate import _
import netsvc
import time
from datetime import datetime
import decimal_precision as dp
from dateutil.relativedelta import relativedelta
from lxml import etree
from string import join
#from openerp.addons.df_stock.df_stock_picking import df_stock_picking

class df_stock_picking(osv.osv):
    _name = "stock.picking"
    _inherit = "stock.picking"
    _description = "Inventory Move List"

    # def _check_is_asset(self,cr, uid, ids, field, arg, context=None):
    #     res = {}
    #     for picking_obj in self.browse(cr, uid, ids, context=context):
    #         res[picking_obj.id] = False
    #         if picking_obj.location_id.usage == 'asset':
    #             res[picking_obj.id] = True
    #     return res

    # _columns = {
    #     'is_asset': fields.function(_check_is_asset, method=True, type='boolean', string='Is asset')
    # }
    def picking_done(self, cr, uid, ids, context=None):
        dual_currency =  False
        if context.get('dual_currency', False):
            dual_currency = True
            del(context['dual_currency'])
        super(df_stock_picking,self).picking_done(cr, uid, ids, context=context)
        if not dual_currency:
            category_obj = self.pool.get('account.asset.category')
            activo_obj = self.pool.get('account.asset.asset')
            asset_move_obj = self.pool.get('df.asset.move')
            procurement_obj = self.pool.get('procurement.order')
            alta_move_id= self.pool.get('df.asset.move.category').search(cr,uid,[('code', '=', '01')])
            for picking in self.browse(cr, uid, ids, context=context):
                if picking.type == 'out' and picking.location_id.usage == 'asset':
                #if picking.type == 'out':
                    move_obj = picking.move_lines
                    for move in move_obj:
                        procurement_ids = procurement_obj.search(cr, uid, [('move_id', '=', move.id)])
                        if not procurement_ids:
                            continue
                        procurement = procurement_obj.browse(cr, uid, procurement_ids[0], context=context)
                        if procurement.request_id.id:
                            #if move.product_id and move.product_id.categ_id.asset:
                            if move.product_id:
                                cant = 0
                                category_ids = category_obj.search(cr, uid, [('product_ids', 'in', move.product_id.id)])
                                categorys = category_obj.browse(cr, uid, category_ids, context=context)
                                date = datetime(datetime.now().year,datetime.now().month + 1, 01)
                                while cant < move.product_qty:
                                    if categorys:
                                        activos_vals = {
                                           # 'asset_picking_line_id': asset_picking_line.id,
                                           'category_id': categorys[0].id,
                                           'name': move.product_id.name,
                                           'purchase_value': move.price_unit,
                                           'asset_category_code': categorys[0].groups,
                                           'depreciation_tax': categorys[0].depreciation_tax,
                                           'depreciation_date': date.strftime('%Y-%m-%d'),
                                           'method_end': activo_obj.method_end(cr, uid,date.strftime('%Y-%m-%d'), categorys[0].depreciation_tax, move.price_unit),
                                           'method_period': categorys[0].method_period,
                                           'method_time': categorys[0].method_time,
                                           'purchase_date': time.strftime('%Y-%m-%d'),
                                           'product_id':move.product_id.id,
                                           'method':'linear'
                                        }
                                        asset_ids = activo_obj.create(cr, uid, activos_vals, context=context)
                                        move_vals = {
                                           'account_asset_asset_id': asset_ids,
                                           'asset_move_category_id': alta_move_id[0],
                                           'move_description': _("Movement of high from the receipt of assets."),
                                           'reception_date': activos_vals['purchase_date'],
                                           'date':datetime.now().strftime('%Y-%m-%d'),
                                           'depreciation_date': date.strftime('%Y-%m-%d'),
                                           'company_id':picking.company_id.id,
                                           'asset_move_category_code': '01',
                                           'df_stock_picking_id': picking.id
                                           }
                                        asset_move_obj.create(cr, uid, move_vals)
                                        cant = cant + 1
                                    else:
                                        activos_vals = {
                                           'name': move.product_id.name,
                                           'purchase_value': move.price_unit,
                                           'purchase_date': time.strftime('%Y-%m-%d'),
                                           'depreciation_date': date.strftime('%Y-%m-%d'),
                                           'product_id': move.product_id.id,
                                           'method': 'linear'
                                        }
                                        asset_ids = activo_obj.create(cr, uid, activos_vals, context=context)
                                        move_vals = {
                                           'account_asset_asset_id': asset_ids,
                                           'asset_move_category_id': alta_move_id[0],
                                           'move_description': _("Movement of high from the receipt of assets."),
                                           'reception_date': activos_vals['purchase_date'],
                                           'date':datetime.now().strftime('%Y-%m-%d'),
                                           'depreciation_date': date.strftime('%Y-%m-%d'),
                                           'company_id': picking.company_id.id,
                                           'asset_move_category_code': '01',
                                           'df_stock_picking_id': picking.id
                                           }
                                        asset_move_obj.create(cr, uid, move_vals)
                                        cant = cant + 1
        return True

df_stock_picking()

class account_asset_category(osv.osv):
    _name = "account.asset.category"
    _description = "Asset category"
    _inherit = 'account.asset.category'

    # def get_product_asset(self, cr, uid, context=None):
    #     product_obj = self.pool.get('product.product')
    #     domain_product = []
    #     product_ids = self.search(cr, uid, [])
    #     for product in product_obj.browse(cr, uid, product_ids, context=context):
    #         if product.categ_id.asset:
    #             domain_product.append(str(product.id))
    #     list_domain = join(domain_product, ',')
    #     return list_domain

    _columns = {
        'product_ids': fields.many2many('product.product', 'asset_category_product_rel', 'asset_category_id',
                                       'producto_id', 'Product', domain=[('is_asset', '=', 'True')]),
        #'stockable': fields.boolean('Can be stockable'),
        }

    # def on_change_parent(self, cr, uid, ids, code, parent_id, context=None):
    #     val = {'code': ''}
    #     res = []
    #     if parent_id:
    #         asset_category_obj = self.pool.get('account.asset.category')
    #         rec = asset_category_obj.read(cr, uid, [parent_id])
    #
    #         if rec:
    #             if code:
    #                 val['code'] = rec[0]['code']+'-'+code
    #             else:
    #                 val['code'] = rec[0]['code']
    #             val['groups'] = rec[0]['groups']
    #             #val['stockable'] = rec[0]['stockable']
    #
    #     return {'value': val}

    # def fields_view_get(self, cr, uid, view_id=None, view_type=False,
    #                         context=None, toolbar=False, submenu=False):
    #     if context is None:
    #         context = {}
    #     context['view_mode'] = True
    #     res = super(account_asset_category, self).fields_view_get(cr, uid,
    #     view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
    #     if view_type in ['form']:
    #         product = self.get_product_asset(cr, uid, context)
    #         domain = "[('id','in',[" + product + "])]"
    #         doc = etree.XML(res['arch'])
    #         node = doc.xpath("//field[@name='product_ids']")[0]
    #         node.set('domain', domain)
    #         res['arch'] = etree.tostring(doc)
    #     return res

account_asset_category()

class account_asset_asset(osv.osv):
    _name = "account.asset.asset"
    _description = "Asset Magnament"
    _inherit = 'account.asset.asset'

    _columns = {
        'product_id': fields.many2one('product.product', 'Product'),
        }

    def _check_category_asset(self, cr, uid, product_id, category_id, id, context=None):
        asset_ids = self.search(cr, uid, [('product_id','=',product_id),('id','!=',id),('state','not in',('draft','close'))])
        if asset_ids:
            for asset in self.browse(cr, uid, asset_ids, context=context):
                if asset.category_id.id != category_id:
                    raise osv.except_osv(_('Error !'), _('This type of asset and belongs to the category ')+ asset.category_id.name +'.')
        return True

    def write(self, cr, uid, ids, vals, context=None):
        asset_id_update = super(account_asset_asset, self).write(cr, uid, ids, vals, context=context)
        asset_ids = ids
        if not isinstance(asset_ids,(int,long)):
            asset_ids = asset_ids[0]
        asset = self.browse(cr, uid, asset_ids, context=context)
        category_id = asset.category_id.id
        product_id = asset.product_id.id
        if vals.get('category_id', False):
            category_id = vals['category_id']
        if vals.get('product_id', False):
            category_id = vals['product_id']
        if product_id and category_id:
            self._check_category_asset(cr, uid, product_id, category_id, asset_ids, context=context)
        return asset_id_update

    def unlink(self, cr, uid, ids, context=None):
        for asset in self.browse(cr, uid, ids, context=context):
            if asset.product_id  and context.get('asset_move', False)== False:
                raise osv.except_osv(_('Error !'), _('Can not delete the asset exited the store.'))
        return super(account_asset_asset, self).unlink(cr, uid, ids, context=context)

account_asset_asset()


class df_asset_move(osv.osv):
    _name = "df.asset.move"
    _description = "Asset Move"
    _inherit = 'df.asset.move'


    def get_move_piking(self, cr, uid, ids, name, args, context=None):
        res = {}
        #res = super(df_asset_move,self).get_move_piking(cr, uid, ids, name, args, context=None)
        #account_move_obj = self.pool.get('account.move')
        for line in self.browse(cr, uid, ids, context=context):
            res[line.id] = False
            if line.df_stock_picking_id:
                res[line.id] = True
        return res

    def get_domain_asset(self, cr, uid, ids, name, args, context=None):
        res = {}
        #asset_ids = self.pool.get('account.asset.asset').search(cr, uid, [('state','!=','close')])
        #res = super(df_asset_move,self).get_move_piking(cr, uid, ids, name, args, context=None)
        #account_move_obj = self.pool.get('account.move')
        for line in self.browse(cr, uid, ids, context=context):
            #res[line.id] = asset_ids
            if line.df_stock_picking_id:
                res[line.id] = [line.account_asset_asset_id.id]
        return res

    _columns = {
        'df_stock_picking_id': fields.many2one('stock.picking', "Stock Picking", readonly= True, help='Asset'),
        'move_piking': fields.function(get_move_piking, type='boolean',method=True, store=False),
         'account_asset_asset_id': fields.many2one('account.asset.asset', "Asset",
                                                   domain="[('state', '!=', 'close'),('id','in',domain_asset)]", states={'confirmed': [('readonly', True)], 'canceled': [('readonly', True)]},help='Asset'),
        'domain_asset': fields.function(get_domain_asset, type='text', store=False),
    }

    def on_change_asset(self, cr, uid, ids, asset, context=None):
        res = super(df_asset_move,self).on_change_asset(cr, uid, ids, asset, context=context)
        category_list = [('-1', '')]
        category_list_aux = []
        asset_move_category = self.pool.get('df.asset.move.category')
        asset_move_ids = self.search(cr, uid,
                                     [('account_asset_asset_id', '=', asset), ('state', '=', 'confirmed')])
        if not asset_move_ids:
            if not self.pool.get('account.asset.asset').browse(cr, uid, asset, context=context).asset_module_id:
                if self.pool.get('account.asset.asset').browse(cr, uid, asset, context=context).product_id:
                    category_ids = asset_move_category.search(cr, uid, [('code', '=', '01')])
                    name_cat = asset_move_category.read(cr, uid, category_ids[0], ['name'], context=context)['name']
                    category_list.append((category_ids[0], name_cat))
                    category_list_aux.append(category_ids[0])
                    res['value']['asset_move_category_id'] = category_list
                    res['value']['move_category_domain'] = category_list_aux

        return res

    def confirm_module(self, cr, uid, ids, move_obj, context=None):
        move_obj = super(df_asset_move,self).confirm_module(cr, uid, ids, move_obj, context=context)
        move_ids = []
        for asset in move_obj[0].asset_module_id.account_asset_asset_ids:
            if asset.product_id:
                move_ids.append(self.search(cr, uid, [('account_asset_asset_id','=',asset.id)], context=context))
        if move_ids:
            for move in move_ids:
                self.write(cr, uid, move[0], {'state': 'canceled'}, context=context)
        return move_obj

    def confirm(self, cr, uid, ids, context=None):
        stock_picking = self.pool.get('stock.picking')
        move_obj = self.browse(cr, uid, ids, context=context)
        move_id = super(df_asset_move, self).confirm(cr, uid, ids, context=context)
        confirm_pickings = []
        asset = move_obj[0].account_asset_asset_id
        if asset.product_id:
            if move_obj[0].df_stock_picking_id:
                confirm_pickings.append(move_obj[0].df_stock_picking_id.id)

        for picking in confirm_pickings:
            move_picking_draft_ids = self.search(cr, uid, [('df_stock_picking_id','=',picking),('state', '=', 'draft')])
            move_picking_approved_ids = self.search(cr, uid, [('df_stock_picking_id','=',picking),('state', '=', 'approved')])
            if not move_picking_draft_ids and not move_picking_approved_ids:
                stock_picking.action_move(cr, uid, [picking], context=context)
                stock_picking.action_done(cr, uid, [picking], context=context)

    def cancel(self, cr, uid, ids, context=None):
        amount_precision = dp.get_precision('Account')(cr)[1]
        stock_picking = self.pool.get('stock.picking')
        stock_move = self.pool.get('stock.move')
        account_asset_asset = self.pool.get('account.asset.asset')
        move_obj = self.browse(cr, uid, ids, context=context)
        asset = move_obj[0].account_asset_asset_id
        df_stock_picking_id = move_obj[0].df_stock_picking_id
        context['not_link_asset'] = True
        move_id = super(df_asset_move, self).cancel(cr, uid, ids, context=context)
        confirm_pickings = []
        if asset.product_id and df_stock_picking_id:
            confirm_pickings.append(df_stock_picking_id.id)
            for move_line in df_stock_picking_id.move_lines:
                if move_line.product_id.id == asset.product_id.id:
                   product_qty = move_line.product_qty - 1
                   calculed_amount = round(product_qty * move_line.price_unit, amount_precision)
                   existence = move_line.existence - 1
                   balance = round(existence * move_line.price_unit, amount_precision)
                   stock_move.write(cr, uid, move_line.id, {'product_qty': product_qty,'amount': calculed_amount,
                                                            'existence': existence, 'balance': balance}, context=context)
            account_asset_asset.write(cr, uid, asset.id, {'code': False, 'inventory_number': False,
                                                            'state':'close'}, context=context)
        for picking in confirm_pickings:
            move_picking_ids = self.search(cr, uid, [('df_stock_picking_id','=',picking)])
            move_picking_confirmed_ids = self.search(cr, uid, [('df_stock_picking_id','=',picking),('state', '=', 'confirmed')])
            move_picking_canceled_ids = self.search(cr, uid, [('df_stock_picking_id','=',picking),('state', '=', 'canceled')])
            move_amount = len(move_picking_confirmed_ids) + len(move_picking_canceled_ids)
            if len(move_picking_canceled_ids) == len(move_picking_ids):
                stock_picking.picking_cancel(cr, uid, [picking], context=context)
            if move_amount == len(move_picking_ids):
                stock_picking.action_move(cr, uid, [picking], context=context)
                stock_picking.action_done(cr, uid, [picking], context=context)
        return move_obj

    def default_get(self, cr, uid, fields, context=None):
        res = super(df_asset_move, self).default_get(cr, uid,
                                                    fields, context=context)
        domain_asset = self.pool.get('account.asset.asset').search(cr, uid, [('state','!=','close')])
        res.update({
            'domain_asset': domain_asset,
        })
        return res





df_asset_move()





