'''
Created on 17/09/2012

@author: bedael
'''
from osv import osv
#from openerp.modules.module import get_module_path

class df_payroll_config(osv.osv):
    """
    This object was created for process a configuration, in order to make the consequent functions in DBMS, and others
    """
    _name = 'df.payroll.config'
    _description = 'Payroll Configuring'

    def get_all_payroll_report(self, cr, uid, report_ids, context=None):        
        return True
    
    def get_all_payroll(self, cr, uid, element_ids, context):
        return True
    
    def get_all_payroll_comprob(self, cr, uid, comprob_ids, context=None):    
        return True
    
    def process_payroll_config(self, cr, uid, element_ids, context=None):
        """
        @param payroll_ids: list of payrolls
        @return: returns a list of tuple (id, description) of payrolls 
        """
        self.get_all_payroll(cr, uid, element_ids, context)
        self.get_all_payroll_comprob(cr, uid, element_ids, context)
        self.get_all_payroll_report(cr, uid, element_ids, context)
        
        return {
            'type': 'ir.actions.act_window_close',
         }
df_payroll_config()
