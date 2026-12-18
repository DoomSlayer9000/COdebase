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

from osv import fields, osv
from tools.translate import _
import calendar
import datetime
from datetime import date, timedelta
import time



class df_electricity_plan(osv.osv):

    _name = "df.electricity.plan"
    _description = ""
    
    _columns = {
        'group': fields.selection([('1','Distribute different the 7 days'),('2','Distribute six days equal and Sunday'), ('3', 'Distribute equal five days, Saturday and Sunday the same'), ('4', 'Distribute equal five days, Saturday and Sunday different')], 'Distribution', required=True),
        'year': fields.integer('Year', required=True),
        'month': fields.selection([(1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'), (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')], 'Month', required=True),
        'meter_id': fields.many2one('df.energy.electricity.meter', 'Electricity meter', required=True), 
        'monday': fields.float('Monday'),
        'tuesday': fields.float('Tuesday'),
        'wednesday': fields.float('Wednesday'),
        'thursday': fields.float('Thursday'),
        'friday': fields.float('Friday'),
        'saturday': fields.float('Saturday'),
        'sunday': fields.float('Sunday'),
        'saturday_sunday': fields.float('Saturday and Sunday'),
        'weekday': fields.float('Weekday'),
        'weekday_saturday': fields.float('Weekday and Saturday'),
        'monthly_plan': fields.float('Monthly plan', readonly=True),
        'visibility':fields.boolean('', required=False)
        
    }
    
    _rec_name = 'group'
    
    _defaults = {
        'year':  int(time.strftime('%Y', time.localtime())),
        'month': int(time.strftime('%m', time.localtime())),
        'visibility': False,
    }
    
           
    def calc_value(self,cr,uid,ids,context={}):
        
        wiz = self.read(cr, uid, ids[0], ['sunday', 'saturday', 'group', 'meter_id', 'year', 'month', 'saturday_sunday'])
        
        if len(str(wiz['year'])) != 4 or wiz['year'] < 2000 :
            raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
        
        date_start =  date(wiz['year'],wiz['month'], int("01"))
        dias=calendar.monthrange(wiz['year'],wiz['month'])[1]
        date_end = date(wiz['year'],wiz['month'], dias)

        meter = wiz['meter_id'][0]
        if self.pool.get('df.energy.electricity.daily.plan').search(cr, uid, [('meter_id', '=', meter),('date','>=', date_start.strftime('%Y-%m-%d')),('date','<=', date_end.strftime('%Y-%m-%d')) ], count = True) != 0:
                raise osv.except_osv(_("Error !"), _("The meter has daily plan for that month."))
        if self.pool.get('df.energy.electricity.monthly.plan').search(cr, uid, [('meter_id', '=', meter),('year','=',wiz['year']), ('month','=',wiz['month']) ], count = True) != 0:
            obj_id =  self.pool.get('df.energy.electricity.monthly.plan').search(cr, uid, [('meter_id', '=', meter),('year','=',wiz['year']), ('month','=',wiz['month']) ])
            obj = self.pool.get('df.energy.electricity.monthly.plan').browse(cr,uid,obj_id[0])
            monthly_plan= obj.monthly_plan
        else: 
            raise osv.except_osv(_("Error !"), _("I can not distribute because there is no monthly plan assigned."))
            #===================================================================
            # self.write(cr, uid, ids, { 'monthly_plan': 0 })
            # return False
            #===================================================================
               
        if (wiz['sunday'] !=0  and wiz['group'] == '2') or (wiz['sunday'] !=0 and wiz['saturday'] !=0  and wiz['group'] == '4') or  (wiz['saturday_sunday'] !=0  and wiz['group'] == '3'):
        
            
            if (date_start.isoweekday()==6 and dias==30) or (date_start.isoweekday()==5 and dias==31) or (date_start.isoweekday()==6 and dias==31):
                count_sunday= 5 
                count_saturday= 5
            elif (date_start.isoweekday()==7 and dias==30) or (date_start.isoweekday()==7 and dias==31):
                count_sunday= 5 
                count_saturday= 4
            else:
                count_sunday= 4 
                count_saturday= 4    
                
      
            if wiz['group'] == '2':

                challenging = float(monthly_plan - (wiz['sunday'] * count_sunday)) / (dias - count_sunday) 
                self.write(cr, uid, ids, { 'weekday_saturday' : round(challenging,2), 'monthly_plan': monthly_plan, 'visibility': True })
            elif  wiz['group'] == '3':
                challenging = float(monthly_plan - (wiz['saturday_sunday'] * count_sunday * count_saturday)) / (dias - count_sunday - count_saturday) 
                self.write(cr, uid, ids, { 'weekday' : round(challenging,2), 'monthly_plan': monthly_plan, 'visibility': True })             

            elif  wiz['group'] == '4':
                challenging = float(monthly_plan - (wiz['sunday'] * count_sunday) - (wiz['saturday'] * count_saturday)) / (dias - count_sunday - count_saturday) 
                self.write(cr, uid, ids, { 'weekday' : round(challenging,2), 'monthly_plan': monthly_plan, 'visibility': True })             
            return True
        else:
      
            if wiz['group'] == '2':
                self.write(cr, uid, ids, { 'monthly_plan': 0 , 'visibility': False})
                raise osv.except_osv(_("Error !"), _("Sunday should be bigger than zero."))
            elif wiz['group'] == '3':
                self.write(cr, uid, ids, { 'monthly_plan': 0 , 'visibility': False}) 
                raise osv.except_osv(_("Error !"), _("Saturday and Sunday should be bigger than zero."))            
            elif wiz['group'] == '4':
                self.write(cr, uid, ids, { 'monthly_plan': 0 , 'visibility': False})
                raise osv.except_osv(_("Error !"), _("Saturday and Sunday should be bigger than zero."))

   
    def onchange_group(self, cr, uid, ids, meter_id):
        if meter_id:
            return {'value': {'weekday':0, 'weekday_saturday':0, 'saturday':0, 'sunday':0, 'visibility' : False, 'month' : 0  }}  
        else:
            return {'value': {'weekday':0, 'weekday_saturday':0, 'saturday':0, 'sunday':0, 'visibility' : False  }}
    
    def onchange_meter_id(self, cr, uid, ids, meter_id, year, month, group):
    
    
        if meter_id and year and month:
            
            if len(str(year)) != 4 or year < 2000 :
                raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
            date_start =  date(year, month, int("01"))

            #if self.pool.get('df.energy.electricity.daily.plan').search(cr, uid, [('meter_id', '=', meter_id),('date','>=', date_start.strftime('%Y-%m-%d'))], count = True) != 0:
                #===============================================================
                # warning = {
                #       'title': _('Warning !'),
                #       'message' : _('The meter has daily plan for that month.')
                #    }
                # return {'value': {'monthly_plan': 0, 'visibility': False}, 'warning': warning}             
                #===============================================================
                #raise osv.except_osv(_("Warning !"), _("The meter has daily plan for that month."))
            
            if self.pool.get('df.energy.electricity.monthly.plan').search(cr, uid, [('meter_id', '=', meter_id),('year','=', year), ('month','=', month) ], count = True) != 0:
                obj_id =  self.pool.get('df.energy.electricity.monthly.plan').search(cr, uid, [('meter_id', '=', meter_id),('year','=',year), ('month','=', month) ])
                obj = self.pool.get('df.energy.electricity.monthly.plan').browse(cr,uid,obj_id[0])
                if group =='1':
                    return {'value': {'monthly_plan':obj.monthly_plan,'weekday':0, 'weekday_saturday':0, 'visibility' : True}}
                else:    
                    return {'value': {'monthly_plan':obj.monthly_plan, 'weekday':0, 'weekday_saturday':0,'visibility' : False}}
            else:
                if group =='1':
                    return {'value': {'monthly_plan': 0,'weekday':0, 'weekday_saturday':0, 'visibility': True}}
                else:    
                    return {'value': {'monthly_plan': 0,'weekday':0, 'weekday_saturday':0, 'visibility': False}}
                #===============================================================
                # warning = {
                #       'title': _('Warning !'),
                #       'message' : _('The meter is not assigned monthly plan.')
                #    }
                # return {'value': {'monthly_plan': 0, 'visibility': False}, 'warning': warning} 
                #===============================================================
             #   raise osv.except_osv(_("Warning !"), _("The meter is not assigned monthly plan."))
        else:
           return {'value': {'monthly_plan': 0,'weekday':0, 'weekday_saturday':0, 'visibility': False}}


    def onchange_saturday(self, cr, uid, ids, group, meter_id, year, month): 
        return {'value': {'visibility' : group =='1'} }

    def onchange_sunday(self, cr, uid, ids, group, meter_id, year, month): 
        return {'value': {'visibility' : group =='1'} }
    
    def onchange_saturday_sunday(self, cr, uid, ids, group): 
        return {'value': {'visibility' : group =='1'} }

    def save(self, cr, uid, ids,context={}):
        
 #        weekday_saturday= 3.6
        wiz = self.read(cr, uid, ids[0], ['sunday', 'saturday', 'group', 'meter_id', 'year', 'month', 'weekday_saturday', 'saturday_sunday', 'weekday', 'monday', 'tuesday', 'wednesday','thursday', 'friday' ])
        if wiz['year'] < 2000:
            raise osv.except_osv(_("Error !"), _("The year must be 4 digits and greater than 1999."))
        meter = wiz['meter_id'][0]
        if self.pool.get('df.energy.electricity.monthly.plan').search(cr, uid, [('meter_id', '=', meter),('year','=',wiz['year']), ('month','=', wiz['month']) ], count = True) == 0:
            raise osv.except_osv(_("Error !"), _("I can not distribute because there is no monthly plan assigned."))      
        if wiz['group'] =='1':
            if wiz['sunday'] == 0 or wiz['saturday'] == 0 or wiz['monday'] == 0 or wiz['tuesday'] == 0 or wiz['wednesday'] == 0 or wiz['thursday'] == 0 or wiz['friday'] == 0 :
                 raise osv.except_osv(_("Error !"), _("The values ​​must be different from zero."))
             
        date_start =  date(wiz['year'],wiz['month'], int("01"))
        if wiz['month'] == 12:
            date_end = date(wiz['year'] + 1,int("01") , int("01"))
        else:
            date_end = date(wiz['year'],wiz['month'] + 1 , int("01")) 
        date_end = date_end + datetime.timedelta(days=-1)
                  
        obj_id =  self.pool.get('df.energy.electricity.monthly.plan').search(cr, uid, [('meter_id', '=', meter),('year','=',wiz['year']), ('month','=',wiz['month']) ])
        obj = self.pool.get('df.energy.electricity.monthly.plan').browse(cr,uid,obj_id[0])
        monthly_plan= obj.monthly_plan
          
        date_aux = date_start
        days = {1: 'monday', 2: 'tuesday', 3: 'wednesday', 4: 'thursday', 5: 'friday', 6: 'saturday', 7: 'sunday' }        
        while (date_end >= date_aux):
            date_start_1= date_aux
            if wiz['group']:
                if wiz['group']=='1':
                    plan = wiz[days[date_start_1.isoweekday()]]                 
                elif wiz['group']=='2':
                    if date_start_1.isoweekday() == 7:
                        plan = wiz['sunday']
                    else: 
                        plan = wiz['weekday_saturday']     
                elif  wiz['group']=='3':
                    if date_start_1.isoweekday() == 7 or date_start_1.isoweekday() == 6:
                        plan =  wiz['saturday_sunday']
                    else: 
                        plan =  wiz['weekday']
                elif wiz['group']=='4':         
                    if date_start_1.isoweekday() == 7: 
                        plan = wiz['sunday']
                    elif date_start_1.isoweekday() == 6:
                        plan = wiz['saturday']
                    else:     
                        plan = wiz['weekday']
                d = {'date':  date_aux, 'meter_id':meter, 'daily_plan':plan}
                self.pool.get('df.energy.electricity.daily.plan').create(cr, uid, d, context=context)    
            
            date_aux = date_aux + datetime.timedelta(days=1)
        return {}
        
df_electricity_plan()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
