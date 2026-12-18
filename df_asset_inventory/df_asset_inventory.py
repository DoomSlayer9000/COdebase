# -*- coding: utf-8 -*-
from osv import fields, osv, orm
from tools.translate import _

import time
import math
from datetime import datetime

class account_asset_asset(osv.osv):
    _name = "account.asset.asset"
    _description = "Asset Magnament"
    _inherit = 'account.asset.asset'

    _columns = {
        'inventory_date': fields.datetime('Inventory Date', readonly=False),
        }
    _defaults = {
        'inventory_date': datetime.now().strftime('%Y-%m-%d'),
        }

account_asset_asset()

class df_asset_inventory(osv.osv):
    _name = "df.asset.inventory"
    _columns ={
        'name': fields.char('Inventory Reference', size=64, required=True, readonly=True, states={'draft': [('readonly', False)]},help='Sequence inventory numbers.'),
        'area': fields.many2one('df.resp.area', 'Area of responsibility', required=True, readonly=True, states={'draft': [('readonly', False)]}, help='Area to be inventoried.'),
        'responsible': fields.many2one('hr.employee', 'Responsible', readonly=True),
        'date': fields.datetime('Creation Date', required=True, readonly=True, states={'draft': [('readonly', False)]}),
        'date_confirm': fields.datetime('Confirm Date'),
        'employee_id': fields.many2one('hr.employee', 'Inventories Chief', select=True, states={'draft': [('readonly',False)],'confirm':[('readonly',False)]}),
        'note': fields.text('Notes'),
        'state': fields.selection( (('draft', 'Draft'), ('confirm','Confirmed')), 'State', readonly=True, select=True),
        'asset_inventory_line_id': fields.one2many('df.asset.inventory.line', 'inventory_id', 'Inventories', required=True, readonly=True,states={'draft':[('readonly',False)]}),
        'company_id': fields.many2one('res.company', 'Company', required=True, select=True, readonly=True, states={'draft':[('readonly',False)]}),

    }
    def on_change_area(self, cr, uid, ids, area_id, asset_inventory_lines, context=None):
        #res = {'value': {}, 'domain': {}}
        area_obj = self.pool.get('df.resp.area')
        area = area_obj.browse(cr, uid, area_id, context)

        res = {'value': {
            'responsible': area.responsible.id,
            'asset_inventory_line': asset_inventory_lines
        }, 'domain': {}
        }
        asset_inventory_lines_new = []
        asset_obj = self.pool.get('account.asset.asset')
        asset_ids = asset_obj.search(cr, uid, [('area', '=', area_id)])
        for asset in asset_obj.browse(cr, uid, asset_ids, context):
            dep_sum = 0
            for dep in asset.depreciation_line_ids:
                if dep.move_id.state == 'posted':
                    dep_sum += dep.amount
            asset_date = [0, False, {
                'asset_id': asset.id,
                'category_id': asset.category_id.id,
                'purchase_value': asset.purchase_value,
                'inventory_number': asset.inventory_number,
                'amount': dep_sum}]
            asset_inventory_lines_new.append(asset_date)
        #    line_data=lines[2];
        #    asst_id=line_data['asset_id'];
        #    asset_obj = self.pool.get('account.asset.asset').browse(cr,uid,asst_id)
        #    if asset_obj.area.id != area:
        #        asset_inventory_lines=[]
        #        break

        res['value'].update(
            {
                'responsible': area.responsible.id,
                'asset_inventory_line_id': asset_inventory_lines_new
            })
        res['domain']['employee_id'] = [('id', 'not in', [area.responsible.id])]

        return res

    def check_inventory_lines(self, cr, uid, ids, asset_inventory_lines, context=None):
        asset_inventory_lines_new = []
        if ids:
            for id in ids:
                asset_inventory_lines_obj = self.pool.get('df.asset.inventory.line')
                asset_inventory_lines_ids = asset_inventory_lines_obj.search(cr,uid,[('inventory_id','=',id)])
                asset_inventory_lines_old = []
                for asset_inventory_line in asset_inventory_lines_obj.browse(cr,uid,asset_inventory_lines_ids,context):
                    asset_inventory_lines_old.append(asset_inventory_line.asset_id.id)
                for asset in asset_inventory_lines:
                    if asset[2] != False:
                        if asset[2]['asset_id'] in asset_inventory_lines_new or \
                        asset[2]['asset_id'] in asset_inventory_lines_old:
                            raise osv.except_osv(_('Warning'),
                                      _('An asset can not be inventoried more than one time.'))

                        elif asset[2]['asset_id'] not in asset_inventory_lines_new:
                            asset_inventory_lines_new.append(asset[2]['asset_id'])
        else:
            for asset in asset_inventory_lines:
                if asset[2] != False:
                    if asset[2]['asset_id'] in asset_inventory_lines_new:
                         raise osv.except_osv(_('Warning'),
                                  _('An asset can not be inventoried more than one time.'))
                    else:
                        asset_inventory_lines_new.append(asset[2]['asset_id'])



        return True

    def create(self, cr, uid, vals, context=None):
        date =vals['date'].split(' ')[0]
        year = datetime.strptime(date, '%Y-%m-%d').year

        year_obj = self.pool.get('account.fiscalyear')
        fiscal_year = year_obj.search(cr, uid, [('date_start','<=',date),('date_stop','>=',date)],context=context)
        #planning_ids = self.pool.get('df.asset.planning').search(cr,uid,[('fiscal_year_id','=',fiscal_year)])
        # if not planning_ids:
        #     raise osv.except_osv(_('Warning'),
        #                          _('There should be planning for the year'))

        if not vals['asset_inventory_line_id']:
            raise osv.except_osv(_('Warning'),
                                 _('The physical inventory must have registered assets.'))
        else:
            self.check_inventory_lines(cr, uid, None, vals['asset_inventory_line_id'], context=None)
            inventory_id = super(df_asset_inventory, self).create(cr, uid, vals, context=context)
        return inventory_id

    def write(self, cr, uid, ids, vals, context=None):
        inventory_obj = self.pool.get('df.asset.inventory')
        if vals.get('asset_inventory_line_id', False):
            self.check_inventory_lines(cr, uid, ids, vals['asset_inventory_line_id'], context=None)
        inventory_id = super(df_asset_inventory, self).write(cr, uid, ids, vals, context=context)
        inventory_obj = self.browse(cr, uid, ids[0], context=context)
        if not inventory_obj.asset_inventory_line_id:
            raise osv.except_osv(_('Warning'),
                                 _('The physical inventory must have registered assets.'))
        return inventory_id


    def confirm(self, cr, uid, ids, context=None):

        date= time.strftime('%Y-%m-%d %H:%M:%S')

        for asset_inv in self.browse(cr, uid, ids, context=context):
            for line in asset_inv.asset_inventory_line_id:
                self.pool.get('account.asset.asset'). write(cr, uid, [line.asset_id.id], {'inventory_date': date})
            self.write(cr, uid, [asset_inv.id], {'state': 'confirm', 'date_confirm': date}, context=context)

        return True

    def unlink(self, cr, uid, ids, context=None):
        for inventory in self.browse(cr, uid, ids, context=context):
            if inventory.state == 'confirm':
                raise osv.except_osv(_('Warning'), _('Can not delete a confirmed inventory.'))
        return super(df_asset_inventory, self).unlink(cr, uid, ids, context=context)



    _defaults = {
        'name': lambda self, cr, uid, context={}: self.pool.get('ir.sequence').get(cr, uid, 'asset_inventory_sequence'),
        'date': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S'),
        'state': 'draft',
        'company_id': lambda self, cr, uid, c: self.pool.get('res.company')._company_default_get(cr, uid, 'df.asset.inventory', context=c)
    }
df_asset_inventory()

class df_asset_inventory_line(osv.osv):
    _name = "df.asset.inventory.line"
    _columns = {
        'inventory_id': fields.many2one('df.asset.inventory', 'Asset Inventory', select=True,required=True, ondelete='cascade'),
        'asset_id': fields.many2one('account.asset.asset', 'Asset', required=True, select=True),
        'category_id': fields.many2one('account.asset.category', 'Asset category', readonly=True),
        'purchase_value': fields.float('Gross value', readonly=True),
        'inventory_number': fields.char("Number of inventory", size=20, readonly=True),
        'date_high': fields.datetime('High date', readonly=True),
        'amount': fields.float('Depreciation Amount', readonly=True),
        'date_low': fields.datetime('Low date', readonly=True),
    }

    def on_change_inventory_line(self, cr, uid, ids, asset, context=None):
        asset_obj = self.pool.get('account.asset.asset').browse(cr,uid,asset,context)
        dep_sum = 0

        for dep in asset_obj.depreciation_line_ids:
            if dep.move_id.state == 'posted':
                dep_sum += dep.amount
        res = {'value': {
            'category_id': asset_obj.category_id.id,
            'purchase_value': asset_obj.purchase_value,
            'inventory_number': asset_obj.inventory_number,
            'amount': dep_sum
        }
        }
        return res



df_asset_inventory_line()