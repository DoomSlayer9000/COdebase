# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
import addons
import time
import datetime
from datetime import date, timedelta
import decimal_precision as dp


#plam mensual de consumo por actividad
class df_energy_planning_monthly_plan(osv.osv):
    _name = 'df.energy.planning.monthly.plan'
    _columns = {
            'year': fields.char('Year', size=4, required=True),
            'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month', required=True),
            'type_id': fields.many2one('df.energy.type', 'Energy source type', ondelete='restrict', required=True),
            'activity_id':fields.many2one('df.energy.activities.company', 'Activity', required=True),
            'activity_plan': fields.float('Activity level plan', required=True, digits=(16,3), states={'save':[('readonly',True)]}), 
            'consume_plan': fields.float('Consumption plan', required=True, digits=(16,3), states={'save':[('readonly',True)]}), 
            'company_id': fields.many2one('res.company', 'Company',select=1),
            'state': fields.selection([('new','New'), ('save','Save')], 'State', readonly=True),
    }
    _defaults = {
            'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.energy.magnetic.card', context=c),
            'month': lambda *a: datetime.date.today().month,
            'year': lambda *a: datetime.date.today().year,
            'state': 'new',
    }
      
    _sql_constraints = [('uniq','unique(company_id, year, month, type_id, activity_id)', 'Company, year, month, activity and energy source must be unique!')] 
    
    
    def onchange_year(self, cr, uid, ids, year, context=None):
        if len(str(year)) != 4 or int(year) < 2000 :
            raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
    
    def _check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['activity_plan','consume_plan' ])
        if value['activity_plan'] <= 0 or value['consume_plan'] <= 0:
            return False
        return True
    
    
    _constraints = [
        (_check_value, 'Error! Plans of activity level and consumption must be greater than zero.', ['activity_plan','consume_plan' ]),
    ]       
    
    def write(self, cr, uid, ids, vals, context=None):        
        res = {} 
        if vals.has_key('year'):
            if len(str(vals['year'])) != 4 or int(vals['year']) < 2000 :
                raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
        
        res = super(df_energy_planning_monthly_plan, self).write(cr, uid, vals, context)
           
        return res
    
    def create(self, cr, uid, vals, context=None):        
        if len(str(vals['year'])) != 4 or int(vals['year']) < 2000 :
            raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
        
        vals.update({'state':'save'})
        res = super(df_energy_planning_monthly_plan, self).create(cr, uid, vals, context)
           
        return res
      
df_energy_planning_monthly_plan() 

#------------------------------------------------------------------------------------------------
 
#Real mensual de nivel de actividad
class df_energy_planning_monthly_real(osv.osv):
    _name = 'df.energy.planning.monthly.real'
    _columns = {
            'year': fields.char('Year', size=4, required=True),
            'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month', required=True),
            'type_id': fields.many2one('df.energy.type', 'Energy source type', ondelete='restrict', required=True),
            'activity_id':fields.many2one('df.energy.activities.company', 'Activity', required=True),
            'activity_real': fields.float('Activity level real', required=True, digits=(16,3), states={'save':[('readonly',True)]}),
            'company_id': fields.many2one('res.company', 'Company',select=1), 
            'state': fields.selection([('new','New'), ('save','Save')], 'State', readonly=True),
      }
    
    _defaults = {
            'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.energy.magnetic.card', context=c), 
            'month': lambda *a: datetime.date.today().month,
            'year': lambda *a: datetime.date.today().year,
            'state': 'new',
    }
    
    def create(self, cr, uid, vals, context=None):        
        if len(str(vals['year'])) != 4 or int(vals['year']) < 2000 :
            raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
        
        vals.update({'state':'save'})
        res = super(df_energy_planning_monthly_real, self).create(cr, uid, vals, context)
           
        return res  
    
    def write(self, cr, uid, ids, vals, context=None):        
        res = {} 
        if vals.has_key('year'):
            if len(str(vals['year'])) != 4 or int(vals['year']) < 2000 :
                raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
        
        res = super(df_energy_planning_monthly_real, self).write(cr, uid, vals, context)
           
        return res
    
    def onchange_key(self, cr, uid, ids, year, month, type_id, activity_id, context=None):
        
        data = {}

        if year:
            if len(str(year)) != 4 or year < 2000 :
                raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
        
        if year and month and type_id and activity_id:
            date_start =  date(int(year),month, int("01"))
            if month == 12:
                date_end = date(int(year) + 1,int("01") , int("01"))
            else:
                date_end = date(int(year), month + 1 , int("01")) 
            date_end = date_end + datetime.timedelta(days=-1)
            
            sql = """select coalesce(sum(total_kilometers),0)/1000 as km 
                     from (select fleet_vehicle.activity_id,
                             (select df_energy_magnetic_card.energy_source_id
                              from df_magnetic_card_consume_line
                              JOIN df_magnetic_card_consume ON df_magnetic_card_consume_line. consume_id =  df_magnetic_card_consume.id
                              JOIN df_energy_magnetic_card ON df_magnetic_card_consume.magnetic_card_id=  df_energy_magnetic_card.magnetic_card_id
                              /*JOIN df_energy_card_change_energy ON df_magnetic_card_consume.magnetic_card_id = df_energy_card_change_energy.magnetic_card_id 
                                   AND df_energy_card_change_energy.date = 
                                         (( SELECT max(df_energy_card_change_energy.date) AS max
                                            FROM df_energy_card_change_energy
                                            WHERE df_magnetic_card_consume.magnetic_card_id = df_energy_card_change_energy.magnetic_card_id 
                                                   AND df_magnetic_card_consume.date >= df_energy_card_change_energy.date))  */                              
                              where df_magnetic_card_consume_line.vehicle_id = df_energy_transport_routing_sheet.vehicle_id and
                                    (df_magnetic_card_consume.date between '""" + str(date_start) + """'::date  and ( '""" +  str(date_end) + """'::date  
                                       + interval '23 hours' + interval '59 minutes'))
                              limit 1)   as energy_source_id, 
                              total_kilometers
                           from df_energy_transport_routing_sheet
                           inner join fleet_vehicle on df_energy_transport_routing_sheet.vehicle_id = fleet_vehicle.id
                           where /*fleet_vehicle.company_id =  +  $1 + and */ (df_energy_transport_routing_sheet.delivery_date 
                                between '""" + str(date_start) + """'::date and  ('""" +  str(date_end) + """'::date + interval '23 hours' + interval '59 minutes'))
                                and fleet_vehicle.activity_id is not null 
                          ) as princ
                     inner join df_energy_source on princ.energy_source_id = df_energy_source.id
                     where activity_id = """ + str(activity_id) + """ and type_id = """ + str(type_id) +  """
                     group by  activity_id, type_id """
 
            cr.execute(sql)
            data = cr.dictfetchall()
            if len(data) != 0:
                return {'value': {'activity_real' : data[0]['km']}}  
 #               self.write(cr, uid, ids, { 'activity_real' : data[0]['km'] })   
            else: 
                return {'value': {'activity_real' : 0}}  
 #               self.write(cr, uid, ids, { 'activity_real' : 0 })   
            return True    
    
          
    def _check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['activity_real'])
        if value['activity_real'] <= 0 :
            return False
        return True
    
   
    _constraints = [
        (_check_value, 'Error! The real activity level should be greater than zero.', ['activity_real' ]),
#        (_check_year, 'Error! The year must be 4 digits.', ['year' ])
    ]    
    
    _sql_constraints = [('uniq','unique(company_id, year, month, type_id, activity_id)', 'Company, year, month, activity and energy source must be unique!')]    
      
df_energy_planning_monthly_real()

class df_energy_planning_5073(osv.osv):
    _name = "df.energy.planning.5073"
    _description = ""
    _columns = {
        'company_id': fields.many2one('res.company', 'Company'), 
        'year': fields.integer('Year'),
        'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month'),
        'name': fields.char('Name', size=100),
        'row': fields.char('Row (Model 5073)', size=3),
        'um': fields.char('UM', size=15),
        'column10': fields.float('column10',digits=(9,2)),
        'column11': fields.float('column11',digits=(9,2)),
        'column12': fields.float('column12',digits=(9,2)),
        'column13': fields.float('column13',digits=(9,2)),
        'column14': fields.float('column14',digits=(9,2)), 
        'column15': fields.float('column15',digits=(9,2)),
        'column4':  fields.float('column4',digits=(9,2)),
        'column5': fields.float('column5',digits=(9,2)),
        'column6': fields.float('column6',digits=(9,2)),    
        'column7': fields.float('column7',digits=(9,2)),
        'column1': fields.float('column1',digits=(9,2)),
        'column2': fields.float('column2',digits=(9,2)),
        'column8': fields.float('column8',digits=(9,2)), 
        'column3': fields.float('column3',digits=(9,2)),
        'column16': fields.float('column16',digits=(9,2)),
        'column9': fields.float('column9',digits=(9,2)),
        'column17': fields.float('column17',digits=(9,2)),
    }
    
    _sql_constraints = [('uniq','unique(company_id, year, month, row)', 'Company, year, month, row must be unique!')] 
    
df_energy_planning_5073()   

class df_energy_planning_cda002(osv.osv):
    _name = "df.energy.planning.cda002"
    _description = ""
    _columns = {
        'company_id': fields.many2one('res.company', 'Company'), 
        'year': fields.integer('Year'),
        'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month'),
        'activity_id':fields.many2one('df.energy.activities.company', 'Activity'),
        'consume_plan': fields.float('Consume plan',digits=(9,3)),
        'activity_plan': fields.float('Activity plan',digits=(9,3)),
        'consume_real': fields.float('Consume real',digits=(9,3)),
        'activity_real': fields.float('Activity real',digits=(9,3)),
        'type_id': fields.many2one('df.energy.type', 'Energy source type'),
    }
  
    _sql_constraints = [('uniq','unique(company_id, year, month, type_id, activity_id )', 'Company, year, month, energy source type activity and  must be unique!')] 
  
df_energy_planning_cda002() 
    