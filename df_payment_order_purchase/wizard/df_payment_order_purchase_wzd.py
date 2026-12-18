from osv import osv
from tools.translate import _


class df_payment_order_purchase_wzd(osv.osv_memory):
    _inherit = "df.payment.order.document.base.wzd"

    def validate_documents(self, cr, uid, documents, model, context):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        result = super(df_payment_order_purchase_wzd, self).validate_documents(cr, uid, documents, model, context)
        if model == 'account.invoice' and documents[0].type in ('in_invoice', 'in_refund'):
            for m in documents:
                purchase_order_ids = self.pool.get('purchase.order').search(cr, uid, [])
                purchase_objs = self.pool.get('purchase.order').browse(cr, uid, purchase_order_ids, context)
                purchase_with_invoices = [p for p in purchase_objs if len(p.invoice_ids) > 0]
                invoice_purchase_dict = {}
                for purchase in purchase_with_invoices:
                    p_id = purchase.id
                    ids = [invoice.id for invoice in purchase.invoice_ids]
                    invoice_purchase_dict[p_id] = ids

                for k in invoice_purchase_dict.keys():
                    if m.id in invoice_purchase_dict[k]:
                        purchase_obj = self.pool.get('purchase.order').browse(cr, uid, k, context)
                        pay_doc_lines_objs = purchase_obj.payable_document_id.line_ids
                        pay_doc_lines_ids = [p.id for p in pay_doc_lines_objs]
                        df_purchase_payment_request_line_pool = self.pool.get(
                            'df.purchase.payment.request.line')
                        comercial_ids = df_purchase_payment_request_line_pool.search(cr, uid, [
                            ('request_order_line_id', 'in', pay_doc_lines_ids)], context=context)
                        if comercial_ids:
                            related_payment_request = df_purchase_payment_request_line_pool.browse(cr, uid,
                                                                                                   comercial_ids[
                                                                                                       0],
                                                                                                   context=context).request_payment_order_id.request_order_id
                            if related_payment_request.state != 'paid':
                                from_purchase = purchase_obj.payable_document_id.is_stepped
                                if from_purchase:
                                    raise osv.except_osv(_("Error !"), _(
                                        "The account invoice %s proceed from purchase order %s involved in a payment request." % (
                                            m.number, purchase_obj.name)))
        return result


df_payment_order_purchase_wzd()
