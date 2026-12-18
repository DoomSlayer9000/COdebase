'''
Created on 21/08/2012

@author: Hector
'''
from osv import fields, osv
from osv.osv import except_osv
from openerp.tools.translate import _
import time
import datetime
import calendar

MONTHS = [
        (1, 'January'),
        (2, 'February'),
        (3, 'March'),
        (4, 'April'),
        (5, 'May'),
        (6, 'June'),
        (7, 'July'),
        (8, 'August'),
        (9, 'September'),
        (10, 'October'),
        (11, 'November'),
        (12, 'December'),
        ]

class df_issue_support_hours_exceeded_contract_wizard(osv.osv_memory):
    _name = "df.issue.support.hours.exceeded.contract.wizard"
    _description = "Wizard for Hours Exceeded the contract"
    
    _columns = {        
        'company_id': fields.many2one('res.company', 'Company'),
        'period': fields.selection([('annual','Annual'), 
                                    ('monthly','Monthly')],
                                     'Period', required=True),
        'month': fields.selection(MONTHS, 'Month'),
        'initial_date': fields.date('Initial Date', required=False),
        'end_date': fields.date('End Date', required=False),
     }
    
    _defaults = {
        'period': 'annual',
        'month': 1,        
    }
    
    def check_month_consistency(self, cr, uid, ids, context = None):
        data = self.read(cr, uid, ids[0], ['period', 'month'])
        
        if  data['period'] == 'monthly' and not data['month']:
            return False
        return True
    
    _constraints = [
        
        (check_month_consistency, _('The month must have value'),['month']),
       
    ]  
    
    
    
    def print_report(self, cr, uid, ids, data, context=None):
        """
         To get the date and print the report
         @param self: The object pointer.
         @param cr: A database cursor
         @param uid: ID of the user currently logged in
         @param context: A standard dictionary
         @return : return report
        """
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang'] = user.context_lang     
        datas = {'ids': context.get('active_ids', [])}
        res = self.read(cr, uid, ids, ['company_id','period', 'month'], context=context)
        if res[0]['period'] == 'monthly':
            
            initial_date = time.strftime('%Y-'+ str(res[0]['month'])+'-01')
            end_date = time.strftime('%Y-'+ str(res[0]['month']) + '-' + str(calendar.monthrange(datetime.datetime.now().year, res[0]['month'])[1]))
        else:
            initial_date = time.strftime('%Y-'+ '1' +'-01')
            end_date = time.strftime('%Y-'+ '12-' + str(calendar.monthrange(datetime.datetime.now().year, 12)[1]))
            
        res[0]['initial_date'] = initial_date
        res[0]['end_date'] = end_date
        res = res and res[0] or {}
        datas['form'] = res
        if res.get('id', False):
            datas['ids'] = [res['id']]
            
#        update_view = self.pool.get('df.hour.exceeded.view')
#        update_view.init(cr)  
       
        return {
                'type': 'ir.actions.report.xml',
                'report_name': 'df.issue.support.hours.exceeded.contract.report',
                'datas': datas
                }

df_issue_support_hours_exceeded_contract_wizard()
