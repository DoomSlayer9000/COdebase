# -*- coding: utf-8 -*-

from osv import osv, fields
from tools.translate import _
import datetime, time, math

class df_mrp_routing_workcenter_cost(osv.osv):
    """Routing Work Center."""
    _name = 'mrp.routing.workcenter'
    _description = 'Routing Work Center'    
    _inherit = 'mrp.routing.workcenter'
        
    def _get_employee_without_workcenter(self, cr, uid, ids, context=None):
        cr.execute('select employee_id from df_routing_workcenter_employee')
        list_ids = map(lambda x: x[0], cr.fetchall())
        workcenter = self.browse(cr, uid, ids[0])
        for employee in workcenter.employee_ids:
            if list_ids.count(employee.id) > 1:
                return False
        return True
    
    _columns={      
        'employee_ids': fields.many2many('hr.employee', 'df_routing_workcenter_employee', 'routing_workcenter_id', 'employee_id', 'Work Center workers', required=False,),
        'costs_journal_id': fields.many2one('account.analytic.journal', 'Analytic Journal'),
        'costs_general_account_id': fields.many2one('account.account', 'General Account', domain=[('type','<>','view')]),
        'costs_hour_account_id': fields.many2one('account.analytic.account', 'Hour Account', domain=[('type','<>','view')],
            help="Complete this only if you want automatic analytic accounting entries on production orders."),
    }
        
df_mrp_routing_workcenter_cost()

class df_mrp_bom(osv.osv):
    """
    Defines bills of material for a product.
    """
    _name = 'mrp.bom'
    _description = 'Bill of Material'
    _inherit = 'mrp.bom'
    
    def _degressive_cost(self, asset, months, current):
        temp = asset.purchase_value
        for i in range(0, months, asset.method_period):
            if (i + asset.method_period) > current:
                month_cost = (temp * asset.method_progress_factor) / asset.method_period
                return month_cost / 720
            elif (i + asset.method_period) == months:
                return temp / 720
            else:
                temp -= (temp * asset.method_progress_factor)
        return 0
    
    def _get_asset_cost(self, routing_workcenter):
        amount = 0
        for asset in routing_workcenter.asset_ids:
            today = datetime.date.today()
            purchase = asset.purchase_date.split('-')
            purchase_date = datetime.date(int(purchase[0]), int(purchase[1]), int(purchase[2]))
            if today >= purchase_date and asset.state == "open":
                months = asset.method_number * asset.method_period
                if asset.method == 'linear':
                    """costo mensual = valor del activo / 
                    (numero de depreciaciones * periodo de depreciacion)"""
                    monthCost = asset.purchase_value / months or 0
                    amount += monthCost / 720
                else:
                    diff = today - purchase_date
                    current = float(diff.days) / 30
                    amount += self._degressive_cost(asset, months, current)
        return amount
    
    def _product_category_cost(self, cr, uid, bom, bom_pool):
        amount = 0
        product_line_pool = self.pool.get('df.production.bom.product.line')
        category_line_pool = self.pool.get('df.production.bom.category.line')
        amount += self._get_product_cost(cr, uid, bom, bom_pool, product_line_pool)
        amount += self._get_category_cost(cr, uid, bom, bom_pool, category_line_pool)
        return amount
    
    def _get_product_cost(self, cr, uid, bom, bom_pool, product_line_pool):
        amount = 0
        bom_id = bom_pool.search(cr, uid, [('product_id','=',bom.product_id.id)])
        if len(bom_id) > 0 and product_line_pool:
            bom_ids = product_line_pool.search(cr, uid, [('bom_id','=',bom_id[0])])
            for id in bom_ids:
                child_bom = product_line_pool.browse(cr, uid, id)
                if child_bom.product_id.supply_method != 'produce': 
                    amount += (child_bom.product_id.standard_price * child_bom.product_qty)
                else:
                    amount +=  self._product_category_cost(cr, uid, child_bom, bom_pool)
        return amount
    
    def _get_category_cost(self, cr, uid, bom, bom_pool, category_line_pool):
        amount = 0
        bom_id = bom_pool.search(cr, uid, [('product_id','=',bom.product_id.id)])
        if len(bom_id) > 0 and category_line_pool:
            categories = category_line_pool.search(cr, uid, [('bom_id','=',bom_id[0])])
            for category_line_id in categories:
                category_line = category_line_pool.browse(cr, uid, category_line_id)
                product_pool = self.pool.get('product.product')
                products = product_pool.search(cr, uid, [('categ_id','=',category_line.categ_id.id)])
                if len(products) > 0:
                    for product_id in products:
                        product = product_pool.browse(cr, uid, product_id)
                        if product.supply_method != 'produce': 
                            amount += (product.standard_price * category_line.product_qty)
                            break
                        else:
                            bom_ids = bom_pool.search(cr, uid, [('product_id','=',product_id)])
                            if len(bom_ids) > 0 and bom.product_id.id != product_id:
                                child_bom = bom_pool.browse(cr, uid, bom_ids[0])
                                amount +=  self._product_category_cost(cr, uid, child_bom, bom_pool)
                                break
        return amount
    
    def _get_employee_cost(self, cr, uid, routing_workcenter):
        amount = 0
        for employee in routing_workcenter.employee_ids:
            if employee.contract_id:
                amount += employee.contract_id.total_salary / employee.contract_id.work_time_month or 0
        return amount
    
    def get_estimated_cost(self, cr, uid, ids, name, arg, context=None):
        """ Calculates costs of the production.
        @param name: Names of fields.
        @param arg: User defined arguments
        @return: Dictionary of values.
        """
        res = {}
        bom_pool = self.pool.get('mrp.bom')
        for bom in self.browse(cr, uid, ids, context=context):
            amount = 0
            amount += self._product_category_cost(cr, uid, bom, bom_pool)
            if bom.routing_id and bom.routing_id.workcenter_lines:
                for routing_workcenter in bom.routing_id.workcenter_lines:
                        productTime = routing_workcenter.hour_nbr / routing_workcenter.cycle_nbr
                        amount += self._get_asset_cost(routing_workcenter) * productTime
                        amount += self._get_employee_cost(cr, uid, routing_workcenter) * productTime
            res[bom.id] = amount
        return res
    
    _columns={
        'cost': fields.function(get_estimated_cost, method=True, type='float', string='Estimated cost', store=False,
            help="Estimated cost for the production of a product, based on the materials used, the wages of workers in the work center and the depreciation of assets."),        
    }
    
    _defaults = {  
        'cost': 0
    }

df_mrp_bom()

class df_mrp_production(osv.osv):
    """
    Production Orders / Manufacturing Orders
    """
    _name = 'mrp.production'
    _description = 'Manufacturing Order'
    _inherit = 'mrp.production'

    def _degressive_cost(self, asset, months, current):
        temp = asset.purchase_value
        for i in range(0, months, asset.method_period):
            if (i + asset.method_period) > current:
                month_cost = (temp * asset.method_progress_factor) / asset.method_period
                return month_cost / 720
            elif (i + asset.method_period) == months:
                return temp / 720
            else:
                temp -= (temp * asset.method_progress_factor)
        return 0
    
    def _get_asset_cost(self, cr, uid, workcenter_lines):
        amount = 0
        for asset in workcenter_lines.asset_ids:
            today = datetime.date.today()
            purchase = asset.purchase_date.split('-')
            purchase_date = datetime.date(int(purchase[0]), int(purchase[1]), int(purchase[2]))
            if today >= purchase_date and asset.state == "open":
                months = asset.method_number * asset.method_period
                if asset.method == 'linear':
                    """costo mensual = valor del activo / 
                    (numero de depreciaciones * periodo de depreciacion)"""
                    monthCost = asset.purchase_value / months or 0
                    amount += monthCost / 720
                else:
                    diff = today - purchase_date
                    current = float(diff.days) / 30
                    amount += self._degressive_cost(asset, months, current)
        return amount
    
    def _product_cost(self, cr, uid, production):
        amount = 0
        for product_line in production.product_lines:
                amount += (product_line.product_id.standard_price * product_line.product_qty)
        return amount
    
    def _get_employee_cost(self, cr, uid, workcenter_lines):
        amount = 0
        contract_pool = self.pool.get('hr.contract')
        for workorder in workcenter_lines.workorders:
            resposible = workorder.responsible_employee_id
            contract_id = contract_pool.search(cr, uid, [('employee_id','=',resposible.id)])
            contract = contract_pool.browse(cr, uid, contract_id)
            if len(contract) > 0:
                amount += contract[0].total_salary / contract[0].work_time_month or 0
        return amount
    
    def production_cost(self, cr, uid, production):
        """ Calculates costs of the production.
        """
        amount = 0
        if production.state == "done":
            amount += self._product_cost(cr, uid, production)
            if production.workcenter_lines:
                for workcenter_lines in production.workcenter_lines:
                    productTime = workcenter_lines.hour / workcenter_lines.cycle
                    amount += self._get_asset_cost(cr, uid, workcenter_lines) * productTime
                    amount += self._get_employee_cost(cr, uid, workcenter_lines) * productTime
        return amount
    
    def get_cost(self, cr, uid, ids, name, arg, context=None):
        """ Calculates costs of the production.
        """
        res = {}
        for production in self.browse(cr, uid, ids, context=context):
            amount = 0
            amount += self.production_cost(cr, uid, production)
            res[production.id] = amount * production.product_qty
        return res
    
    def compute_work_order(self, cr, uid, ids, properties=[], context=None):
        results = []
        job_pool = self.pool.get('hr.job')
        workorder_pool = self.pool.get('df.work.order')
        workorder_employee_pool = self.pool.get('df.work.order.employee')
        workcenter_pool = self.pool.get('mrp.production.workcenter.line')
        for production in self.browse(cr, uid, ids):
            if production.routing_id:
                for routing_wc in production.routing_id.workcenter_lines:
                    id = workcenter_pool.create(cr, uid, {
                        'name': routing_wc.name,
                        'workcenter_id': routing_wc.workcenter_id.id,
                        'cycle':routing_wc.cycle_nbr,
                        'hour': routing_wc.hour_nbr,
                        'sequence': routing_wc,
                        'production_id': production.id,
                    })
                    for asset in routing_wc.asset_ids:
                        workcenter_pool.write(cr, uid, id, {'asset_ids': [(4, asset.id)]})
                    for employee in routing_wc.employee_ids:
                        wo_list = workorder_pool.search(cr, uid, [])
                        wo_no = 1
                        if len(wo_list) > 0:
                            wo_no = wo_list[-1] + 1 
                        wo_id = workorder_pool.create(cr, uid, {
                            'order_no': 'WO-'+str(wo_no),
                            'date_start': production.date_planned,
                            'date_end': production.date_planned_date,
                            'responsible_employee_id': employee.id,
                            'company_id': production.company_id.id,
                        })
                        workcenter_pool.write(cr, uid, id, {'workorders': [(4, wo_id)]})
        return len(results)
    
    def _costs_generate(self, cr, uid, production):
        """ Calculates total costs at the end of the production.
        @param production: Id of production order.
        @return: Calculated amount.
        """
        amount = 0.0
        analytic_line_obj = self.pool.get('account.analytic.line')
        routing = production.routing_id
        if routing:
            for wc_line in routing.workcenter_lines:
                wc = wc_line.workcenter_id
                if wc.costs_journal_id and wc.costs_general_account_id:
                    value = self.production_cost(cr, uid, production)
                    account = wc.costs_hour_account_id.id
                    if value and account:
                        amount += value
                        analytic_line_obj.create(cr, uid, {                           
                            'name': wc_line.name + ' (H)',
                            'amount': value,
                            'account_id': account,
                            'general_account_id': wc.costs_general_account_id.id,
                            'journal_id': wc.costs_journal_id.id,
                            'ref': wc.code,
                            'product_id': wc.product_id.id,
                            'unit_amount': wc_line.hour,
                            'product_uom_id': wc.product_id.uom_id.id
                        } )
        return amount
    
    _columns={
        'cost': fields.function(get_cost, method=True, type='float', string='Cost', store=True,
            help="Production cost, based on the bill of materials, the wages of workers in the work center and the depreciation of assets."),
    }
    
    _defaults = {
        'cost': 0,
    }
df_mrp_production()

class df_work_order_production_line(osv.osv):
    _name = 'df.work.order'
    _description = 'Work Order'
    _inherit = 'df.work.order'

    _columns={
        'line': fields.many2one('mrp.production.workcenter.line', 'Production Line', required=False,),
    }
df_work_order_production_line()

class df_mrp_production_workcenter_line_cost(osv.osv):
    """Routing Work Center."""
    _name = 'mrp.production.workcenter.line'
    _description = 'Work Order'
    _inherit = 'mrp.production.workcenter.line'

    _columns={
        'workorders': fields.many2many('df.work.order', 'df_production_workorder', 'production_id', 'workorder_id', 'Work Order', required=False,),
        'asset_ids': fields.many2many('account.asset.asset', 'df_production_workcenter_asset', 'production_id', 'asset_id', 'Work Center assets', required=False),
    }
df_mrp_production_workcenter_line_cost()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: