from osv import fields, osv
from tools.translate import _

class df_contract_purchase(osv.osv):

    _inherit = 'df.contract'    
    
    _columns = {         
        'purchases_ids': fields.one2many('purchase.order', 'contract_id','Purchases Reference') 
    }
    
    
    def unlink(self, cursor, user, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              df.contract node'.
        @return: Returns to delete node.
        '''
        purchase_order_ids = self.pool.get("purchase.order").search(cursor, user, [('contract_id', 'in', ids)])
        
        super(df_contract_purchase,self).unlink(cursor, user, ids, context=context)
        
        for purchase_order in purchase_order_ids:
            #        if purchase_order_id:
            self.pool.get("purchase.order").write(cursor, user, purchase_order, {'convert':False,'contract_id':None}, context=context)
        
        return True

df_contract_purchase()    

class df_contract_purchases(osv.osv):

    _inherit = 'purchase.order'
    
    def _get_contract_state(self, cr, uid, ids, name, arg, context=None):
        res = {}
        contract_obj = self.pool.get('df.contract')
        for purchase in self.browse(cr, uid, ids, context=context):
            if purchase.contract_id:
                ctto = contract_obj.browse(cr, uid, purchase.contract_id.id, context=context)
                res[purchase.id] = ctto.state
                continue
            else:
                res[purchase.id] = ' '
        return res  
    
    _columns = {         
        'contract_id': fields.many2one('df.contract', 'Contract Reference', help="Number of contract to associate."),
        'convert': fields.boolean('Convert'),
        'contract_state': fields.function(_get_contract_state, string='Contract State', type='char', help="The state of the associate contract."),
    }
    
    def onchange_contract_id(self, cr, uid, ids, contract_id, partner_id, pricelist_id, context=None):
        
        contract_obj = self.pool.get('df.contract')
        res = {
               'contract_state': False,
               'contract_id': False,
               }
        
        domain = [('state','=','active'),('purchases','=',True),('partner_id','=',partner_id),('pricelist_id','=',pricelist_id),('supplement_amount','!=','reduction')]
        if contract_id:
            ctto = contract_obj.browse(cr, uid, contract_id, context=context)
            res['contract_state'] = ctto.state
            res['contract_id'] = [ctto.id]

        return {'value': res, 'domain': {'contract_id': domain} }
    
    def wkf_confirm_order(self, cr, uid, ids, context=None):
        if context is None: 
            context = {'lang': self.pool.get('res.users').browse(cr, uid, [uid], context=context)[0].context_lang}
        todo = []
        for po in self.browse(cr, uid, ids, context=context):
            if not po.order_line:
                raise osv.except_osv(_('Error !'),_('You cannot confirm a purchase order without any lines.'))
            if not po.contract_id:
                raise osv.except_osv(_('Error !'),_('You cannot confirm a purchase order without Contract Reference.'))
            for line in po.order_line:
                if line.state=='approved_request':
                    todo.append(line.id)
            
            message = _("Purchase order '%s' is confirmed.") % (po.name,)
            self.log(cr, uid, po.id, message)
#        current_name = self.name_get(cr, uid, ids)[0][1]
        self.pool.get('purchase.order.line').action_approved(cr, uid, todo, context)
        for id in ids:
            self.write(cr, uid, [id], {'state' : 'approved'}) #, 'validator' : uid
        return True
    
    def purchase_confirm(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        context.update({'active_ids': ids})
        
        order = self.browse(cr, uid, ids[0], context=context)
        contract_obj = self.pool.get('df.contract').browse(cr, uid, order.contract_id.id, context=context)
        
        if isinstance(ids, (int, long)):
            ids = [ids]
        
        if not order.order_line:
                raise osv.except_osv(_("Error !"),
                                 _("You cannot create a Purchase Order without detail lines."))
        if not order.contract_id:
            raise osv.except_osv(_("Error !"),
                                 _("You cannot process a Purchase Order without contract reference."))
            
        if order.contract_id and not contract_obj.state=='active':
            raise osv.except_osv(_("Error !"),
                                 _("You cannot process a Purchase Order if the contract reference is not in state 'active'."))
        
        if order.contract_id and contract_obj.state=='active':
            contract = self.pool.get("df.contract").browse(cr, uid, order.contract_id.id, context)
            if contract.lines_ids:
            
                # obtain the view model
                data_obj = self.pool.get('ir.model.data')
                data_id = data_obj._get_id(cr, uid, 'df_contract_purchases', 'view_purchase_contract_relation_form')
                value = {}
                # retrieve the associated view
                view_id = False
                if data_id:
                    view_id = data_obj.browse(cr, uid, data_id, context=context).res_id
                # create the respectie action wizard that must be launched
                for case in self.browse(cr, uid, ids):
                    context.update({'active_id': case.id})
                    value = {
                        'name':_("Validate detail lines"),
                        'view_mode':'form',
                        'view_type': 'form',
                        'res_model': 'df.purchase.make.contract.relation',
                        'view_id': False,
                        'context': context,
                        'views': [(view_id, 'form')],
                        'type': 'ir.actions.act_window',
                        'target': 'new',
                        'nodestroy': True
                    }
                return value
#            else:
#                self.wkf_confirm_order(cr, uid, ids, context)
             #   wf_service = netsvc.LocalService("workflow")
            #    wf_service.trg_validate(uid, 'purchase.order', obj_memory.offer_id, 'purchase_confirm', cr)
#                super(df_contract_purchases, self).wkf_confirm_order(cr, uid, ids, context)
            
#    def action_pending(self, cr, uid, ids, context=None):
#        if context is None:
#            context = {'lang': self.pool.get('res.users').browse(cr, uid, [uid], context)[0].context_lang}
#        for obj in self.browse(cr, uid, ids, context):    
#            if not obj.order_line:
#                raise osv.except_osv(_('Error !'),_('You cannot pending a purchase order without any lines.'))
#        
#            purchase_order_line_obj = self.pool.get('purchase.order.line')
#            if obj.contract_id:
#                for purchase in self.browse(cr, uid, ids, context=context):
#                    purchase_order_line_obj.write(cr, uid, [l.id for l in  purchase.order_line],
#                         {'state': 'approved_request'})
#                    self.write(cr, uid, ids, {'state': 'approved_request', }, context=context)
#            else:
#                for purchase in self.browse(cr, uid, ids, context=context):
#                    purchase_order_line_obj.write(cr, uid, [l.id for l in  purchase.order_line],
#                                                  {'state': 'pending'})
#                    self.write(cr, uid, ids, {'state': 'pending', }, context=context)
#        return True

df_contract_purchases()


class df_invoice(osv.osv):
 
    _inherit = "account.invoice"
    
    def create(self, cr, uid, vals, context=None):
        if context is None: 
            context = {'lang': self.pool.get('res.users').browse(cr, uid, [uid], context=context)[0].context_lang}
        else:
            context.update({'lang': self.pool.get('res.users').browse(cr, uid, [uid], context=context)[0].context_lang})        
        
        return super(df_invoice, self).create(cr, uid, vals, context)
            
df_invoice()