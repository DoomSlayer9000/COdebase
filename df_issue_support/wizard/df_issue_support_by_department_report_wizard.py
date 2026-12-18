'''
Created on 21/08/2012

@author: kalandraka
'''
from osv import fields, osv
from osv.osv import except_osv
from openerp.tools.translate import _
import time
import datetime
import calendar

class df_issue_support_by_department_report_wizard(osv.osv_memory):       
    _name = "df.issue.support.by.department.report.wizard"
    _description = "Parameter Wizard for Issue Base By Department Report"
    
    so_result = [
        ('solved', 'Solved'),
        ('partially', 'Partially Solved'),
        ('unsolved', 'Unsolved')]
    
    _columns = {  
        'section_id': fields.many2one('crm.case.section', 'Work Team'),                      
        'partner_id': fields.many2one('res.partner','Client'),
        'product_id': fields.many2one('product.product','Product'),
        'company_id': fields.many2one('res.company', 'Company'),
        'state':fields.selection(so_result, 'State', required=False),
        'initial_date': fields.date('Initial Date', required=False),
        'end_date': fields.date('End Date', required=False),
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
    
    
    def print_report(self, cr, uid, ids, context=None):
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
        res = self.read(cr, uid, ids, ['section_id','partner_id','product_id','company_id','state','initial_date', 'end_date'], context=context)
        res = res and res[0] or {}
        datas['form'] = res
        if res.get('id', False):
            datas['ids'] = [res['id']]
                
        return {
                'type': 'ir.actions.report.xml',
                'report_name': context['report_id'],
                'datas': datas,
                }

    def onchange_company(self, cr, uid, ids, company_id, context = None):
        """ Function to update the view when changing from company
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param integer company_id: company
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a dict that contains the values for the fields.
        :rtype: dict
        """
        if ids:
            return True
        else :
            data = {}
            data = {'section_id': ''}
            return {'value': data}
    
df_issue_support_by_department_report_wizard()
