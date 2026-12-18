# -*- coding: utf-8 -*-
################################################################################
#
# Computerized maintenance management system (CMMS) module,
# Copyright (C) 
#    Nextma (http://www.nextma.com). All Right Reserved
#    2005 - 2011 Héonium (http://heonium.com). All Right Reserved
#
# CMMS module is free software: you can redistribute
# it and/or modify it under the terms of the Affero GNU General Public License
# as published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# CMMS module is distributed in the hope that it will
# be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the Affero GNU
# General Public License for more details.
#
# You should have received a copy of the Affero GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
###############################################################################
from osv import osv, fields
from datetime import date 
import operator
import tools
from datetime import datetime, date, timedelta
from openerp.addons.df_maintenance_preventive.df_maintenance_object import calc_next_execution_schedule, str_to_date 
from tools.translate import _

MONTHS = {1: 'january', 2: 'february', 3: 'march', 4: 'april', 5: 'may',
          6: 'june', 7: 'july', 8: 'august', 9: 'september', 10: 'october',
          11: 'november', 12: 'december'}

class df_resource_category(osv.osv):
    """Defines a resource category that can be included into a plan type."""
    
    _name = "df.resource.category"
    _description = "Resource category"
    _inherit = 'df.resource.category'

    _columns = {
        'plan_type_id': fields.many2one('df.maintenance.plan.type', 
                                      'Plan Type')
        }
    
df_resource_category()

class df_maintenance_plan_type(osv.osv):
    """Defines a plan type that groups several resource categories."""
    
    _name = 'df.maintenance.plan.type'
    _description = 'Maintenance Plan Types'
    _columns = {
        'name': fields.char('Name', size=64, required=True, select=True),
        'object_category_ids': fields.one2many('df.resource.category', 
                              'plan_type_id', 'Maintenance Object Categories')
    } 
    _sql_constraints = [
        ('name_plan_type_uniq', 'unique(name)', 
         '''The name of the plan type must be unique.'''),
    ]
    
df_maintenance_plan_type()

class df_maintenance_plan(osv.osv):
    """Defines a maintenance plan that includes the materials and human resources needed in order to
       execute the maintenance. This plan is defined in an specific period.
    """
    _name = 'df.maintenance.plan'
    _description = 'Maintenance Plan'
    
    def _check_year(self, cr, uid, ids, context=None):
        """ Checks that year provided has to be larger or equal that actual year.
        :rtype: True
        """    
        context= context or {};
        for plan in self.browse(cr, uid, ids, context):
            if plan.year < date.today().year:
                return False
        return True
    
    def _msg_year(self, cr, uid, ids, context=None):
        raise osv.except_osv(_('Error occurred while validating the field(s)'), _('Year value must be greater than or equal than current year.'))
    
    _columns = {
        'name': fields.char('Name', size=64, required=True, select=True),               
        'period': fields.selection([('annual','Annual'), 
                                    ('monthly','Monthly')],
                                     'Period', required=True),
        'year': fields.integer('Year', required=True),        
        'month':fields.selection([('01','January'), ('02','February'), \
                                  ('03','March'), ('04','April'), \
                                  ('05','May'), ('06','June'), \
                                  ('07','July'), ('08','August'), \
                                  ('09','September'), ('10','October'), \
                                  ('11','November'), ('12','December')], \
                                 'Month'),
        'state': fields.selection([('draft','Draft'), 
                                   ('approve_pending','Pending to Approve'),
                                   ('approved','Approved'),
                                   ('cancelled','Cancelled')],
                                    'State', required=True),
        'company_id': fields.many2one('res.company', 'Company', required=True),          
        'plan_type_id': fields.many2one('df.maintenance.plan.type', \
                                        string='Plan Type', required=True,
                                        help="Plan Type allow you to group maintenance object by some categories for planning."),
        'calendar_view_ids': 
                   fields.one2many('df.maintenance.plan.calendar.view', 
                                            'plan_id', 'Calendars'),        
        'product_view_ids': fields.one2many('df.maintenance.plan.product.view', 
                                            'plan_id', 'Products'),
        'employee_view_ids': 
                      fields.one2many('df.maintenance.plan.employee.view', 
                                            'plan_id', 'Labor')          
    }
    
    _defaults = {        
        'state' : lambda *a: 'draft',
        'company_id': lambda s, cr, uid, c: s.pool.get('res.company')._company_default_get(cr, uid, 'account.account', context=c)        
    }
    
    _sql_constraints = [ 
        ('validate_year_up', 'CHECK (year < 9999)',
            'The year is invalid!'),
    ]
    
    #This constrain must be eliminated due to is very restrictive with the examples data
    #_constraints = [(_check_year, _msg_year, ['year'])]
    
      
    def unlink(self, cr, uid, ids, context=None):
        context= context or {};
        plans = self.read(cr, uid, ids, ['state'], context=context)
        for plan in plans:
            if plan['state'] != 'draft' and plan['state'] != 'cancelled':
                raise osv.except_osv(_('Invalid action.'), 
                                     _("""You can not delete this plan because it's not in draft or cancelled state."""))
        super(df_maintenance_plan, self).unlink(cr, uid, ids, context)
        return True
        
    
    def check_report(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = self.read(cr, uid, ids)[0]
        datas = {
            'ids': ids,
            'model': 'df.maintenance.plan',
            'form': data
                }
        report_dict = {
           'type': 'ir.actions.report.xml',
           'datas': datas,
           }
        if data['period'] =='monthly':
            report_dict.update({'report_name': 'Monthly_Maintenance_Plan'})
        elif data['period'] =='annual': 
            report_dict.update({'report_name': 'Annual_Maintenance_Plan'})   
        return report_dict
    
    def show_material_report(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = self.read(cr, uid, ids)[0]
        datas = {
            'ids': ids,
            'model': 'df.maintenance.plan',
            'form': data
                }
        report_dict = {
           'type': 'ir.actions.report.xml',
           'datas': datas,
           }
        report_dict.update({'report_name': 'Maintenance_Material_Needs'})   
        return report_dict
    
    def show_labor_report(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = self.read(cr, uid, ids)[0]
        datas = {
            'ids': ids,
            'model': 'df.maintenance.plan',
            'form': data
                }
        report_dict = {
           'type': 'ir.actions.report.xml',
           'datas': datas,
           }
        report_dict.update({'report_name': 'Maintenance_Labor_Needs'})   
        return report_dict

    def action_draft(self, cr, uid, ids, context=None):
        """ Changes plan state to Draft.
        :rtype: True
        """
        context= context or {};
        self.write(cr, uid, ids, {'state': 'draft'}, context=context)
        return True
    
    def action_approve_pending(self, cr, uid, ids, context=None):
        """ Changes plan state to Pending to Approve.
        :rtype: True
        """
        context= context or {};        
        self.write(cr, uid, ids, {'state': 'approve_pending'}, context=context)
        return True
    
    def action_approve(self, cr, uid, ids, context=None):
        """ Changes plan state to Approve.
        :rtype: True
        """
        context= context or {};
        self.write(cr, uid, ids, {'state': 'approved'}, context=context)
        return True

    def action_cancel(self, cr, uid, ids, context=None):
        """ Changes plan state to cancel.
        :rtype: True
        """
        context= context or {};
        self.write(cr, uid, ids, {'state': 'cancelled'}, context=context)
        return True
    
    def select_object(self, cr, uid, ids, context=None):
        """ Returns all maintenance objects which are included into the plan.       
        :rtype: dict
        """    
                
        context= context or {};
        plan_type_id = context and context.get('plan_type_id', False)         
        resource_category_obj = self.pool.get('df.resource.category') 
        object_category_ids = resource_category_obj.search(cr, uid, 
                                        [('plan_type_id', '=', plan_type_id)])
        initialize_shedule = False
        for category_id in object_category_ids:                    
            shedule_ids = self.pool.get('df.maintenance.schedule').search(cr, uid, 
                                        [('category_tool_id', '=', category_id )])
            if shedule_ids:
                initialize_shedule = True
             
        if(object_category_ids): 
            if(initialize_shedule):       
                return {
                    'name': _('Select objects to plan'),
                    'view_type': 'form',
                    'view_mode': 'form',
                    'res_model': 'df.maintenance.plan.objects',            
                    'type': 'ir.actions.act_window',
                    'target': 'new',
                    'context': context
                }
            else:
                raise osv.except_osv("Error",_("""There are no associated Schedules for Maintenance Objects Plan Type selected."""))
        else: 
            raise osv.except_osv("Error",_("""There are no associated Maintenance Objects Plan Type selected."""))
     
    def get_resources_by_intervention(self, cr, uid, intervention_id, context=None, 
                                     resources_dict = None):
        """ Returns all resources that are associated to the intervention provided.
        :param intervention_id: The ID of the intervention
        :rtype: dict
        """        
        context = context or {};
        if resources_dict == None:
            resources_dict = {'products' : {},
                              'jobs' : {}}
        intervention_pool = self.pool.get('df.maintenance.intervention') 
        intervention = intervention_pool.browse(cr, uid, 
                                    intervention_id, context)
        for product in intervention.product_ids:
            if not product.product_id.id in resources_dict['products']:
                resources_dict['products'][product.product_id.id] = {                    
                    'product_id':product.product_id.id, 
                    'uom_id':product.uom_id.id, 
                    'product_qty':product.quantity, 
                    'price_unit':product.product_id.standard_price}
            else:
                resources_dict['products'][product.product_id.id]['product_qty'] += product.quantity
        for job in intervention.job_ids:
            if not job.job_id.id in resources_dict['jobs']:
                resources_dict['jobs'][job.job_id.id] = {                    
                    'job_id':job.job_id.id, 
                    'time':job.time}
            else:
                resources_dict['jobs'][job.job_id.id]['time'] += job.time
        included_ids = intervention_pool._get_includes_by_id(cr, uid, 
                                intervention_id, False, True, context)
        if len(included_ids) > 0:
            self.get_resources_by_intervention(cr, uid, included_ids[0], context, resources_dict)
        return resources_dict
    
    def get_object_schedule(self, cr, uid, object, context):
        """ Returns the schedule for each maintenance object which are included into the plan.       
        :rtype: dict
        """
        
        udc_dia = {'day': 1, 'week': 7, 'month': 30, 'year': 365}
        object_pool = self.pool.get('df.maintenance.object')
        schedule_values = {}
        regimen = object.regimen
        average_value = object.average_value
        intervention_pool = self.pool.get('df.maintenance.intervention') 
        for schedule in object.schedule_ids:
            frequency = 0
            uom_calendar = object.maintenance_template_id.uom_calendar
            if regimen == 'calendar':
                frequency = schedule.frequency_schedule
                next_execution = schedule.next_execution_schedule
            elif regimen == 'reading':
                frequency = schedule.reading_frequency/average_value
                uom_calendar = 'day'
                next_execution = schedule.next_reading_date             
            elif regimen == 'both':
                frequency_calendar = schedule.frequency_schedule \
                                                      * udc_dia[uom_calendar]
                frequency_reading = schedule.reading_frequency/average_value
                if frequency_calendar > frequency_reading:    
                    frequency = frequency_reading
                    uom_calendar = 'day'
                else:
                    frequency = schedule.frequency_schedule
                next_execution = schedule.next_reading_date    
                if next_execution >= schedule.next_execution_schedule:
                    next_execution = schedule.next_execution_schedule
            
            included_ids = intervention_pool._get_includes_by_id(cr, uid, 
                                    schedule.intervention_id.id, False, False,
                                    context)
            includes_ids = intervention_pool._get_includes_by_id(cr, uid, 
                                    schedule.intervention_id.id, False, True,
                                    context)
            resources = self.get_resources_by_intervention(cr, uid, 
                                    schedule.intervention_id.id, context)
            
            schedule_values[schedule.intervention_id.id] = {
                            'intervention_id': schedule.intervention_id.id,
                            'products': resources['products'],
                            'jobs': resources['jobs'],                              
                            'frequency': frequency,
                            'uom_calendar': uom_calendar,
                            'next_execution': str_to_date(next_execution),
                            'included': included_ids,
                            'includes': includes_ids}                  
        return schedule_values 
    

    def calculate_products(self, cr, uid, context, plan, object, schedule):
        """Calculates and returns the needed products for the plan """
        
        product_pool = self.pool.get('df.maintenance.plan.product')
        values = {} 
        for product in schedule['products'].values():                
            values = {
                'plan_id':plan.id, 
                'object_id':object.id, 
                'intervention_id':schedule['intervention_id'], 
                'product_id':product['product_id'], 
                'uom_id':product['uom_id'], 
                'product_qty':product['product_qty'], 
                'price_unit':product['price_unit']
            }
        if len(values) > 0: 
            product_pool.create(cr, uid, values, context) 


    def calculate_jobs(self, cr, uid, context, plan, object, schedule):
        """Returns the jobs for the plan """
         
        job_pool = self.pool.get('df.maintenance.plan.employee')
        values = {} 
        for job in schedule['jobs'].values():                
            values = {
                'plan_id':plan.id,
                'object_id':object.id,  
                'intervention_id':schedule['intervention_id'], 
                'job_id':job['job_id'], 
                'time':job['time']
            }
        if len(values) > 0:    
            job_pool.create(cr, uid, values, context)

    def check_objects(self, cr, uid, plan_id, object_ids, context=None):
        context= context or {};        
        calendar_pool = self.pool.get('df.maintenance.plan.calendar')
        product_pool = self.pool.get('df.maintenance.plan.product')
        job_pool = self.pool.get('df.maintenance.plan.employee')
        calendar_ids = calendar_pool.search(cr, uid, 
                                  [('plan_id.id','=', plan_id),
                                   ('object_id.id','in', object_ids)], 
                                    context = context)
        product_ids = product_pool.search(cr, uid, 
                                  [('plan_id.id','=', plan_id),
                                   ('object_id.id','in', object_ids)], 
                                    context = context)
        job_ids = job_pool.search(cr, uid, 
                                  [('plan_id.id','=', plan_id),
                                   ('object_id.id','in', object_ids)], 
                                    context = context)
        if(object_ids):
            calendar_pool.unlink(cr, uid, calendar_ids, context)
            product_pool.unlink(cr, uid, product_ids, context)
            job_pool.unlink(cr, uid, job_ids, context)
        return True
    
    def create_plan(self, cr, uid, plan_id, object_ids, context):
        """ Create the plan for the specified maintenance objects in the period specified.       
        :rtype: dict
        """  
        
        def compare_intervention(x, y):
            if x['next_execution'] <= y['next_execution']:
                menor = x
                mayor = y    
            else:
                menor = y    
                mayor = x    
            res = menor
            next_execution = calc_next_execution_schedule(
                                   menor['next_execution'],
                                   menor['frequency']/2, menor['uom_calendar'])
            if menor['intervention_id'] in mayor['includes'] and \
               next_execution >= mayor['next_execution']:
                mayor['next_execution']= menor['next_execution']  
                res = mayor
            return res
        
        calendar_pool = self.pool.get('df.maintenance.plan.calendar')
        object_pool = self.pool.get('df.maintenance.object')        
        plan = self.browse(cr, uid, plan_id, context = context)
        
        cr.execute('''SELECT c.intervention_id FROM df_maintenance_plan_calendar c                  
                   WHERE c.plan_id = %s GROUP BY c.intervention_id'''%(plan.id))
        data = cr.fetchall()  
        interventions = [x[0] for x in data]
        
        year = plan.year 
        if year<=0: 
            raise osv.except_osv("Error occurred while validating the field(s) ",
                                 _('''Year values must be bigger than zero.'''))        
        date_start = date(year, 1, 1)
        date_end = date(year+1, 1, 1) 
        if plan.period == 'monthly':
            month = int(plan.month) 
            date_start = date(year, month, 1)
            if month == 12: 
                year+=1 
            date_end = date(year, month+1, 1)  
        cr.execute('''SELECT c.object_id FROM df_maintenance_plan_calendar c                  
                   WHERE c.plan_id = %s GROUP BY c.object_id'''%(plan.id))
        data = cr.fetchall()  
        object_plan_ids = [x[0] for x in data]        
              
        for object in object_pool.browse(cr, uid, object_ids, 
                                                        context = context): 
            if (object.id not in object_plan_ids):
                
                schedule_values = self.get_object_schedule(cr, uid, object, context)
                while True:                
                    schedule = reduce(compare_intervention, 
                                                         schedule_values.values())
                    if schedule['next_execution'] >= date_end:
                        break
                    values = {'intervention_id': schedule['intervention_id'],
                              'object_id': object.id,
                              'date': schedule['next_execution'],
                              'plan_id': plan.id}
                    if schedule['next_execution'] >= date_start:
                        calendar_id = calendar_pool.create(cr, uid, values, context)
                        
                        if schedule['intervention_id'] not in interventions:                            
                            interventions.append(schedule['intervention_id'])
                            self.calculate_products(cr, uid, context, plan, object, schedule)
                            self.calculate_jobs(cr, uid, context, plan, object, schedule) 
                            
                    next_execution = schedule['next_execution']
                    schedule['next_execution'] = calc_next_execution_schedule(
                                                    next_execution,
                                                    schedule['frequency'], 
                                                    schedule['uom_calendar'])
                    for intervention_id in schedule['includes']:
                        if intervention_id in schedule_values:                        
                            schedule = schedule_values[intervention_id]
                            schedule['next_execution'] = calc_next_execution_schedule(
                                                            next_execution,
                                                            schedule['frequency'], 
                                                            schedule['uom_calendar'])
        
                
df_maintenance_plan()

class df_maintenance_plan_calendar(osv.osv):
    """Defines the calendar of the plan."""
    
    _name = "df.maintenance.plan.calendar"
    _description = "Maintenance plan calendar"
    _columns = {
        'date': fields.date('Date'),        
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance Object', 
                                     ondelete='cascade', required=True),        
        'intervention_id': fields.many2one('df.maintenance.intervention', 
                                     'Maintenance Intervention', 
                                     ondelete='cascade', required=True, readonly=True),          
        'plan_id': fields.many2one('df.maintenance.plan', 'Plan', 
                                     ondelete='cascade', required=True)        
    }
       
df_maintenance_plan_calendar()

class df_maintenance_plan_calendar_view(osv.osv):
    """Defines the view of the calendar of the plan. It shows the plan for
       each object in the different months of the selected year
    """
    
    _name = "df.maintenance.plan.calendar.view"
    _auto = False
    _description = "Maintenance plan calendar"
    
    def _calc_calendar(self, cr, uid, ids, field_name, arg, context= None):
        """Calculates and returns the plan of every month"""
        
        if context is None:
          context = {}
        result={}  
        
        calendar_pool = self.pool.get('df.maintenance.plan.calendar') 
        for calendar_view in self.browse(cr,uid, ids, context=context):
                            
            calendar_ids = calendar_pool.search(cr,uid,
                                [('object_id','=',calendar_view.object_id.id),
                                 ('plan_id','=',calendar_view.plan_id.id)])  
            values = {'january':"", 'february':"", 'march':"", 'april':"", 'may':"",
                 'june':"",'july':"", 'august':"", 'september':"", 'october':"",
                 'november':"", 'december':""}         
            for calendar in calendar_pool.browse(cr,uid, calendar_ids, 
                                                            context=context):                
                calendar_date = str_to_date(calendar.date)                
                intervention= calendar.intervention_id.abbreviation
                values[MONTHS[calendar_date.month]]+="%s-%s \n" %(intervention, 
                                                            calendar_date.day)
            result[calendar_view.id]= values            
        return result 
    
    _columns = {        
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance Object', 
                                     ondelete='cascade', required=True), 
        'plan_id': fields.many2one('df.maintenance.plan', 'Plan', 
                                     ondelete='cascade', required=True),
        'january': fields.function(_calc_calendar, method=True, type="char", \
                                   string='January', multi='calc_calendar'),
        'february': fields.function(_calc_calendar, method=True, type="char", \
                                    string='February', multi='calc_calendar'),
        'march': fields.function(_calc_calendar, method=True, type="char", \
                                 string='March', multi='calc_calendar'),
        'april': fields.function(_calc_calendar, method=True, type="char", \
                                 string='April', multi='calc_calendar'),
        'may': fields.function(_calc_calendar, method=True, type="char", \
                               string='May', multi='calc_calendar'),
        'june': fields.function(_calc_calendar, method=True, type="char", \
                                string='June', multi='calc_calendar'),
        'july': fields.function(_calc_calendar, method=True, type="char", \
                                string='July', multi='calc_calendar'),
        'august': fields.function(_calc_calendar, method=True, type="char", \
                                  string='August', multi='calc_calendar'),
        'september': fields.function(_calc_calendar, method=True, type="char",\
                                     string='September', multi='calc_calendar'),
        'october': fields.function(_calc_calendar, method=True, type="char", \
                                   string='October', multi='calc_calendar'),
        'november': fields.function(_calc_calendar, method=True, type="char", \
                                    string='November', multi='calc_calendar'),
        'december': fields.function(_calc_calendar, method=True, type="char", \
                                    string='December', multi='calc_calendar')        
    }
    
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'df_maintenance_plan_calendar_view')
        cr.execute("""
            create or replace view df_maintenance_plan_calendar_view as (
                select
                    min(c.id) as id,
                    c.object_id,
                    c.plan_id
                from df_maintenance_plan_calendar c
                group by
                    c.object_id,
                    c.plan_id
            )
        """)
   
    def unlink(self, cr, uid, ids, context=None):
       calendar_pool = self.pool.get('df.maintenance.plan.calendar') 
       for calendar_view in self.browse(cr,uid, ids, context=context):                            
            calendar_ids = calendar_pool.search(cr,uid,
                                [('object_id','=',calendar_view.object_id.id),
                                 ('plan_id','=',calendar_view.plan_id.id)])
            calendar_pool.unlink(cr, uid, calendar_ids, context)
       return True  
df_maintenance_plan_calendar_view()

class df_maintenance_plan_product(osv.osv):
    """Defines the products and materials needed for the plan."""
    
    _name = "df.maintenance.plan.product"
    _description = "Maintenance plan products"
    
    def _amount_product(self, cr, uid, ids, field_name, arg, context):
        context= context or {};
        res = {}
        for product in self.browse(cr, uid, ids):
            res[product.id] = product.price_unit * product.product_qty
        return res  
    
    _columns = {        
        'product_id': fields.many2one('product.product', 'Product'),        
        'uom_id': fields.many2one('product.uom', 'Product UOM'),
        'product_qty': fields.float('Product Qty'),
        'price_unit': fields.float('Unit Price', digits=(10,2)),
        'amount':fields.function(_amount_product, method=True, string='Amount', 
                                 type="float", digits=(10,2), store=True), 
        'intervention_id': fields.many2one('df.maintenance.intervention', 
                            'Intervention', ondelete='cascade', required=True),
        'plan_id': fields.many2one('df.maintenance.plan', 
                                'Plan', ondelete='cascade', required=True),
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance Object', 
                                     ondelete='cascade')        
    } 
    
df_maintenance_plan_product()

class df_maintenance_plan_product_view(osv.osv):
    """Defines the view of the needed products of the plan. It shows the attributes
       of the products like price, unit of measure and quantity.
    """
    
    _name = "df.maintenance.plan.product.view"
    _auto = False
    _description = "Maintenance plan product" 
    
    def _calc_product(self, cr, uid, ids, field_name, arg, context= None):
        """Calculates the needed products for the maintenance plan.
        :rtype:dict
        """
        
        if context is None:
          context = {}
        result={}          
        for product_view in self.browse(cr,uid, ids, context=context):                
            cr.execute('''SELECT p.id, p.product_id, p.product_qty, c.date 
                   FROM df_maintenance_plan_product p
                   INNER JOIN df_maintenance_plan_calendar c on (p.calendar_id = c.id)                   
                   WHERE product_id = %s'''%(product_view.product_id.id))
            record_ids = cr.fetchall()
            values={'january':0, 'february':0, 'march':0, 'april':0, 'may':0,
                 'june':0,'july':0, 'august':0, 'september':0, 'october':0,
                 'november':0, 'december':0}                       
            for product in record_ids:
                calendar_date = str_to_date(product[3]) 
                values[MONTHS[calendar_date.month]]+=product[2]
            result[product_view.id]= values            
        return result
    
    def open_material_detail(self, cr, uid, ids, context=None):        
        context = context or {} 
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        
        result = mod_obj.get_object_reference(cr, uid, 
                                  'df_maintenance_plan', 
                                  'df_action_maintenance_plan_materials_form')
        id = result and result[1] or False
        result = act_obj.read(cr, uid, [id], context=context)[0]
        result['context'] = context
        result['res_id'] = int(ids[0])
        
        return result
    
    _columns = {        
        'product_id': fields.many2one('product.product', 'Product'),
        'uom_id': fields.many2one('product.uom', 'Product UOM'),
        'product_qty': fields.float('Product Qty'),
        'price_unit': fields.float('Unit Price', digits=(10,2)),
        'amount':fields.float('Amount', digits=(10,2)),
        'plan_id': fields.many2one('df.maintenance.plan', 'Plan', 
                                     ondelete='cascade', required=True),
        'january': fields.float('January'),
        'february': fields.float('February'),
        'march': fields.float('March'),
        'april': fields.float('April'),
        'may': fields.float('May'),
        'june': fields.float('June'),
        'july': fields.float('July'),
        'august': fields.float('August'),
        'september': fields.float('September'),
        'october': fields.float('October'),
        'november': fields.float('November'),
        'december': fields.float('December')             
    } 
    
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'df_maintenance_plan_product_view')
        cr.execute("""
            create or replace view df_maintenance_plan_product_view as (
                select
                    min(p.id) as id,
                    p.product_id,
                    p.uom_id,
                    sum(p.product_qty) as product_qty,
                    p.price_unit, 
                    sum(p.amount) as amount,                                       
                    c.plan_id,
                    SUM(CASE WHEN extract(month from c.date) = 1 THEN p."product_qty" ELSE 0 END) AS january,
                    SUM(CASE WHEN extract(month from c.date) = 2 THEN p."product_qty" ELSE 0 END) AS february,
                    SUM(CASE WHEN extract(month from c.date) = 3 THEN p."product_qty" ELSE 0 END) AS march,
                    SUM(CASE WHEN extract(month from c.date) = 4 THEN p."product_qty" ELSE 0 END) AS april,
                    SUM(CASE WHEN extract(month from c.date) = 5 THEN p."product_qty" ELSE 0 END) AS may,
                    SUM(CASE WHEN extract(month from c.date) = 6 THEN p."product_qty" ELSE 0 END) AS june,
                    SUM(CASE WHEN extract(month from c.date) = 7 THEN p."product_qty" ELSE 0 END) AS july,
                    SUM(CASE WHEN extract(month from c.date) = 8 THEN p."product_qty" ELSE 0 END) AS august,
                    SUM(CASE WHEN extract(month from c.date) = 9 THEN p."product_qty" ELSE 0 END) AS september,
                    SUM(CASE WHEN extract(month from c.date) = 10 THEN p."product_qty" ELSE 0 END) AS october,
                    SUM(CASE WHEN extract(month from c.date) = 11 THEN p."product_qty" ELSE 0 END) AS november,
                    SUM(CASE WHEN extract(month from c.date) = 12 THEN p."product_qty" ELSE 0 END) AS december
                from df_maintenance_plan_product p, 
                     df_maintenance_plan_calendar c
                where c.intervention_id = p.intervention_id AND c.plan_id = p.plan_id     
                group by
                    p.product_id,
                    p.uom_id,
                    p.price_unit,
                    c.plan_id
            )
        """)
   
df_maintenance_plan_product_view()

class df_maintenance_plan_employee(osv.osv):
    """Defines the needed jobs for the plan."""
    
    _name = "df.maintenance.plan.employee"
    _description = "Maintenance plan employee"    
    
    _columns = {   
        'time': fields.float('Time', required=True),        
        'job_id':fields.many2one('hr.job','Job', required=True),
        'intervention_id': fields.many2one('df.maintenance.intervention', 
                            'Intervention', ondelete='cascade', required=True),
        'plan_id': fields.many2one('df.maintenance.plan', 
                                'Plan', ondelete='cascade', required=True),
        'object_id': fields.many2one('df.maintenance.object', 
                                     'Maintenance Object', 
                                     ondelete='cascade')        
    }
    
df_maintenance_plan_employee()


class df_maintenance_plan_employee_view(osv.osv):
    """Defines the view of the needed jobs for the plan."""
    
    _name = "df.maintenance.plan.employee.view"
    _auto = False
    _description = "Maintenance plan employee"
    
    def open_employee_detail(self, cr, uid, ids, context=None):        
        context = context or {} 
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        
        result = mod_obj.get_object_reference(cr, uid, 
                                  'df_maintenance_plan', 
                                  'df_action_maintenance_plan_jobs_form')
        id = result and result[1] or False
        result = act_obj.read(cr, uid, [id], context=context)[0]
        result['context'] = context
        result['res_id'] = int(ids[0])
        
        return result 
    
    _columns = {        
        'time': fields.float('Time', required=True),
        'job_id':fields.many2one('hr.job','Job', required=True),
        'plan_id': fields.many2one('df.maintenance.plan', 'Plan', 
                                     ondelete='cascade', required=True),
        'january': fields.float('January'),
        'february': fields.float('February'),
        'march': fields.float('March'),
        'april': fields.float('April'),
        'may': fields.float('May'),
        'june': fields.float('June'),
        'july': fields.float('July'),
        'august': fields.float('August'),
        'september': fields.float('September'),
        'october': fields.float('October'),
        'november': fields.float('November'),
        'december': fields.float('December')               
    }
    
    def init(self, cr):
        tools.sql.drop_view_if_exists(cr, 'df_maintenance_plan_employee_view')
        cr.execute("""
            create or replace view df_maintenance_plan_employee_view as (
                SELECT p.plan_id, e.job_id,
                       min(p.id) as id, 
                       SUM(e.time) as time, 
                       SUM(CASE WHEN extract(month from p.date) = 1 THEN e."time" ELSE 0 END) AS january,
                       SUM(CASE WHEN extract(month from p.date) = 2 THEN e."time" ELSE 0 END) AS february,
                       SUM(CASE WHEN extract(month from p.date) = 3 THEN e."time" ELSE 0 END) AS march,
                       SUM(CASE WHEN extract(month from p.date) = 4 THEN e."time" ELSE 0 END) AS april,
                       SUM(CASE WHEN extract(month from p.date) = 5 THEN e."time" ELSE 0 END) AS may,
                       SUM(CASE WHEN extract(month from p.date) = 6 THEN e."time" ELSE 0 END) AS june,
                       SUM(CASE WHEN extract(month from p.date) = 7 THEN e."time" ELSE 0 END) AS july,
                       SUM(CASE WHEN extract(month from p.date) = 8 THEN e."time" ELSE 0 END) AS august,
                       SUM(CASE WHEN extract(month from p.date) = 9 THEN e."time" ELSE 0 END) AS september,
                       SUM(CASE WHEN extract(month from p.date) = 10 THEN e."time" ELSE 0 END) AS october,
                       SUM(CASE WHEN extract(month from p.date) = 11 THEN e."time" ELSE 0 END) AS november,
                       SUM(CASE WHEN extract(month from p.date) = 12 THEN e."time" ELSE 0 END) AS december
                FROM 
                       df_maintenance_plan_calendar p, 
                       df_maintenance_plan_employee e
                WHERE 
                       e.intervention_id = p.intervention_id AND e.plan_id = p.plan_id     
                GROUP BY   
                       p.plan_id, 
                       e.job_id

            )
        """) 
   
df_maintenance_plan_employee_view()
