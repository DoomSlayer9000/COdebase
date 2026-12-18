# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
import addons
import time
from datetime import date, datetime
import pytz 

#tipo de lecturas
class df_energy_electricity_reading_schedule(osv.osv):
    _name = 'df.energy.electricity.reading.schedule'
    _columns = {
            'number': fields.integer('Number', required=True),
            'description': fields.char('Description', size=100, required=True),
            'hour': fields.char('Hours', size=2, required=True),  
            'minute': fields.char('Minutes', size=2, required=True), 
            'second': fields.char('Seconds', size=2, required=True),      
    }
    
    _rec_name = 'description'
    
    def _check_hour(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['hour'])
        if len(value['hour']) !=2:
             return False

        try:
            a=int(value['hour'])
            if a <0 or a>23:
                return False
            return True
        except ValueError:

            return False
        

        
    def _check_minute(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['minute'])
        if len(value['minute']) !=2:
            return False

        try:
            a=int(value['minute'])
            if a <0 or a>59:
                return False
            return True
        except ValueError:

            return False



  
    def _check_second(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['second'])
        if len(value['second']) !=2:
            return False

        try:
            a=int(value['second'])
            if a <0 or a>59:
                return False
            return True
        except ValueError:

            return False


    _constraints = [(_check_hour, 'Error! The hours must have 2 digits from 00 to 23.', ['hour']),
                    (_check_minute, 'Error! The minutes must have 2 digits from 00 to 59.', ['minute']),
                    (_check_second, 'Error! The seconds must have 2 digits from 00 to 59.', ['second'])]    



    
    _sql_constraints = [('uniq','unique(number)', 'Number must be unique!'),
                        ('uniq_desc','unique(description)', 'Description must be unique!')]        
      
df_energy_electricity_reading_schedule() 

#------------------------------------------------------------------------------------------------

#contadores electricos
class df_energy_electricity_meter(osv.osv):
    _name = 'df.energy.electricity.meter'
    _columns = {
            'number': fields.char('Meter number',  size=10, required=True),
            'description': fields.char('Description', size=100, required=True),
            'factor': fields.float('Factor', required=True, help="Multiplication factor" , group_operator=""), 
            'meter_type': fields.selection([('A','Manual'), ('D','Programmed')], 'Reading form',required=True),
            'work_time': fields.integer('Work Time(T1)', help="Working time: one turn (200 hrs / month), two shifts (400 hours / month), 3 shifts (720 hours / month)"),
            'company_id': fields.many2one('res.company', 'Company',select=1),
            'transformer': fields.boolean('Transformer', required=False),
    }
    
    _rec_name = 'description'
    
    _sql_constraints = [('uniq','unique(number)', 'Number must be unique!')] 
    
    _defaults = {

            'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.energy.electricity.meter', context=c), 
            'factor': 1.00,
    }
    
    def read_group(self, cr, uid, domain, fields, groupby, offset=0, limit=None, context=None, orderby=False):
        
      pos = fields.index('factor')
      del fields[pos]
      pos = fields.index('work_time')
      del fields[pos]
      res = super(df_energy_electricity_meter, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)  
      return res               
      
df_energy_electricity_meter() 

#------------------------------------------------------------------------------------------------

#plam mensual de electricidad
class df_energy_electricity_monthly_plan(osv.osv):
    _name = 'df.energy.electricity.monthly.plan'
    _columns = {
            'year': fields.integer('Year', required=True),
            'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month', required=True),
            'meter_id': fields.many2one('df.energy.electricity.meter', 'Electricity meter', required=True), 
            'monthly_plan': fields.float('Monthly plan', digits=(16,2), required=True ),         
    }
      
    _rec_name = 'year'

    _defaults = {
            'year': int(time.strftime('%Y', time.localtime())),
    }
    
    _sql_constraints = [('uniq','unique(year, month, meter_id)', 'Year, month and electricity meter must be unique!')]   
    
    def onchange_year(self, cr, uid, ids, year, context=None):
        if len(str(year)) != 4 or year < 2000 :
            raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
  
    def _check_year(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['year'])
        if len(str(value['year'])) != 4 or value['year'] < 2000 :
            return False
        return True
    
    def _check_value(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        value = self.read(cr, uid, ids[0], ['monthly_plan', 'year', 'month', 'meter_id' ])
        if value['monthly_plan'] <= 0 :
            return False
        if value['year'] and value['month'] and value['meter_id'] :
            cr.execute (""" select  sum(daily_plan) as suma
                            from df_energy_electricity_daily_plan
                            where meter_id = """  + str(value['meter_id'][0]) + " and date_part('year',date) = " + str(value['year']) + " and date_part('month',date) ="  + str(value['month']))
            plan_sum = cr.fetchall()
            if plan_sum[0][0] != None :
                    if value['monthly_plan'] != plan_sum[0][0]:
                        raise osv.except_osv(_("Error !"), _("The sum of the daily plans must be equal to the monthly plan. Remove daily plans before modifying the plan.")) 
        
        return True

   # _constraints = [ (_check_value, 'Error! Monthly plan must be greater than zero and the sum of daily plans.', ['monthly_plan'])]  
    _constraints = [ (_check_value, 'Error! Monthly plan must be greater than zero.', ['monthly_plan']),
                     (_check_year, 'Error! The year must be 4 digits and greater than 1999.', ['year'])
                     ]  
    def read_group(self, cr, uid, domain, fields, groupby, offset=0, limit=None, context=None, orderby=False):
        
      pos = fields.index('year')
      del fields[pos]
      res = super(df_energy_electricity_monthly_plan, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)  
      return res     
     
df_energy_electricity_monthly_plan() 

#------------------------------------------------------------------------------------------------
 
#plam diario de electricidad
class df_energy_electricity_daily_plan(osv.osv):
    _name = 'df.energy.electricity.daily.plan'
    _columns = {
            'date': fields.date('Date', required=True),
            'meter_id': fields.many2one('df.energy.electricity.meter', 'Electricity meter', required=True), 
            'daily_plan': fields.float('Daily plan', required=True),         
    }
    
 
    _defaults = { 
                 'date': lambda *a:time.strftime('%Y-%m-%d'),                 
                 }
    _sql_constraints = [('uniq','unique(date, meter_id)', 'Date and electricity meter must be unique!')]  
    
    def _check_value(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        value = self.read(cr, uid, ids[0], ['daily_plan', 'date', 'meter_id'])
        if value['daily_plan'] <= 0 :
            return False
        if value['date'] and value['meter_id']:
            year = value['date'][0:4]
            month = value['date'][5:7]  
            meter = self.pool.get('df.energy.electricity.meter').browse(cr,uid,value['meter_id'][0])
            cr.execute (""" select  sum(daily_plan) as suma
                            from df_energy_electricity_daily_plan
                            where meter_id = """  + str(meter.id) + " and date_part('year',date) = " + year + " and date_part('month',date) ="  + month)
            plan_sum = cr.fetchall()
            cr.execute (""" select  monthly_plan
                            from df_energy_electricity_monthly_plan
                            where meter_id = """  + str(meter.id) + " and year = " + year + " and month ="  + month)
            plan_month = cr.fetchall()
         
            if len(plan_month) == 0 :
               raise osv.except_osv(_("Error !"), _("There is no monthly plan for that month."))
            else:  
                if len(plan_sum) > 0 :
                    if plan_month[0][0] < plan_sum[0][0]:
                        raise osv.except_osv(_("Error !"), _("The sum of the daily plans must be less or equal to the monthly plan.")) 
        
        
        return True

 #   _constraints = [ (_check_value, 'Error! The monthly plan must exist, the daily plan must be greater than zero and the sum of the daily plans must be less or equal to the monthly plan.', ['daily_plan'])]  
    _constraints = [ (_check_value, 'Error! The daily plan must be greater than zero.', ['daily_plan'])]  
    
     
df_energy_electricity_daily_plan() 
 
#------------------------------------------------------------------------------------------------
 
#lecturas electricidad
class df_energy_electricity_readings(osv.osv):
    _name = 'df.energy.electricity.readings'
    _columns = {
            'date': fields.datetime('Date', required=True),
            'meter_id': fields.many2one('df.energy.electricity.meter', 'Electricity meter', required=True), 
            'reading_schedule_id': fields.many2one('df.energy.electricity.reading.schedule', 'Reading schedule', required=True),
            'reading': fields.float('Reading', required=True),
            'state': fields.selection([('draft','Draft'), ('done','Done')], 'State', readonly=True),
            'close_date': fields.datetime('Dates of close'),
            'company_id': fields.many2one('res.company', 'Company',select=1),         
    }
    
   
    _defaults = { 
                 'date': lambda *a:time.strftime('%Y-%m-%d'),
                 'state': 'draft', 
                 'company_id': lambda s,cr,uid,c: s.pool.get('res.company')._company_default_get(cr, uid, 'df.energy.electricity.readings', context=c),                
                 }
    _sql_constraints = [('uniq','unique(date, meter_id, reading_schedule_id)', 'Date, electricity meter and reading schedule must be unique!')] 
    


    def onchange_reading(self, cr, uid, ids, reading, meter_id, reading_schedule_id, date, context=None):

        warning = {}
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
           context = {}
        context.update({'lang':user.context_lang})
        
        meter = self.pool.get('df.energy.electricity.meter').browse(cr,uid, meter_id)
#        type = self.pool.get('df.energy.electricity.reading.schedule').browse(cr,uid,reading_schedule_id)
       
        if reading < 0 :
            raise osv.except_osv(_("Error !"), _("The reading should be greater than zero."))
        if meter.meter_type =='A':
            user = self.pool.get('res.users').browse(cr, uid, uid)
            if  not user.context_tz:
                zona = pytz.timezone('US/Eastern')
            else: 
                zona =pytz.timezone(user.context_tz) 
            utc = pytz.utc
            obj_sched = self.pool.get('df.energy.electricity.reading.schedule').browse(cr,uid,reading_schedule_id)
            utc_dt= datetime(int(date[0:4]), int(date[5:7]), int(date[8:10]), int(obj_sched.hour), int(obj_sched.minute), int(obj_sched.second), tzinfo=zona)
            cad = utc_dt.astimezone(utc)
            fmt = '%Y-%m-%d %H:%M:%S'
            dateaux= cad.strftime(fmt)
            if len(ids)==0: 
                reading_before_id = self.search(cr, uid, [('meter_id', '=', meter_id),('date', '<', dateaux),('reading', '>', reading)], order='date desc')
                reading_after_id = self.search(cr, uid, [('meter_id', '=', meter_id),('date', '>', dateaux),('reading', '<', reading)], order='date asc')
            else:
                reading_before_id = self.search(cr, uid, [('id', '!=', ids[0]),('meter_id', '=', meter_id),('date', '<', dateaux),('reading', '>', reading)], order='date desc')
                reading_after_id = self.search(cr, uid, [('id', '!=', ids[0]),('meter_id', '=', meter_id),('date', '>', dateaux),('reading', '<', reading)], order='date asc')
        
        else:   
            if meter.meter_type =='D':
                if len(ids)==0: 
                    reading_before_id = self.search(cr, uid, [('meter_id', '=', meter_id),('reading_schedule_id', '=', reading_schedule_id),('date', '<', date),('reading', '>', reading)], order='date desc')
                    reading_after_id = self.search(cr, uid, [('meter_id', '=', meter_id),('reading_schedule_id', '=', reading_schedule_id),('date', '>', date),('reading', '<', reading)], order='date asc')
                else:
                    reading_before_id = self.search(cr, uid, [('id', '!=', ids[0]),('reading_schedule_id', '=', reading_schedule_id),('meter_id', '=', meter_id),('date', '<', date),('reading', '>', reading)], order='date desc')
                    reading_after_id = self.search(cr, uid, [('id', '!=', ids[0]),('reading_schedule_id', '=', reading_schedule_id),('meter_id', '=', meter_id),('date', '>', date),('reading', '<', reading)], order='date asc')

        
        if len(reading_before_id) > 0  :
            reading_before = self.pool.get('df.energy.electricity.readings').browse(cr,uid, reading_before_id[0])
            if reading <= reading_before.reading:
                raise osv.except_osv(_("Warning !"), _("There is a previous reading bigger. Verify it."))
        if len(reading_after_id) > 0  :
            raise osv.except_osv(_("Warning !"), _("There is a later reading smaller. Verify it."))     
        return {}

#     _constraints = [ (_check_reading, 'Error! There is a previous reading higher or later reading lower.', ['reading'])]  
     
    def write(self, cr, uid, ids, vals, context=None):
        res = {} 
        if vals.has_key('reading') or vals.has_key('date') or vals.has_key('reading_schedule_id'):
            if vals.has_key('reading'):
                if vals['reading'] < 0 :
                    raise osv.except_osv(_("Error !"), _("The reading should be greater than zero."))
            if vals.has_key('date') or vals.has_key('reading_schedule_id'):
                user = self.pool.get('res.users').browse(cr, uid, uid)
                if not user.context_tz:
                    zona = pytz.timezone('US/Eastern')
                else: 
                    zona =pytz.timezone(user.context_tz) 
                utc = pytz.utc
                if vals.has_key('reading_schedule_id'):
                    obj_id =  self.pool.get('df.energy.electricity.reading.schedule').search(cr, uid, [('id', '=', vals['reading_schedule_id']) ])
                    obj_sched = self.pool.get('df.energy.electricity.reading.schedule').browse(cr,uid,obj_id[0])
                    if not vals.has_key('date'):
                        obj_id =  self.search(cr, uid, [('id', '=', ids[0])])
                        obj_read = self.pool.get('df.energy.electricity.readings').browse(cr,uid, obj_id[0])
#                        cad= obj_read.date[0:4] + '-' + obj_read.date[5:7] + '-' + obj_read.date[8:10] + ' ' + obj_sched.hour + ':' + obj_sched.minute + ':' + obj_sched.second
                        utc_dt= datetime(int(obj_read.date[0:4]), int(obj_read.date[5:7]), int(obj_read.date[8:10]), int(obj_sched.hour), int(obj_sched.minute), int(obj_sched.second), tzinfo=zona)
                    else:
 #                       cad= vals['date'][0:4] + '-' + vals['date'][5:7] + '-' + vals['date'][8:10] + ' ' + obj_sched.hour + ':' + obj_sched.minute + ':' + obj_sched.second
                        utc_dt= datetime(int(vals['date'][0:4]), int(vals['date'][5:7]), int(vals['date'][8:10]), int(obj_sched.hour), int(obj_sched.minute), int(obj_sched.second), tzinfo=zona)
                else:
                    obj_reading_id =  self.search(cr, uid, [('id', '=', ids[0]) ])    
                    obj_reading = self.pool.get('df.energy.electricity.readings').browse(cr,uid,obj_reading_id[0])
                    obj_id =  self.pool.get('df.energy.electricity.reading.schedule').search(cr, uid, [('id', '=', obj_reading.reading_schedule_id.id) ])
                    obj = self.pool.get('df.energy.electricity.reading.schedule').browse(cr,uid, obj_id[0])
#                    cad= vals['date'][0:4] + '-' + vals['date'][5:7] + '-' + vals['date'][8:10] + ' ' + obj.hour + ':' + obj.minute + ':' + obj.second
                    utc_dt= datetime(int(vals['date'][0:4]), int(vals['date'][5:7]), int(vals['date'][8:10]), int(obj.hour), int(obj.minute), int(obj.second), tzinfo=zona)
                
                dateaux = utc_dt.astimezone(utc)
#                dateaux = datetime.strptime(cad, '%Y-%m-%d %H:%M:%S')
                vals.update({'date': dateaux})
        res = super(df_energy_electricity_readings, self).write(cr, uid, ids, vals, context=context)        
        return res
     
    def create(self, cr, uid, vals, context=None): 
        if vals['reading'] < 0 :
            raise osv.except_osv(_("Error !"), _("The reading should be greater than zero."))       
        obj_id =  self.pool.get('df.energy.electricity.reading.schedule').search(cr, uid, [('id', '=', vals['reading_schedule_id']) ])
        obj = self.pool.get('df.energy.electricity.reading.schedule').browse(cr,uid,obj_id[0])
#        cad= vals['date'][0:4] + '-' + vals['date'][5:7] + '-' + vals['date'][8:10] + ' ' + obj.hour + ':' + obj.minute + ':' + obj.second
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not user.context_tz:
           zona = pytz.timezone('US/Eastern')
        else: 
           zona =pytz.timezone(user.context_tz) 
        utc = pytz.utc
        utc_dt= datetime(int(vals['date'][0:4]), int(vals['date'][5:7]), int(vals['date'][8:10]), int(obj.hour), int(obj.minute), int(obj.second), tzinfo=zona)
#        utc_dt = eastern.localize(datetime(int(vals['date'][0:4]), int(vals['date'][5:7]), int(vals['date'][8:10]), int(obj.hour), int(obj.minute), int(obj.second)))
        dateaux = utc_dt.astimezone(utc)
#        dateaux = datetime.strptime(cad, '%Y-%m-%d %H:%M:%S') 
        vals.update({'date': dateaux})
        res = super(df_energy_electricity_readings, self).create(cr, uid, vals, context)
                
        return res
    
df_energy_electricity_readings()
  
#------------------------------------------------------------------------------------------------
  
#facturas de electricidad
class df_energy_electricity_bills(osv.osv):
    _name = 'df.energy.electricity.bills'
    _columns = {
            'year': fields.integer('Year', required=True),
            'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month', required=True),
            'meter_id': fields.many2one('df.energy.electricity.meter', 'Electricity meter', required=True), 
            'invoiced': fields.float('Consumption'),         
            'agreement': fields.float('Agreement'),
            'power_loss': fields.float('Power loss'),          
    }
    
    _rec_name = 'year'
    
    _defaults = {
                 'year':  int(time.strftime('%Y', time.localtime())),
    }
      
    _sql_constraints = [('uniq','unique(year, month, meter_id )', 'Year, month and electricity meter must be unique!')] 
    
    def onchange_year(self, cr, uid, ids, year, context=None):
        if len(str(year)) != 4 or year < 2000 :
            raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
    
    def _check_year(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['year'])
        if len(str(value['year'])) != 4 or value['year'] < 2000 :
            return False
        return True
    
    def _check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['invoiced', 'agreement', 'power_loss'])
        if value['invoiced'] < 0 or value['agreement']< 0  or value['power_loss']< 0:
            return False
        if value['invoiced'] <= 0 and value['agreement']<= 0  and value['power_loss']<= 0:
            return False
        return True

    _constraints = [ (_check_value, 'Error! At least one of the values ​​of invoiced agreed or power loss must be greater than zero and should be no negative.', ['invoiced','agreement', 'power_loss']),
                     (_check_year, 'Error! The year must be 4 digits and greater than 1999.', ['year']) 
                   ]
    def read_group(self, cr, uid, domain, fields, groupby, offset=0, limit=None, context=None, orderby=False):
        
      pos = fields.index('year')
      del fields[pos]
      res = super(df_energy_electricity_bills, self).read_group(cr, uid, domain, fields, groupby, offset, limit, context, orderby)  
      return res         
      
df_energy_electricity_bills()  
 
#------------------------------------------------------------------------------------------------  
#transformadores
class df_energy_electricity_transformer(osv.osv):
    _name = 'df.energy.electricity.transformer'
    _columns = {
            'number': fields.char('Number',  size=10, required=True),
            'meter_id': fields.many2one('df.energy.electricity.meter', 'Electricity meter', required=True), 
            'kva': fields.float('Kilovolt-ampere(kva)', required=True),  
            'pfe': fields.float('Iron losses(pfe)', required=True), 
            'pcu': fields.float('Copper losses(pcu)', required=True),
#            'active': fields.boolean('Active'),   
    }
    
    _rec_name = 'number'
    _defaults = {  
                 'kva': 0.00,
                 'pfe': 0.00,
                 'pcu': 0.00,
                  } 
    
    _sql_constraints = [('uniq','unique(number)', 'Number must be unique!')]  
    
    def write(self, cr, uid, ids, vals, context=None):       
        res = {} 
        res1 = {} 
        if vals.has_key('meter_id'):
            obj_id =  self.search(cr, uid, [('id', '=', ids[0])])
            obj = self.pool.get('df.energy.electricity.transformer').browse(cr,uid, obj_id[0])
            obj_ids =  self.pool.get('df.energy.electricity.transformer').search(cr, uid, [('meter_id', '=', obj.meter_id.id) ,('id', '!=', ids[0]) ])

            if len(obj_ids)==0:
                res1 = self.pool.get('df.energy.electricity.meter').write(cr, uid, obj.meter_id.id, { 'transformer' : False }) 
            self.pool.get('df.energy.electricity.meter').write(cr, uid, vals['meter_id'], { 'transformer' : True })
            

  
        res = super(df_energy_electricity_transformer, self).write(cr, uid, ids, vals, context=context)

        return res  
    
    def create(self, cr, uid, vals, context=None):        



        self.pool.get('df.energy.electricity.meter').write(cr, uid, vals['meter_id'], { 'transformer' : True })


        res = super(df_energy_electricity_transformer, self).create(cr, uid, vals, context)
        return res         
      
df_energy_electricity_transformer() 
 
#------------------------------------------------------------------------------------------------
    
#lecturas reactivo
class df_energy_electricity_reading_reactive(osv.osv):
    _name = 'df.energy.electricity.reading.reactive'
    _columns = {
            'date': fields.date('Date', required=True),
            'meter_id': fields.many2one('df.energy.electricity.meter', 'Electricity meter', required=True), 
            'reading_reactive': fields.float('Reading reactive', required=True),
            'state': fields.selection([('draft','Draft'), ('done','Done')], 'State', readonly=True),         
    }
    
    _rec_name = 'date'
    
    _sql_constraints = [('uniq','unique(date, meter_id )', 'Date and electricity meter must be unique!')] 
    
    
    def _check_value(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        value = self.read(cr, uid, ids[0], ['reading_reactive', 'meter_id', 'date'])
        if value['reading_reactive'] <= 0 :
            raise osv.except_osv(_("Error !"), _("The reading should be greater than zero."))
        
        cr.execute ("select reading_reactive from df_energy_electricity_reading_reactive  where not id  = " + str(ids[0]) + """ and  
                                  meter_id = """ + str(value['meter_id'][0]) + " and date < '" + str(value['date']) + "'::date order by date desc limit 1")
        reading_before = cr.fetchall()
        if len(reading_before) > 0:
            if value['reading_reactive'] <= reading_before[0][0]:
               return False    
        return True


    _constraints = [ (_check_value, 'Error! There is a previous reading reactive higher or later reading reactive lower.', ['reading_reactive'])] 

    
    _defaults = { 
                 'date': lambda *a:time.strftime('%Y-%m-%d'),
                 'state': 'draft',                 
                 }  

      
df_energy_electricity_reading_reactive()
