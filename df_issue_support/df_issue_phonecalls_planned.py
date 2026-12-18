'''
Created on Jun 10, 2011.

@author: hector
'''
from osv import osv
from osv import fields
from openerp.tools.translate import _

'''
 Open ERP Model    
'''
AVAILABLE_STATES = [
    ('new', 'New'),
    ('done', 'Done'),
    ('cancel', 'Cancel'),
]
        
class df_issue_phonecalls_planned(osv.osv):
    """ Class that inherits from crm.phonecall to add fields 
        to control the calls. 
    """
    _name = 'df.issue.phonecalls.planned'
    # changed on NC 6602
    _description = 'Scheduled Phone Calls'
    _inherit='crm.phonecall'
    #_inherit='df.crm.phonecall'
 
#    def view_header_get(self, cr, uid, view_id, view_type, context=None):
#           
#        if view_type == 'form':
#            return _('Scheduled Phone Call') 
#        elif view_type == 'tree':
#            return _('Scheduled Phone Calls')             
#        return False 

    
    _columns = {
        'test':fields.char('test', size=64, readonly=False),
}
    
df_issue_phonecalls_planned()
