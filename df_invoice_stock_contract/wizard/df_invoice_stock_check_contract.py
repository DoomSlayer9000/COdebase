# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
import time
import netsvc
from datetime import datetime,date,timedelta
import df_contract.df_contract
import decimal_precision as dp
from sets import Set


class df_account_invoice(osv.osv):
    
    _inherit = 'account.invoice'
    _description = 'Invoice'
    

    def action_pending(self, cr, uid, ids, context=None):
        
        return super(df_account_invoice, self).invoice_open(cr, uid, ids, context=context)
    
#    def invoice_open(self, cr, uid, ids, context=None):
#        
#        if context is None:
#            context = {}
#        context.update({'active_ids': ids})
#        
#        invoice = self.browse(cr, uid, ids[0], context=context)
#        
#        if isinstance(ids, (int, long)):
#            ids = [ids]
#        
#        if invoice.contract_id.id==False:
#            raise osv.except_osv(_("Error !"),
#                                 _("You cannot process an invoice without contract reference."))
#            
#        if not invoice.invoice_line:
#            raise osv.except_osv(_("Error !"),
#                                 _("You cannot validate an invoice without detail lines."))
#        # obtain the view model
#        data_obj = self.pool.get('ir.model.data')
#        data_id = data_obj._get_id(cr, uid, 'df_invoice_contract', 'view_invoice_contract_relation_form')
#        value = {}
#        # retrieve the associated view
#        view_id = False
#        if data_id:
#            view_id = data_obj.browse(cr, uid, data_id, context=context).res_id
#        # create the respectie action wizard that must be launched
#        for case in self.browse(cr, uid, ids):
#            context.update({'active_id': case.id})
#            value = {
#                    'name':_("Validate detail lines"),
#                    'view_mode':'form',
#                    'view_type': 'form',
#                    'res_model': 'df.invoice.check.contract.relation',
#                    'view_id': False,
#                    'context': context,
#                    'views': [(view_id, 'form')],
#                    'type': 'ir.actions.act_window',
#                    'target': 'new',
#                    'nodestroy': True
#                    }
#        return value
    
df_account_invoice()

class df_invoice_check_contract_relation(osv.osv_memory):

    _inherit = 'df.invoice.check.contract.relation'
    _description = 'Details of the sale offer and contract'
    
    def action_validate(self, cr, uid, ids, context=None):
        inconsistencies = True
        res = {}
        res = self.compute_advance_lines(cr, uid, ids, context)
        
        if res['inconsistencies'] and not res['to_force']:
            return
        elif res['inconsistencies'] and res['to_force']:
            pass
        
        wf_service = netsvc.LocalService("workflow")
        
        model_invoice = self.pool.get("account.invoice")
        obj_memory = self.browse(cr, uid, ids[0], context)
        
        invoice = []
        invoice_lines = []
        memory_invoice_lines = []
        unlink_invoice_lines = []
        
        invoice = model_invoice.browse(cr, uid, obj_memory.invoice_id, context)
        invoice_lines = [line.id for line in invoice.invoice_line] or []
        memory_invoice_lines = [line.invoice_line_id for line in obj_memory.invoice_lines_ids] or []
        lines_dif = Set(invoice_lines).difference(memory_invoice_lines)
        
        if lines_dif:
            for l in lines_dif:
                unlink_invoice_lines.append(l)
        self.pool.get("account.invoice.line").unlink(cr, uid, unlink_invoice_lines, context=context)
        
        for line in obj_memory.invoice_lines_ids:
            if line.invoice_line_id not in lines_dif:
                context.update({'from_contract': True})
                data = self.action_validate_line(cr, uid, line, obj_memory, context=context)
                
                self.pool.get("account.invoice.line").write(cr, uid, [line.invoice_line_id], data, context=context)
            else:
                pass
        
        wf_service.trg_validate(uid, 'account.invoice', obj_memory.invoice_id, 'action_pending', cr)
        
        return {'type':'ir.actions.act_window_close'}
    
df_invoice_check_contract_relation()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
