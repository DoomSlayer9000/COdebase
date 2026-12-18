# -*- coding: utf-8 -*-

import time
from osv import osv, fields
from tools.translate import _

class df_work_order(osv.osv):
    _name = "df.work.order"
    _description = "Work Order"
    _rec_name="order_no"

    def _get_order_employee(self, cr, uid, ids, context=None):
        context= context or {};
        employees = self.pool.get('df.work.order.employee').read(cr, uid, ids, 
                                                         ['order_id'], context)
        return [employee["order_id"][0] for employee in employees] 

    def _get_order_product(self, cr, uid, ids, context=None):
        context= context or {};
        products = self.pool.get('df.work.order.product').read(cr, uid, ids,
                                                        ['order_id'], context)    
        return [product["order_id"][0] for product in products] 
    
    def _calc_labor_total_amount(self, cr, uid, ids, args, context=None):
        context= context or {};
        res = {}
        cr.execute('''SELECT order_id, COALESCE(SUM(amount),0) 
                   FROM df_work_order_employee 
                   WHERE order_id IN %s GROUP BY order_id''',(tuple(ids),))
        amounts = dict(cr.fetchall())
        for order in self.browse(cr, uid, ids, context=context):
            res[order.id] = amounts.get(order.id, 0.0)
        return res

    def _calc_product_total_amount(self, cr, uid, ids, args, context=None):
        context= context or {};
        res = {}
        cr.execute('''SELECT order_id, COALESCE(SUM(product_qty * price_unit),0) 
                   FROM df_work_order_product 
                   WHERE order_id IN %s GROUP BY order_id''',(tuple(ids),))
        amounts = dict(cr.fetchall())
        for order in self.browse(cr, uid, ids, context=context):
            res[order.id] = amounts.get(order.id, 0.0)
        return res

    def _calc_total_amount(self, cr, uid, ids, field_name, args, context):
        context = context or {};
        res = {}
        labor_amounts = self._calc_labor_total_amount(cr, uid, ids, args, 
                                                      context) \
                        if 'labor_amount' in field_name else {}.fromkeys(ids)
        product_amounts = self._calc_product_total_amount(cr, uid, ids, args, 
                                                          context) \
                        if 'product_amount' in field_name else {}.fromkeys(ids,0.0)
        for order in self.browse(cr, uid, ids, context=context):
            res[order.id] = {
                'labor_amount': labor_amounts[order.id] or order.labor_amount,
                'product_amount': product_amounts[order.id] or \
                                  order.product_amount
            }
            res[order.id]['total_amount'] = res[order.id]['labor_amount'] + \
                                            res[order.id]['product_amount']
        return res
    
    def _check_create_start_date(self, cr, uid, ids, context=None):
        context= context or {};
        for order in self.read(cr, uid, ids, ['create_date', 'date_start'], 
                               context=context):
            if order['create_date'] and order['date_start']:
                if order['create_date'] > order['date_start']:
                    return False
        return True

    def _msg_create_start_date(self, cr, uid, ids, context=None):
        raise osv.except_osv('Error :', _('The start date cannot be earlier to create date.'))
        
    def _check_start_end_date(self, cr, uid, ids, context=None):
        context= context or {};
        for order in self.read(cr, uid, ids, ['date_start', 'date_end'], 
                               context=context):
            if order['date_start'] and order['date_end']:
                if order['date_start'] > order['date_end']:
                    return False
        return True

    def _msg_start_end_date(self, cr, uid, ids, context=None):
        raise osv.except_osv('Error :', _('The end date cannot be earlier to start date.'))
    
    _columns = {
        'order_no': fields.char('Work Order No.', size=16, readonly=True),
        'create_date': fields.datetime('Create Date', readonly=True, 
                                       select=True),
		'date_start': fields.datetime('Start Date'),
        'date_end': fields.datetime('End Date'),
        'company_id': fields.many2one('res.company', 'Company', readonly=True),
#        'cost_center_id': fields.many2one('account.cost_center', 
#                                          'Cost Center', required=True),
        'responsible_employee_id':fields.many2one('hr.employee', 'Responsible'),
        'labor_amount':fields.function(_calc_total_amount, method=True, 
                                       string='Labor amount', type="float", 
                                       digits=(10,2), multi='amount',
            store = {
                'df.work.order': (lambda self, cr, uid, ids, c={}: ids, 
                                         ['employee_ids'], 10),
                'df.work.order.employee': (_get_order_employee, 
                                                  ['amount'], 10),
            }),
        'product_amount':fields.function(_calc_total_amount, method=True, 
                                         string='Product amount', type="float", 
                                         digits=(10,2), multi='amount', 
            store = {
                'df.work.order': (lambda self, cr, uid, ids, c={}: ids, 
                                         ['product_ids'], 10),
                'df.work.order.product': (_get_order_product, 
                                                 ['product_qty', 'price_unit'], 
                                                 10),
            }),
        'total_amount':fields.function(_calc_total_amount, method=True, 
                                       string='Total amount', type="float", 
                                       digits=(10,2), multi='amount',
            store = {
                'df.work.order': (lambda self, cr, uid, ids, c={}: ids, 
                                  ['employee_ids', 'product_ids'], 10),
                'df.work.order.employee': (_get_order_employee, ['amount'], 10),
                'df.work.order.product': (_get_order_product, 
                                          ['product_qty', 'price_unit'], 10),
            }),
        'comments': fields.text('Comments'),
        'activity_ids': fields.one2many('df.work.order.activity', 
                                    'order_id', 'Activities'),
        'product_ids': fields.one2many('df.work.order.product', 
                                       'order_id', 'Products'),
        'employee_ids': fields.one2many('df.work.order.employee', 
                                        'order_id', 'Labor'),       
    }
    _constraints = [(_check_create_start_date, _msg_create_start_date, 
                     ['create_date', 'date_start']),
                    (_check_start_end_date, _msg_start_end_date,
                     ['date_start', 'date_end'])
    ]
    
df_work_order()

class df_work_order_activity(osv.osv):
    _name = "df.work.order.activity"
    _description = "Work Order Activities"
    _columns = {
        'sequence': fields.integer('Sequence', help="Gives the sequence order then displaying a list of activities."),
        'name': fields.char('Name', size=128, required=True),
        'done': fields.boolean('Done', required=True),
        'order_id': fields.many2one('df.work.order', 'Work Order', 
                                    ondelete='cascade', required=True)
    }
    _defaults = {
        'sequence' : lambda *a: 1,
        'done' : lambda *a: False
    }
    _sql_constraints = [
             ('sequence','CHECK (sequence > 0)', 'Sequence must be > 0.'),
             ('activity_uniq', 'unique(order_id, name, sequence)', 'The sequence and name combination of values must be unique in a work order.')]
    
    _order = "sequence, name"
    
df_work_order_activity()

class df_work_order_product(osv.osv):
    
    def _amount_product(self, cr, uid, ids, field_name, arg, context):
        context= context or {};
        res = {}
        for product in self.browse(cr, uid, ids):
            res[product.id] = product.price_unit * product.product_qty
        return res

    _name = "df.work.order.product"
    _description = "Work Order Products"
    _columns = {
        'product_id': fields.many2one('product.product', 'Product', 
                                      required=True),
        'product_req': fields.float('Quantity Req', required=True),
        'product_qty': fields.float('Product Qty', required=True),
        'product_uom': fields.many2one('product.uom', 'Product UOM',
                                       readonly=True),
        'price_unit': fields.float('Unit Price', digits=(10,2), 
                                   required=True, 
                                   readonly=True),
        'amount':fields.function(_amount_product, method=True, string='Amount', 
                                 type="float", digits=(10,2), store=True),
        'order_id': fields.many2one('df.work.order', 'Work Order', 
                                    ondelete='cascade', required=True)
    }
    
    _defaults = {        
        'product_req': 0.0,     
        'product_qty': 0.0,     
    }
    
    _sql_constraints = [
        ('product_req', 'CHECK (product_req>0)',  'Wrong product required value in model, they must be positive.'),
        ('product_qty', 'CHECK (product_qty>=0)', 'Wrong product quantity value in model, they must be positive.'),
        ('product_uniq', 'unique(order_id, product_id)', 'Product must be unique in a work order.')
    ]
    
    def _get_product_data(self, cr, uid, product_id, field_names, context=None):
        context= context or {}
        res = {}
        if product_id:
            product = self.pool.get('product.product').browse(cr, uid, 
                                                              product_id, 
                                                              context=context)
            for field_name in field_names:
                res.update(field_name = getattr(product, field_name))
        return res
    
    def onchange_product_id(self, cr, uid, ids, product_id, context=None):
        context= context or {}
#        res = self._get_product_data(cr, uid, product_id, ['product_uom', 'price_unit'],  context)
#        return {'value': res}
        res = {'value': {}}
        if product_id:
            product = self.pool.get('product.product').browse(cr, uid, 
                                                              product_id, 
                                                              context=context)
            res['value'].update({'product_uom': product.uom_id.id, 
                                 'price_unit': product.standard_price})
        return res    

df_work_order_product()

class df_work_order_employee(osv.osv):
    _name = "df.work.order.employee"
    _description = "Work Order Employees"
    
    _columns = {
        'employee_id':fields.many2one('hr.employee','Employee', required=True),
        'job_id':fields.many2one('hr.job','Job', required=True),
        'time' : fields.float('Time', required=True),
        'amount':fields.float('Amount',digits=(10,2),required=True),
        'order_id': fields.many2one('df.work.order', 'Work Order', 
                                    ondelete='cascade', required=True)
    }
    
    _sql_constraints = [('employee_job_uniq',
                          'unique(order_id, employee_id, job_id)',
                          'The employee and job combination of values must be unique in a work order.')]
    
    def onchange_employee_id(self, cr, uid, ids, employee_id, context=None):
        context= context or {};
        if employee_id:
            employee = self.pool.get('hr.employee').browse(cr, uid, 
                                                              employee_id, 
                                                              context=context)
            return {'value': {'job_id': employee.job_id.id}}
            
df_work_order_employee()

