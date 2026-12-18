from osv import osv
from tools.translate import _


class df_payment_order_sale_contract_wzd(osv.osv_memory):
    _inherit = "df.payment.order.document.base.wzd"

    def validate_documents(self, cr, uid, documents, model, context):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        
        if model == 'sale.order':
            contract_id = documents[0].contract_id.id
            contract_obj = self.pool.get('df.contract').browse(cr, uid, contract_id, context=context)
            
            if contract_id==False:
                raise osv.except_osv(_("Error !"),
                                     _("You cannot process a sale order without contract reference."))
            
            if contract_id and not contract_obj.state=='active':
                raise osv.except_osv(_("Error !"),
                                     _("You cannot process a sale order if the contract reference is not in state 'active'."))

        result = super(df_payment_order_sale_contract_wzd, self).validate_documents(cr, uid, documents, model, context)
        return result

df_payment_order_sale_contract_wzd()
