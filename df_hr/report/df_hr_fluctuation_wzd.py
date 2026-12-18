'''
Created on 04/11/2014

@author: sandor
'''
from osv import osv, fields

class df_hr_fluctuation_wzd(osv.osv_memory):
    
    _name = 'df_hr.fluctuation.register.wzd'
    _description = 'Employees Fluctuation Register Report'    
    
    def check_report(self, cr, uid, ids, context=None):
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'emp_fluctuation_register'
        }

df_hr_fluctuation_wzd()