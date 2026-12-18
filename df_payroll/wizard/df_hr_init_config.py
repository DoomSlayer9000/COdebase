# -*- coding: utf-8 -*-
from osv import fields, osv
import time
import datetime
from tools.translate import _
import pooler

class df_hr_init_config(osv.osv_memory):
    _inherit = 'df.hr.init.config'
    
    _columns = {
        'holidays_account_id': fields.many2one('account.account','Holidays Account'),
    }
    
    def _default_account_holidays(self, cr, uid, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        return user.company_id.holidays_account_id.id  if user.company_id and user.company_id.holidays_account_id else None 
        
    _defaults = {
        'holidays_account_id':_default_account_holidays,      
    }
      
    def onchange_company(self, cr, uid, ids, company_id, context=None):
        result = super(df_hr_init_config,self).onchange_company(cr,uid,ids,company_id,context=context)
        if company_id and result and 'value' in result and result['value']:
            company = self.pool.get('res.company').browse(cr, uid, company_id, context=context)
            result['value']['holidays_account_id'] = company.holidays_account_id.id if company.holidays_account_id else None 
        return result  
    
    def _remove_holidays_subsidiary_ledger(self, cr, uid, *args):
        subsidiary_ids = self.pool.get('df.hr.holidays.subsidiary.ledger').search(cr,uid,[],context={})
        self.pool.get('df.hr.holidays.subsidiary.ledger').unlink(cr,uid,subsidiary_ids)
        subsidiary_emp_ids = self.pool.get('df.hr.holidays.subsidiary.ledger.employee').search(cr,uid,[],context={})
        self.pool.get('df.hr.holidays.subsidiary.ledger.employee').unlink(cr,uid,subsidiary_emp_ids)
        #New fields inherits         
        vals = {}  
        vals['holidays_initial_charge_done'] = False 
        self.pool.get('res.company').write(cr,uid,[self.pool.get('res.users').browse(cr,uid,uid).company_id.id],vals, context={})
        return 
    
    def update_company(self, cr, uid, ids, context=None):
        result = super(df_hr_init_config,self).update_company(cr,uid,ids,context=context)
        obj= self.browse(cr,uid,ids[0])
        vals = {}
        #New fields inherits         
        vals['holidays_account_id'] = obj.holidays_account_id.id if obj.holidays_account_id else None 
        vals['holidays_initial_charge_done'] = False 
        self.pool.get('res.company').write(cr,uid,[obj.company_id.id],vals, context=context)
     
df_hr_init_config()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
