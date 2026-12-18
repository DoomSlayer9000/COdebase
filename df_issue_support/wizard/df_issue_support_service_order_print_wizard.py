'''
Created on 21/08/2012

@author: kalandraka
'''
from osv import fields, osv
import time

class df_issue_base_service_order_print_wizard(osv.osv_memory):
    _name = "df.issue.base.service.order.print.wizard"
    _description = "Parameter Wizard for Issue Base Service Order "
    
    _columns = {        
        
     }
    
    _defaults = {
        
    }
    
    
    def default_get(self, cr, uid, ids, context):      
        result = []
        result[id] = ids[0]
        
        return result
    
       
    def print_blank(self, cr, uid, ids, data, context):
        """
         To get the date and print the report
         @param self: The object pointer.
         @param cr: A database cursor
         @param uid: ID of the user currently logged in
         @param context: A standard dictionary
         @return : return report
        """
        
        datas = {'ids': context['so_id']}
        
                
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'df.issue.base.service.order.print.blank',
            'datas': datas,
        }
        
    def print_filled(self, cr, uid, ids, data, context={}):
        """
         To get the date and print the report
         @param self: The object pointer.
         @param cr: A database cursor
         @param uid: ID of the user currently logged in
         @param context: A standard dictionary
         @return : return report
        """
        
        datas = {'ids': context['ids'][0]}
               
        return {
            'type': 'ir.actions.report.xml',
            'report_name':'df.issue.base.service.order.print',
            'datas': datas,
        }   

df_issue_base_service_order_print_wizard()
