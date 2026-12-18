# -*-coding:utf-8-*-
from lxml import etree

from osv import fields, osv
from tools.translate import _
import decimal_precision as dp
from datetime import datetime


class df_payment_order_document_base_line_wzd(osv.osv_memory):
    _name = "df.payment.order.document.base.line.wzd"

    _columns = {
        'memory_line': fields.many2one('df.payment.order.document.base.wzd', _('Wizard Reference'), required=True,
                                       ondelete='cascade'),
        'name': fields.char(_('Description'), size=256, required=True, readonly=True),
        'total': fields.float(_('Amount Total'), digits_compute=dp.get_precision('Purchase Price'), required=True,
                              readonly=True),
        'partner_bank_id': fields.many2one('res.partner.bank', _('Partner Bank Account'), readonly=True),
        'date': fields.date(_('Date'), required=True, readonly=True),
        'payment_term_id': fields.many2one('account.payment.term', _('Payment Term'), invisible=True),
        'reference': fields.integer(_('Origin Reference'), required=True, readonly=True),
    }


df_payment_order_document_base_line_wzd()


class df_payment_order_document_base_wzd(osv.osv_memory):
    _name = "df.payment.order.document.base.wzd"
    _description = _("Create Payment Order")

    def validate_documents(self, cr, uid, documents, model, context):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        result = {}
        flag = False
        partner = documents[0].partner_id.id
        partner_msg = _('You can not process documents with different suppliers.')
        payment = True
        check_list = [m.partner_bank_id for m in documents if m.partner_bank_id]
        partner_bank_id = check_list and check_list[0] or False
        state = ('approved_request', 'confirmed')
        if model == 'sale.order':
            state = ('manual',)
            payment = False
            partner_msg = _('You can not process documents with different customers.')
        elif model == 'account.invoice':
            state = ('open',)
            type = documents[0] and documents[0].type or False
            if type == 'out_invoice':
                payment = False
                partner_msg = _('You can not process documents with different customers.')
        msg = _("Purchase Offer must be in 'approved' or 'confirmed' state")
        if model == 'account.invoice':
            msg = _("The selected accounts invoices must be in 'open' state")
        elif model == 'sale.order':
            msg = _("The selected sale orders must be in 'to invoice' state")
        for m in documents:
            if m.partner_id.id != partner:
                raise osv.except_osv(_("Error !"), _(partner_msg))
            if m.state not in state:
                raise osv.except_osv(_("Error !"), _(msg))
            if partner_bank_id and m.partner_bank_id and m.partner_bank_id != partner_bank_id:
                raise osv.except_osv(_("Error !"), _("The selected documents has different partner bank accounts"))
            if m.payable_document_id.is_stepped:
                flag = True
                stepeed_doc = m.payable_document_id
                break
            if model == 'purchase.order' and m.state == 'confirmed':
                for inv in m.invoice_ids:
                    if inv.state in ('paid', 'open'):
                        raise osv.except_osv(_("Error !"),
                                             _(
                                                 "The selected purchase offers already have an invoice in 'paid' or 'open' state"))
            if model == 'sale.order':
                order_policy = m.order_policy
                if order_policy != 'prepaid':
                    raise osv.except_osv(_("Error !"),
                                         _("The order policy in selected orders must be 'Pay before delivery'."))
                for inv in m.invoice_ids:
                    if inv.state in ('paid', 'open'):
                        raise osv.except_osv(_("Error !"),
                                             _(
                                                 "The selected sale orders already have an invoice in 'paid' or 'open' state"))
        if flag:
            steeped_trsl = _("The document %s has been steeped in the order %s.") % (
                stepeed_doc.number, stepeed_doc.order_name)
            raise osv.except_osv(_("Error !"), _(steeped_trsl))

        result['partner_id'] = partner
        result['partner_bank_id'] = partner_bank_id and partner_bank_id.id
        result['payment'] = payment
        return result

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        model = context.get('active_model', False)
        model_obj = self.pool.get(model)
        ids = context and context.get('active_ids', []) or []

        res = super(df_payment_order_document_base_wzd, self).fields_view_get(cr, uid, view_id, view_type, context,
                                                                              toolbar, submenu)

        model_browse = model_obj.browse(cr, uid, ids, context=context)

        result = self.validate_documents(cr, uid, model_browse, model, context=context)

        if view_type in ['form']:
            partner_domain = "[('supplier', '=', True)]"

            document = etree.XML(res['arch'])
            partner_node = document.xpath("//field[@name='partner_id']")[0]
            if not result['payment']:
                partner_domain = "[('customer', '=', True)]"
                partner_node.set('string', _('Customer'))
            partner_node.set('domain', partner_domain)

            partner = result['partner_id']
            partner_bank_node = document.xpath("//field[@name='supplier_bank_account_id']")[0]
            partner_bank_domain = "[('partner_id', '=', " + str(partner) + ")]"
            partner_bank_node.set('domain', partner_bank_domain)

            res['arch'] = etree.tostring(document)

        return res

    def default_get(self, cr, uid, fields, context=None):

        model = context.get('active_model', False)
        model_obj = self.pool.get(model)
        payable_obj = self.pool.get('df.payment.order.payable.document')
        ids = context and context.get('active_ids', []) or []
        model_browse = model_obj.browse(cr, uid, ids, context=context)
        payable_ids = [x.payable_document_id.id for x in model_browse]
        res = super(df_payment_order_document_base_wzd, self).default_get(cr, uid, fields, context=context)
        first_obj = model_browse[0]
        account = first_obj.partner_bank_id and first_obj.partner_bank_id.id or False
        if account:
            res.update({'has_account': True})
        payables_obj = payable_obj.browse(cr, uid, payable_ids, context=context)
        lines = []
        for pay_doc in payables_obj:
            data = {
                'reference': pay_doc.id,
                'name': pay_doc.number,
                'total': pay_doc.total,
                'date': pay_doc.date_field,
                'partner_bank_id': pay_doc.partner_bank_id.id or account
            }
            lines.append(data)
        res.update({'lines_ids': lines})

        return res

    def onchange_account(self, cr, uid, ids, supplier_bank_account_id, partner_id, context=None):
        domain = {'supplier_bank_account_id': [('partner_id', '=', partner_id)]}
        value = {'lines_ids': self._get_lines(cr, uid, supplier_bank_account_id, context)}
        return {'domain': domain, 'value': value}

    def _get_lines(self, cr, uid, supplier_bank_account_id, context=None):
        model = context.get('active_model', False)
        model_obj = self.pool.get(model)
        payable_obj = self.pool.get('df.payment.order.payable.document')
        ids = context and context.get('active_ids', []) or []
        model_browse = model_obj.browse(cr, uid, ids, context=context)
        payable_ids = [x.payable_document_id.id for x in model_browse]
        payables_obj = payable_obj.browse(cr, uid, payable_ids, context=context)
        lines = []
        for pay_doc in payables_obj:
            data = {
                'reference': pay_doc.id,
                'name': pay_doc.number,
                'total': pay_doc.total,
                'date': pay_doc.date_field,
                'partner_bank_id': supplier_bank_account_id,
                'payment_term_id': pay_doc.payment_term_id.id
            }
            lines.append(data)
        return lines

    def default_partner(self, cr, uid, context=None):
        partner = False
        model = context.get('active_model', False)
        if model:
            model_obj = self.pool.get(model)
            ids = context and context.get('active_ids', []) or []
            model_browse = model_obj.browse(cr, uid, ids[0], context=context)
            partner = model_browse.partner_id.id

        return partner

    def default_account(self, cr, uid, context=None):
        account = False
        model = context.get('active_model', False)
        if model:
            model_obj = self.pool.get(model)
            ids = context and context.get('active_ids', []) or []
            model_browse = model_obj.browse(cr, uid, ids[0], context=context)
            account = model_browse.partner_bank_id and model_browse.partner_bank_id.id or False

        return account

    def get_payment_order_dict(self, cr, uid, ids, vals, reconciled, nature, context=None):

        wzd_obj = self.browse(cr, uid, ids[0], context=context)
        payable_doc = self.pool.get('df.payment.order.payable.document')
        move_line_pool = self.pool.get('account.move.line')
        is_debit = vals['is_debit'] if 'is_debit' in vals else False
        payable_doc_line_reference = 'request_order_line_id' if is_debit else 'payment_order_line_id'
        document_lines_reference = 'request_detail_lines_ids' if is_debit else 'purchase_detail_lines_ids'
        payment_term_obj = self.pool.get('account.payment.term')
        record_id = context and context.get('active_id') or False
        active_model = context and context.get('active_model') or False
        payment_term_list = []  # for payment terms
        for wzd_line in wzd_obj.lines_ids:
            order_lines = []
            reference = wzd_line.reference
            doc_date = wzd_line.date
            payment_term_id = wzd_line.payment_term_id.id
            pay_doc = payable_doc.browse(cr, uid, reference, context=context)
            if reconciled:
                move_line1_id = self.pool.get(active_model).move_line_id_payment_get(cr, uid, [int(record_id)])
                for move_line in move_line_pool.browse(cr, uid, move_line1_id, context):
                    for line in pay_doc.line_ids:
                        origin = line.origin_number or 'Empty'
                        if not line.financial_id:
                            raise osv.except_osv(_("Error !"), _(
                                "The product %s does not have a financial indicator related. Please go to Product Menu and select one.") % line.product_id.name_template)
                        subtotal = line.price_subtotal
                        payment_term_list = payment_term_obj.compute(cr, uid, payment_term_id, value=subtotal,
                                                                      date_ref=doc_date)
                        if payment_term_list:
                            subtotal = [payment_term[1] for payment_term in payment_term_list if
                                        payment_term[0] == move_line.date_maturity]
                            if subtotal:
                                subtotal = subtotal[0]
                        data = {
                            'reference': origin + '/' + str(line.name),
                            'financial_id': line.financial_id.id,
                            'account_analytic_id': line.account_analytic_id.id,
                            'amount': subtotal,
                            'solicited_amount': subtotal,
                             payable_doc_line_reference: line.id,
                            'reconciled': reconciled,
                            'nature': nature,
                            'move_line1_id': move_line.id
                        }
                        order_lines.append((0, 0, data))
                    # Add taxes
                    taxes_obj = []
                    model_id = self.pool.get(active_model).search(cr,
                              uid, [('payable_document_id', '=', pay_doc.id),])
                    model_obj = self.pool.get(active_model).browse(cr, uid,
                                                                   model_id[0])
                    # If the model is account.invoice
                    if hasattr(model_obj, "tax_line"):
                        taxes_obj = model_obj.tax_line
                    for tax in taxes_obj:
                        if not tax.indicator_id:
                            raise osv.except_osv(_("Error !"), _(
                            "The tax %s does not have a financial indicator" +
                            " related. Please go to Tax Menu and select one.") 
                                                                    % tax.name)  
                        tax_data = {
                                    'reference': tax.name,
                                    'financial_id': tax.indicator_id.id,
                                    'account_analytic_id': False,
                                    'amount': tax.amount,
                                    'solicited_amount': tax.amount,
                                    payable_doc_line_reference: line.id,
                                    'reconciled': reconciled,
                                    'nature': nature,
                                    'move_line1_id': move_line.id
                                    }
                        order_lines.append((0, 0, tax_data))
                    vals['reception_date'] = move_line.date_maturity if \
                            move_line.date_maturity else vals['reception_date']
                    vals[document_lines_reference] = order_lines
                    context['nature'] = nature
                    context['no_validate'] = True
                    document = "df.purchase.request.order" if is_debit else "df.purchase.payment.order"
                    order_obj = self.pool.get(document)
                    order_id = order_obj.create(cr, uid, vals, context=context)
                    if is_debit:
                        request_order_id = order_obj.browse(cr, uid, order_id, context=context).request_order_id.id
                        self.pool.get('df.payment.request').payment_request_open(cr, uid, request_order_id, context=context)
                    order_lines = []
            else:
                for line in pay_doc.line_ids:
                    origin = line.origin_number or 'Empty'
                    if not line.financial_id:
                        raise osv.except_osv(_("Error !"), _(
                            "The product %s does not have a financial indicator related. Please go to Product Menu and select one.") % line.product_id.name_template)
                    subtotal = line.price_subtotal

                    data = {
                        'reference': origin + '/' + str(line.name),
                        'financial_id': line.financial_id.id,
                        'account_analytic_id': line.account_analytic_id.id,
                        'amount': subtotal,
                        'solicited_amount': subtotal,
                        payable_doc_line_reference: line.id,
                        'reconciled': reconciled,
                        'nature': nature
                    }
                    order_lines.append((0, 0, data))
                    model_id = self.pool.get(active_model).search(cr,
                          uid, [('payable_document_id', '=', pay_doc.id),])
                    model_obj = self.pool.get(active_model).browse(cr, uid,
                                                               model_id[0])
                    for order_line_obj in model_obj.order_line:
                        if order_line_obj.\
                                        payable_document_line_id.id == line.id:
                            taxes_order_line = []
                            # If the model is purchase.order.line
                            if hasattr(order_line_obj, "taxes_id"):
                                taxes_order_line = order_line_obj.taxes_id
                            # If the model is sale.order.line 
                            elif hasattr(order_line_obj, "tax_id"):
                                taxes_order_line = order_line_obj.tax_id
                            for tax_order_line in taxes_order_line:
                                tax_data = self.\
                                   prepare_tax_data(cr, uid, tax_order_line,
                                    order_line_obj, payable_doc_line_reference,
                                    line.id, reconciled, nature,
                                    order_line_obj.price_unit)
                                order_lines.append((0, 0, tax_data))
                vals[document_lines_reference] = order_lines
                vals[document_lines_reference] = order_lines
                context['nature'] = nature
                context['no_validate'] = True
                document = "df.purchase.request.order" if is_debit else "df.purchase.payment.order"
                order_obj = self.pool.get(document)
                order_id = order_obj.create(cr, uid, vals, context=context)
                if is_debit:
                    request_order_id = order_obj.browse(cr, uid, order_id, context=context).request_order_id.id
                    self.pool.get('df.payment.request').payment_request_open(cr, uid, request_order_id, context=context)
        del context['no_validate']
        del context['nature']
        return True
    
    def prepare_tax_data(self, cr, uid, tax_order_line, order_line_obj,
                         payable_doc_line_reference, line_id, reconciled,
                         nature, price_unit):
        tax_obj = self.pool.get('account.tax')
        if not tax_order_line.indicator_id:
            raise osv.except_osv(_("Error !"), _(
               "The tax %s does not have a financial indicator related. "
               "Please go to Tax Menu and select one.") % tax_order_line.name)
#        amount_tax = 0.0
        discount = 0.0
        quantity = 0.0
        # If the model is sale.order.line
        if hasattr(order_line_obj, "discount"):
            discount = order_line_obj.discount
            quantity = order_line_obj.product_uom_qty
        # If the model is purchase.order.line
        else:
            quantity = order_line_obj.product_qty
        tax = tax_obj.compute_all(cr, uid, [tax_order_line],
                                (price_unit * (1 + (discount) / 100.0)),
                                quantity, None, order_line_obj.product_id,
                                order_line_obj.order_id.partner_id)['taxes'][0]
        tax_data = {
            'reference': tax['name'],
            'financial_id': tax['indicator_id'],
            'account_analytic_id': False,
            'amount': tax['amount'],
            'solicited_amount': tax['amount'],
            payable_doc_line_reference: line_id,
            'reconciled': reconciled,
            'nature': nature,
            }
        return tax_data

    def create_order(self, cr, uid, ids, context=None):

        wzd_obj = self.browse(cr, uid, ids[0], context=context)

        if not wzd_obj.lines_ids:
            raise osv.except_osv(_("Error !"), _("At least one document is required"))

        record_id = context and context.get('active_id') or False
        active_model = context and context.get('active_model') or False
        model_obj = self.pool.get(active_model).browse(cr, uid, record_id, context=context)
        is_debit = True

        reconciled = False  # Additional field added to payment order to reconcilied invoice
        nature = 'debit'
        if active_model == 'account.invoice':
            reconciled = True
            if model_obj.type == 'out_invoice':
                is_debit = False
                nature = 'credit'
        if active_model == 'sale.order':
            is_debit = False
            nature = 'credit'
        today = datetime.today().strftime("%Y-%m-%d")
        vals = {
            'partner_id': wzd_obj.partner_id.id,
            'partner_bank_account_id': wzd_obj.supplier_bank_account_id.id,
            'is_debit': is_debit,
            'emission_date': today,
            'reception_date': today
        }

        if is_debit:
            vals.update({'provenance': 'purchase'})
        else:
            vals.update({'provenance': 'sale'})
        self.get_payment_order_dict(cr, uid, ids, vals, reconciled, nature, context)

        return {'type': 'ir.actions.act_window_close'}

    _columns = {
        'partner_id': fields.many2one('res.partner', 'Supplier', required=True, readonly=True),
        'supplier_bank_account_id': fields.many2one('res.partner.bank', 'Bank Account', required=True),
        'has_account': fields.boolean('Has Account'),
        'lines_ids': fields.one2many('df.payment.order.document.base.line.wzd', 'memory_line', 'Detail lines'),
    }

    _defaults = {
        'partner_id': default_partner,
        'supplier_bank_account_id': default_account,
        'has_account': False
    }


df_payment_order_document_base_wzd()
