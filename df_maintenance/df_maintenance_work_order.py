# -*- coding: utf-8 -*-

from osv import osv, fields
from tools.translate import _
import time
from datetime import datetime

class df_maintenance_failure_type(osv.osv):
    _name = 'df.maintenance.failure.type'
    _description = 'Failure types'
    _columns = {
        'name': fields.char('Name', size=64, required=True),
        'object_category_id': fields.many2one('df.resource.category', 
                                          'Object category', required=True,
                                           ondelete='cascade'),
    }
    _sql_constraints = [
        ('name_failure_type_uniq', 'unique(name, object_category_id)', 
         '''The name of the failure type must be unique per maintenance object category.'''),
    ]
    
df_maintenance_failure_type()

class df_maintenance_failure_cause(osv.osv):
    _name = 'df.maintenance.failure.cause'
    _description = 'Failure causes'
    _columns = {
        'name': fields.char('Name', size=64, required=True, select=True)
    }
    _sql_constraints = [
        ('name_failure_cause_uniq', 'unique(name)', 
         'The name of the failure cause must be unique.'),
    ]
    
df_maintenance_failure_cause()

class df_maintenance_work_order(osv.osv):
    _name = "df.maintenance.work.order"
    _description = "Work Order"
    _inherits = {'df.work.order': "work_order_id"}
    _rec_name= "order_no"

    def __update_values(self, cr, uid, vals, context):
        context= context or {};
        if ('object_id' in vals):
            obj = self.pool.get('df.maintenance.object').browse(cr, uid, 
                                           vals['object_id'], context=context)
            vals.update({'company_id': obj.company_id.id})
            vals.update({'local_id': obj.local_id.id})
    
    """def write(self, cr, uid, ids, vals, context=None):
        context= context or {};
        ots_vals = self.read(cr, uid, ids, ['state'], context=context)
        if (ots_vals[0]['state'] == 'open'):
            if ('date_end' in vals.keys()) and (vals['date_end']):
                vals['state']= 'toClose' 
            elif ('completion' in vals.keys()) and (vals['completion']):
                vals['state']= 'toClose'
        self.__update_values(cr, uid, vals, context)
        return super(df_maintenance_work_order, self).write(cr, uid, ids, vals,
                                                            context=context)"""

    def create(self, cr, uid, vals, context=None):
        context= context or {};
        self.__update_values(cr, uid, vals, context)
        return super(df_maintenance_work_order,self).create(cr, uid, vals, 
                                                            context)
    def unlink(self, cr, uid, ids, context=None):
        context= context or {};
        ots = self.read(cr, uid, ids, ['state','order_no'], context=context)
        for ot in ots:
            if ot['order_no']!= False:
                raise osv.except_osv(_('Invalid action.'), 
                                     _("""You can not delete this work order because it's not in draft state."""))
        super(df_maintenance_work_order, self).unlink(cr, uid, ids, context)
        return True

    
    _columns = {
        'work_order_id': fields.many2one('df.work.order', 'Work Order', 
                                         ondelete='cascade', required=True, 
                                         states={'draft':[('required',False)]}),
        'completion': fields.selection([('finished','Finished'), 
                                       ('unfinished','Unfinished'), 
                                       ('insolvable','Insolvable')],
                                       'Completion'),
        'work_type': fields.selection([('preventive','Preventive'), 
                                       ('corrective','Corrective'), 
                                       ('support','Support'), 
                                       ('upgrade','Upgrade')],
                                      'Work type', required=True, help="According the work type selection optional fields will be show in the work order."),
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance Object', required=True, 
                                     select=True),
        'category_tool_id': fields.related('object_id', 'category_tool_id',
                  relation="df.resource.category", string='Resource Category',
                           type="many2one", readonly=True),        
        'local_id': fields.many2one('df.local', 'Local', 
                                       readonly=True),
        'priority': fields.selection([('low','Low'), 
                                      ('normal','Normal'), 
                                      ('high','High')], 
                                     'Priority'),
        'state': fields.selection([('draft','Draft'),
                                   ('open','Open'),
                                   ('closed','Closed'),
                                   ('cancelled','Cancelled')],
                                  'State', required=True, readonly=True),
        'downtime': fields.float('Downtime'),        
        'hours': fields.float('Time Spent'),
        'verified_employee_id':fields.many2one('hr.employee','Verified By'),
        'failure_type_id': fields.many2one('df.maintenance.failure.type', 
                    'Failure type', domain="[('object_category_id','=',category_tool_id)]"),
        'failure_cause_id': fields.many2one('df.maintenance.failure.cause', 
                                            'Failure cause'),
        'nbr': fields.integer('# of Cases', readonly=True),
    }
    
    """ ('toClose','Pending for Closure'),"""
    
    _defaults = {
        'priority' : lambda *a: 'normal',
        'state' : lambda *a: 'draft',
        'nbr': lambda *a: 1,
    }
    
    def _check_can_close(self, cr, uid, ids):
        """
        Validate work order dates and completion fields.

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: list of ids of the work order objects

        @return: Returns True or False depending of the work orders validations
        """        
        errors = []
        orders = [ot for ot in self.browse(cr, uid, ids) if ot.state == 'closed']
        for order in orders:
            if not order.date_start or not order.date_end or \
               not order.completion:
                return False
        return True

    def _msg_state(self, cr, uid, ids, context):
        context= context or {};
        errors = []
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang']= user.context_lang
        orders = self.browse(cr, uid, ids)
        for order in orders:
            if not order.date_start:
                errors.append(_("- Must enter a value to the start date field."))
            if not order.date_end:
                errors.append(_("- Must enter a value to the end date field."))
            if not order.completion:
                errors.append(_("- Must select a value for the completion field."))
            if len(errors): 
                raise osv.except_osv(_("You cannot close work order [%s].") % \
                                     order.order_no, "\n".join(errors))
    
    _constraints = [
        (_check_can_close, _msg_state,['state'])
    ]
    
    """  def __warn_fields_for_closure(self, cr, uid, ids, this_field, other_field, context=None):
        ots_vals = self.read(cr, uid, ids, ['state'], context=context)
        if not other_field:
            if (ots_vals[0]['state'] == 'open') and (this_field):
                warning = {
                'title': _('Notice'),
                'message': _('Setting this field will set the work order to a state pending for closure. You still will be able to edit final details before finally closing the order.')
                }
                return {'warning': warning}
        return
               
    
    def onchange_completion(self, cr, uid, ids, date_fld, completion_fld, context=None):
        return self.__warn_fields_for_closure(cr, uid, ids, completion_fld, date_fld, context)
    
    def onchange_date_end(self, cr, uid, ids, date_fld, completion_fld, context=None):
        return self.__warn_fields_for_closure(cr, uid, ids, date_fld, completion_fld, context)"""
   
    def onchange_object_id(self, cr, uid, ids, object_id, context=None):
        context= context or {};
        if object_id:
            obj = self.pool.get('df.maintenance.object').browse(cr, uid, 
                                                              object_id, 
                                                              context=context)
            return {'value': {'company_id': obj.company_id.id, 
                              'local_id': obj.local_id.id}}

    def onchange_work_type(self, cr, uid, ids, work_type, context=None):
        if (work_type != 'corrective'):
            return {'value': {'failure_type_id': '', 
                              'failure_cause_id': ''}}

    def onchange_failure_type_id(self, cr, uid, ids, failure_type_id, 
                                 category_tool_id, context=None):
        context= context or {};
        if failure_type_id:
            ids = self.pool.get('df.maintenance.failure.type').search(cr, uid, 
                                  [('id','=',failure_type_id),
                                  ('object_category_id','=',category_tool_id)], 
                                  context=context, count=True)
            if ids==0:
                return {'value': {'failure_type_id': False}}
    
    def onchange_product_ids(self, cr, uid, ids, product_ids, labor_amount):        
        product_amount = 0.0
        for prod in product_ids:            
            if prod[0] == 0:
                product_amount += prod[2].get('product_qty', 0.0) * prod[2].get('price_unit', 0.0) 
            elif prod[0] == 1:
                product_amount += prod[2].get('product_qty', 0.0) * prod[2].get('price_unit', 0.0)
            elif prod[0] == 4:
                product = self.pool.get('df.work.order.product').browse(cr,uid, prod[1])
                product_amount +=  product.product_qty * product.price_unit
        total_amount = labor_amount + product_amount        
        self.write(cr, uid, ids, {'product_amount': product_amount, 'total_amount': total_amount})
        
        return {'value': {'product_amount': product_amount, 'total_amount': total_amount}}
    
    def onchange_employees_ids(self, cr, uid, ids, employee_ids, product_amount):        
        labor_amount = 0.0
        for empl in employee_ids:            
            if empl[0] == 0:
                labor_amount += empl[2].get('amount', 0.0)
            elif empl[0] == 1:
                labor_amount += empl[2].get('amount', 0.0)
            elif empl[0] == 4:
                employee = self.pool.get('df.work.order.employee').browse(cr,uid, empl[1])
                labor_amount +=  employee.amount
        total_amount = labor_amount + product_amount        
        self.write(cr, uid, ids, {'labor_amount': labor_amount, 'total_amount': total_amount})
        
        return {'value': {'labor_amount': labor_amount, 'total_amount': total_amount}}
                    
    def action_open(self, cr, uid, ids, context=None):
        """ Changes order state to open.
        @return: True
        """
        context= context or {};
        order_no = self.pool.get('ir.sequence').get(cr, uid,
                                                  'df.maintenance.work.order')
        for order in self.read(cr, uid, ids, ['date_start','id'], context=context):
            if not order['date_start']:
                date_start = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
                self.write(cr, uid, order['id'], {'date_start': date_start},
                   context=context)
        self.write(cr, uid, ids, {'state': 'open', 'order_no': order_no},
                   context=context)
        return True
    

    def action_close(self, cr, uid, ids, context=None):
        """ Changes order state to close.
        @return: True
        """
        context= context or {};
#        self._check_can_close(cr, uid, ids, context)
        self.write(cr, uid, ids, {'state': 'closed'}, context=context)
        return True

    def action_cancel(self, cr, uid, ids, context=None):
        """ Changes order state to cancel.
        @return: True
        """
        context= context or {};
        self.write(cr, uid, ids, {'state': 'cancelled'}, context=context)
        return True
    
df_maintenance_work_order()
