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
#from werkzeug.templates import undefined

class df_issue_support_perf_report_wizard(osv.osv_memory):
    _name = "df.issue.support.perf.report.wizard"
    _description = "Parameter Wizard for Issue Support Performance Report"
    
    _columns = {        
        'section_id': fields.many2one('crm.case.section', 'Work Team'),
        'company_id': fields.many2one('res.company', 'Company'),
        'initial_date': fields.date('Initial Date', required=False),
        'end_date': fields.date('End Date', required=False),
     }
    
    _defaults = {
        'initial_date': lambda *a: time.strftime('%Y-%m-01'),
        'end_date': lambda *a: time.strftime('%Y-%m-' + str(calendar.monthrange(datetime.datetime.now().year, datetime.datetime.now().month)[1]))  ,
    }
    
    def check_date_consistency(self, cr, uid, ids, context=None):
        initial_date = self.read(cr, uid, ids[0], ['initial_date'])
        end_date = self.read(cr, uid, ids[0], ['end_date'])
        if  initial_date['initial_date'] > end_date['end_date']:
            return False
        return True
    
    _constraints = [
        
        (check_date_consistency, _('Initial date cannot be greater than end date'), ['initial_date', 'end_date']),
       
    ]
    
    
    def show_dashboard(self, cr, uid, ids, context=None):
        """         
         @param self: The object pointer.
         @param cr: A database cursor
         @param uid: ID of the user currently logged in
         @param context: A standard dictionary
         @return : return to view
        """
        by_resp = self.pool.get('df.issue.support.by.responsible.report')
        by_resp.update_data(cr, context)        
        order_by_cl_prod = self.pool.get('df.issue.support.orders.solved.cl.prod.report')
        order_by_cl_prod.update_data(cr, context)
        order_solved_percent = self.pool.get('df.issue.support.orders.solved.report')
        order_solved_percent.update_data(cr, context)
        channel_percent = self.pool.get('df.issue.support.channel.percent.report')
        channel_percent.update_data(cr, context)
        avg_sol_cl_prod = self.pool.get('df.issue.support.avg.solution.time.cl.prod')
        avg_sol_cl_prod.update_data(cr, context)
        first_line_sol = self.pool.get('df.issue.support.first.line.solution.percent.report')
        first_line_sol.update_data(cr, context)
        orders_verified = self.pool.get('df.issue.support.orders.verified.report')
        orders_verified.update_data(cr, context)
        out_time = self.pool.get('df.issue.support.out.of.time.report')
        out_time.update_data(cr, context)
        
        view_name = 'df_board_support_perf_report_form_view'
        
        if context['section_id'] != 0:
            section = self.pool.get('crm.case.section').browse(cr, uid, context['section_id'])
        
            if not section.parent_id:
                view_name = 'df_board_support_perf_first_level_report_form_view'
                
        mod_obj = self.pool.get('ir.model.data')
        res = mod_obj.get_object_reference(cr, uid, 'df_issue_support', view_name)
        return {
            'name': _('Performance report'),
            'view_type': 'form',
            'view_mode': 'form',
            'view_id': [res and res[1] or False],
            'res_model': 'board.board',
            'context': context,
            'type': 'ir.actions.act_window'           
        }

df_issue_support_perf_report_wizard()
