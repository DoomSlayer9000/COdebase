# -*- encoding: utf-8 -*-
'''
Created on 06/11/2014

@author: sandor
'''
from osv import osv, fields

class df_hr_occupational_cat_wzd(osv.osv_memory):
    
    _name = 'df_hr.occupational.cat.wzd'
    _description = 'Occupational categories by Department Report'

    _columns = { 
        'extended' : fields.boolean(string = "Consider employees in training"),
    }   # this parameter allows to choose is the report to be generated is going to be an extended report or not   
        # an extended report in this case includes the employees in training assigned extra to the company 
    _defaults = { 
        'extended' : False
    }
    
    def check_report(self, cr, uid, ids, context=None):
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'occupational_cat_report',
            'datas' : {'extended' : self.read(cr,uid,ids,['extended'])}
        }

df_hr_occupational_cat_wzd()
