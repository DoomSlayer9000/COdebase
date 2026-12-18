# -*- coding: utf-8 -*-
'''
Created on 18/05/2014

@author: Desoft Hlg
'''

from osv import fields, osv

class df_hr_holidays_installer(osv.osv_memory):
    """
         Desoft's solution to include in the installed method of calculation of the prepayroll 
         of being the module df hr prepayrroll the calculation of the vacations
    """
    _name = 'df.hr.holidays.installer'
    _columns = {
        'name': fields.char('Name', size = 128),
    }
           
    def _create_functions_for_holidays(self, cr, uid, *args):
          """
            Including in the installed method of calculation of the prepayroll 
            of being the module df hr prepayrroll the calculation of the vacations
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.           
            :param *args: User defined arguments 
                            
            """    
          if self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_prepayroll'),('state','=','installed')]):
            if self.pool.get('df.hr.prepayroll.installer').calculate_prepayroll and self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_subsidy'),('state','=','installed')]):
                cr.execute("""DROP FUNCTION "public"."calculate_prepayroll" (_finicio date, _ffin date, out employee_id integer, out contract_id integer, out mov_id integer, out cc integer, out _employee_name varchar, out _method_pay varchar, out _work_time_daily integer, out work_days_cc integer, out work_days_contract integer, out percent_cc numeric, out work_day_month integer, out adj_days numeric, out work_days_adjust_cc numeric, out work_time_cc double precision, out work_time_month double precision, out time_day double precision, out worked_time numeric, out no_worked_time numeric, out worked_days bigint, out not_worked_days bigint, out other_time_to_pay numeric, out other_amount_to_pay numeric, out other_time_to_discount numeric, out other_amount_to_discount numeric, out interruptions numeric, out saturdays70 numeric, out resolution numeric, out unp_min numeric, out unp_hours numeric, out extra_hours double precision, out nocturnal_hours8 numeric, out nocturnal_hours16 numeric, out other_incidences varchar, out license bigint, out cm_common_house numeric, out cm_prof_house numeric, out cm_common_hospital numeric, out cm_prof_hospital numeric, out certificate numeric)""")
                cr.execute(self.pool.get('df.hr.prepayroll.installer').calculate_prepayroll)
            elif self.pool.get('df.hr.prepayroll.installer').calculate_prepayroll_vac:
                cr.execute("""DROP FUNCTION "public"."calculate_prepayroll" (_finicio date, _ffin date, out employee_id integer, out contract_id integer, out mov_id integer, out cc integer, out _employee_name varchar, out _method_pay varchar, out _work_time_daily integer, out work_days_cc integer, out work_days_contract integer, out percent_cc numeric, out work_day_month integer, out adj_days numeric, out work_days_adjust_cc numeric, out work_time_cc double precision, out work_time_month double precision, out time_day double precision, out worked_time numeric, out no_worked_time numeric, out worked_days bigint, out not_worked_days bigint, out other_time_to_pay numeric, out other_amount_to_pay numeric, out other_time_to_discount numeric, out other_amount_to_discount numeric, out interruptions numeric, out saturdays70 numeric, out resolution numeric, out unp_min numeric, out unp_hours numeric, out extra_hours double precision, out nocturnal_hours8 numeric, out nocturnal_hours16 numeric, out other_incidences varchar)""")
                cr.execute(self.pool.get('df.hr.prepayroll.installer').calculate_prepayroll_vac)           
            
df_hr_holidays_installer()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
