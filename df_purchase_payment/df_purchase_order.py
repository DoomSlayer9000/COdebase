'''
Created on Nov 26, 2012

@author: lofd
'''

from osv import fields, osv
import decimal_precision as dp
import time
import netsvc
from tools.translate import _
from datetime import datetime, date, timedelta


class df_purchase_order(osv.osv):
    _inherit = 'purchase.order'
    
    _columns = {
        'account_advance_id': fields.many2one('account.advance', 'Account Advance Charge', readonly=True),
        'account_advance_check': fields.boolean('Account advance', readonly=True),
        'number_account_advance': fields.related('account_advance_id','number', type='char', string="Number", readonly=True),
        'amount_account_advance': fields.related('account_advance_id','amount', type='float', string="Amount", readonly=True),
    }
    
    _defaults = {
        'account_advance_check':True
    }
    
    def convert_account_advance(self, cr, uid, ids, context=None):
        
        account_advance = self.pool.get('account.advance')
        account_advance_line = self.pool.get('account.advance.line')        
        account_journal = self.pool.get('account.journal')
        vals = { 'type': 'payment' }
        
        for object in self.browse(cr, uid, ids):
            
            if object.account_advance_id:
                raise osv.except_osv(_('Error !'), _('There is another Account advance charge linked with current order named "%s" !') % (object.account_advance_id.name))
            
            vals.update(context)
            journal_id = account_advance._get_journal(cr, uid, vals)
            if not journal_id:
                raise osv.except_osv(_('Invalid action !'), _('Please define default bank/cash journal !'))

            journal = account_journal.browse(cr, uid, journal_id)
            if not journal.default_credit_account_id or not journal.default_debit_account_id:
                raise osv.except_osv(_('Error !'), _('Please define default credit/debit accounts on the journal "%s" !') % (journal.name))
           
            account_id = journal.default_credit_account_id.id or journal.default_debit_account_id.id
            
            account_advance_dict = {
               
               'partner_id': object.partner_id.id,
               'journal_id': journal_id,
               'account_id': account_id,
               'name': str(object.name),
               'amount':object.amount_total,
               'purchase_order_id':object.id,
               'type': 'receipt'
#               'lines_id': ((0, 0, account_advance_line_id)),
            }
            account_advance_id = account_advance.create(cr, uid, account_advance_dict, context)
            account_advance.write(cr, uid, account_advance_id, { 'type': 'payment' }, context)
            
            account_advance_line_dict = {
                
               'amount':object.amount_total,
               'account_id':account_id,
               'account_advance_id': account_advance_id,
               'type': 'dr',
               'name':'Account Advance Payment from the order '+ str(object.name)
               
            }
            account_advance_line_id  = account_advance_line.create(cr, uid, account_advance_line_dict, context)
            
            self.write(cr, uid, ids, { 'account_advance_id': account_advance_id, 'account_advance_check': True, }, context)
            message = _("The Account Advance Payment '%s' has been created.") % (account_advance_id,)
            self.log(cr, uid, object.id, message)
        return True
            
df_purchase_order()

class df_account_advance(osv.osv):
    _inherit = 'account.advance'
    
    _columns = {
        'purchase_order_id':fields.many2one('purchase.order', 'Purchase Order', readonly=True,),
        
    }
    
    def cancel_account_advance(self, cr, uid, ids, context=None):
        model=None
        order_id = []
        
        delete_related_id = context and context.get('delete_related_id',False)
        if delete_related_id:
            for object in self.browse(cr, uid, ids, context):
                if object.type == 'receipt':
                    model = self.pool.get('sale.order')
                    if object.sale_order_id:
                        order_id.append(object.sale_order_id.id)
                elif object.type == 'payment':
                    model = self.pool.get('purchase.order')
                    if object.purchase_order_id:
                        order_id.append(object.purchase_order_id.id)
            
                model.write(cr, uid, order_id, {'account_advance_id': None}, context)
        
        return super(df_account_advance, self).cancel_account_advance(cr, uid, ids, context=context)
    
df_account_advance()