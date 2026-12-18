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

class df_issue_support_planified_visits_report_wizard(osv.osv_memory):
    _name = "df.issue.support.planified.visits.report.wizard"
    _description = "Parameter Wizard 4 Issue By Client Report"
    
    _columns = {        
        'partner_id': fields.many2one('res.partner','Client'),
        'company_id': fields.many2one('res.company', 'Company'),
        'initial_date': fields.date('Initial Date',required=False),
        'end_date': fields.date('End Date',required=False),        
     }
    
    _defaults = {
        'initial_date': lambda *a: time.strftime('%Y-%m-01'),
        'end_date': lambda *a: time.strftime('%Y-%m-' + str(calendar.monthrange(datetime.datetime.now().year, datetime.datetime.now().month)[1]))  ,        
    }
    
    def check_date_consistency(self, cr, uid, ids, context = None):
        initial_date = self.read(cr, uid, ids[0], ['initial_date'])
        end_date = self.read(cr, uid, ids[0], ['end_date'])
        if  initial_date['initial_date'] > end_date['end_date']:
            return False
        return True
    
    _constraints = [
        
        (check_date_consistency, _('Initial date cannot be greater than end date'),['initial_date','end_date']),
       
    ]
    
    def print_report(self, cr, uid, ids,context=None):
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
        res = self.read(cr, uid, ids, ['partner_id','company_id','initial_date','end_date'], context=context)
        res = res and res[0] or {}
        datas['form'] = res
        if res.get('id',False):
            datas['ids']=[res['id']]
        
        
        #if res['partner_id'] == False:
        #    raise except_osv(_('Report Message'),
         #                    _('You must select a valid partner before print a report  !!'))
          #  return  
        #else:
        return {
                'type': 'ir.actions.report.xml',
                'report_name': 'df.issue.planned.visits.by.partner.report',
                'datas': datas,
               }

df_issue_support_planified_visits_report_wizard()