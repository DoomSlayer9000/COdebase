from osv import osv
from tools.translate import _


class df_payment_order_sale_wzd(osv.osv_memory):
    _inherit = "df.payment.order.document.base.wzd"

    def validate_documents(self, cr, uid, documents, model, context):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        result = super(df_payment_order_sale_wzd, self).validate_documents(cr, uid, documents, model, context)

        if model == 'account.invoice' and documents[0].type in ('out_invoice', 'out_refund'):
            for m in documents:
                if m.sale_order_id and m.sale_order_id.payable_document_id:
                    pay_doc_lines_objs = m.sale_order_id.payable_document_id.line_ids
                    pay_doc_lines_ids = [p.id for p in pay_doc_lines_objs]
                    df_purchase_payment_order_line_pool = self.pool.get('df.purchase.payment.order.line')
                    comercial_ids = df_purchase_payment_order_line_pool.search(cr, uid, [
                        ('payment_order_line_id', 'in', pay_doc_lines_ids)], context=context)
                    if comercial_ids:
                        related_payment_order = df_purchase_payment_order_line_pool.browse(cr, uid,
                                                                                           comercial_ids[0],
                                                                                           context=context).purchase_payment_order_id.inherit_order_id
                        if related_payment_order.state != 'paid':
                            from_sale = m.sale_order_id and m.sale_order_id.payable_document_id and \
                                    m.sale_order_id.payable_document_id.is_stepped or False
                            if from_sale:
                                raise osv.except_osv(_("Error !"), _(
                                    "The account invoice %s proceed from sale order %s involved in a recovery order." % (
                                        m.name, m.sale_order_id.name)))

        return result


df_payment_order_sale_wzd()
