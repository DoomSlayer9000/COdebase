'''
Created on 13/02/2013

@author: ebarea
'''

from osv import osv,fields

class df_payroll_validation_message(osv.osv_memory):
    _name = "df.payroll.validation.message"
    _description = "Message"
    
df_payroll_validation_message()

class df_payroll_report_definition_error_message(osv.osv_memory):
    _name = "df.payroll.report.definition.error.message"
    _description = "Report definition error message"
    
df_payroll_report_definition_error_message()

class df_payroll_warning_message(osv.osv_memory):
    _name = "df.payroll.warning.message"
    _description = "Warning message"
    _columns = {
        'name'  : fields.char('Message', size=20),
    }
    
    _defaults = {
        'name': 'Warning message',
    }
    
df_payroll_warning_message()
