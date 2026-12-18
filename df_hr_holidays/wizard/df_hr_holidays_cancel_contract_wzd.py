#!/usr/bin/env python 
#-*- coding: utf-8 -*-
from tools.translate import _
from osv import fields, osv, orm

class df_hr_holidays_cancel_contract_wzd( osv.osv_memory):
    
    _name = 'df.hr.holidays.cancel.contract.wzd'
    
    def accept( self, cr, uid, ids, context = None):
        if context and 'action_result' in context:
            subsidiary_ledger_ids = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').search(cr,uid,[('contract_id','=',context['contract_id'])])
            if subsidiary_ledger_ids:
                self.pool.get('df.hr.holidays.subsidiary.ledger.employee').write(cr,uid,subsidiary_ledger_ids,{'holidays_to_be_payed':True})
        return context['action_result']
        
    def cancel( self, cr, uid, ids, context = None):
        return context['action_result']
        
df_hr_holidays_cancel_contract_wzd()


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
