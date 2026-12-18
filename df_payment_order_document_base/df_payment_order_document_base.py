# coding=utf-8
from datetime import date

from osv import fields, osv
import decimal_precision as dp
from tools.translate import _


class df_payable_document(osv.osv):
        
    _name = 'df.payment.order.payable.document'
    
    def _get_model_fields_list(self, doc):
        res_fields = ['name', 'partner_id', 'company_id', 'partner_bank_id', 'amount_total']
        number = 'name'
        date_field = 'date_order'
        if 'account.invoice' == doc.model:
            number = 'number'
            date_field = 'emission_date_invoice'
            res_fields.append('currency_id')
        if doc.model != 'purchase.order':
            payment_term = 'payment_term'
            res_fields.append(payment_term)

        res_fields.append(number)
        res_fields.append(date_field)
        return res_fields
    
    def _get_model_fields_dict(self, cr, uid, doc, data, context=None):
        res = {}
        res[doc.id] = {
                       'name': '',
                       'partner_id': False,
                       'company_id': False,
                       'number': '',
                       'total': 0.0,
                       'partner_bank_id': False,
                       'date_field': False,
                       }
        number = 'number' if 'account.invoice' == doc.model else 'name'
        date_field = 'emission_date_invoice' if 'account.invoice' == doc.model else 'date_order'
        ioc_model = self.pool.get(doc.model)
        ioc_field = ioc_model._inherits[self._name]            
        ioc_ids = ioc_model.search(cr, uid, [(ioc_field, '=', doc.id)], context=context)
#        if doc.model in ['purchase.order', 'sale.order']:
#            order_obj = ioc_model.browse(cr, uid, ioc_ids[0], context=context)
#            currency_id = order_obj.pricelist_id.currency_id
#        currency_tuple = data['currency_id'] if 'account.invoice' == doc.model else (currency_id.id, currency_id.symbol)
#        currency = currency_tuple[0]        
        res[doc.id].update({
               'name': data['name'],
               'partner_id': data['partner_id'],
               'company_id': data['company_id'],
               'number': data[number],
               'date_field': data[date_field],
               'total': data['amount_total'],
               'partner_bank_id': data['partner_bank_id'],
               })
        if doc.model != 'purchase.order':
            res[doc.id].update({'payment_term_id': data['payment_term']})

        return res
    
    def _get_model_data(self, cr, uid, ids, field, arg, context=None):
        res = {}
        for doc in self.browse(cr, uid, ids, context=context):
            
            ioc_model = self.pool.get(doc.model)
            ioc_field = ioc_model._inherits[self._name]            
            ioc_ids = ioc_model.search(cr, uid, [(ioc_field, '=', doc.id)], context=context)
            # _get_model_fields_list
            res_fields = self._get_model_fields_list(doc)
            data = ioc_model.read(cr, uid, ioc_ids[0], res_fields, context=context)
            # _get_model_fields_dict
            res.update(self._get_model_fields_dict(cr, uid, doc, data, context))
        return res
    
    def _get_related_doc_type(self, cr, uid, ids, field, arg, context=None):
        res = {}
        for doc in self.browse(cr, uid, ids, context):
            type = 'payment.request'
            res[doc.id] = type
            model = doc.model
            if model == 'sale.order':
                type = 'payment.order'
            if model == 'account.invoice':
                ioc_model = self.pool.get(doc.model)
                ioc_field = ioc_model._inherits[self._name]            
                ioc_ids = ioc_model.search(cr, uid, [(ioc_field, '=', doc.id)], context=context)
                data = ioc_model.read(cr, uid, ioc_ids[0], ['type'], context=context)
                invoice_type = data['type']
                if invoice_type == 'out_invoice':
                    type = 'payment.order'
            res[doc.id] = type
        return res
    
    def _stepped(self, cr, uid, ids, field, arg, context=None):
        res = {}
        for pay_doc in self.browse(cr, uid, ids, context=context):
            related_doc_type = pay_doc.related_document_type
            model = 'df.purchase.payment.request.line'
            relation_field = 'request_order_line_id'
            if related_doc_type == 'payment.order':
                model = 'df.purchase.payment.order.line'
                relation_field = 'payment_order_line_id'
            res[pay_doc.id] = {'is_stepped': False}
            lines_ids = [x.id for x in pay_doc.line_ids]
            purch_pay_order_ln = self.pool.get(model)
            purch_pay_order_ln_ids = purch_pay_order_ln.search(cr, uid, [(relation_field, 'in', lines_ids)], context=context)
            if purch_pay_order_ln_ids:
               for line in purch_pay_order_ln.browse(cr, uid, purch_pay_order_ln_ids, context=context):
                   if line.state not in ['rejected', 'canceled']:
                       reference_order = line.payment_order_id if related_doc_type == 'payment.order' else line.payment_request_id
                       res[pay_doc.id].update({
                                'stepped_currency': reference_order.partner_bank_account_id.currency.id,
                                'is_stepped': True,
                                'order_name': reference_order.name
                                })
                       break 
        return res
    
    def _get_residual(self, cr, uid, ids, field, arg, context=None):
        res = {}
        document_obj = self.browse(cr, uid, ids, context)
        for doc in document_obj:
            total = 0
            for line in doc.line_ids:
                total += line.residual
            res[doc.id] = total
        return res
    
    
    _columns = {
        'name': fields.function(_get_model_data, type='char', string='Model Reference', method=True,
                                readonly=True, multi='ref_field'),
        'number': fields.function(_get_model_data, type='char', string='Number', method=True,
                                readonly=True, multi='ref_field'),
        'partner_id': fields.function(_get_model_data, type='many2one', relation='res.partner',
                                      string='Supplier', method=True,
                                readonly=True, multi='ref_field'),
        'payment_term_id': fields.function(_get_model_data, type='many2one', relation='account.payment.term',
                                      string='Payment Term', method=True,
                                readonly=True, multi='ref_field'),
        'company_id': fields.function(_get_model_data, type='many2one', relation='res.company',
                                      string='Bank Account', method=True,
                                readonly=True, multi='ref_field'),
        'currency_id': fields.function(_get_model_data, type='many2one', relation='res.currency',
                                       string='Currency', method=True,
                                       readonly=True, multi='ref_field'),
        'date_field': fields.function(_get_model_data, type='date', string='Date', method=True,
                                       readonly=True, multi='ref_field'),
        'partner_bank_id': fields.function(_get_model_data, type='many2one', relation='res.partner.bank',
                                       string='Partner Bank Account', method=True,
                                       readonly=True, multi='ref_field'),
        'total': fields.function(_get_model_data, type='float', string='Amount Total', method=True,
                                readonly=True, multi='ref_field'),
        'stepped_currency': fields.function(_stepped, type='integer', string='Stepped Currency', method=True,
                        readonly=True, multi='stepped'),
        'order_name': fields.function(_stepped, type='char', string='Related Order Name', method=True,
                        readonly=True, multi='stepped'),
        'is_stepped': fields.function(_stepped, type='boolean', string='Is Stepped', method=True,
                                readonly=True, multi='stepped'),
        'residual_amount': fields.function(_get_residual, digits_compute=dp.get_precision('Purchase'), string='Pending', method=True,
                        readonly=True),
        'related_document_type': fields.function(_get_related_doc_type, type='char', string='Related Document Type', method=True,
                                readonly=True),
        'model': fields.char('Reference Model', size=30, required=True, invisible=True, readonly=True),
        'line_ids': fields.one2many('df.payment.order.payable.document.line', 'payable_document_id'),
        }
    
df_payable_document()

class df_payable_document_line(osv.osv):
    
    _name = 'df.payment.order.payable.document.line'
    
    def _get_model_fields_list(self, doc_line):
        res_fields = ['name', 'product_id', 'account_analytic_id', 'price_subtotal', 'state']
        return res_fields
    
    def _get_model_fields_dict(self, cr, uid, doc_line, data, outcome):
        res = {}
        res[doc_line.id] = {
                            'model_id': 0,
                            'name': '',
                            'product_id': False,
                            'account_analytic_id': False,
                            'state': 'draft'
                            }
        origin = doc_line.payable_document_id.number
        product_id = data['product_id'] and data['product_id'][0] or False
        product_obj = product_id and self.pool.get('product.product').browse(cr, uid, product_id, None) or False
        indicator = product_obj and product_obj.income_indicator_id
        if not outcome:
            indicator = product_obj and product_obj.outcome_indicator_id
        tuple = (indicator.id, indicator.name) if indicator else False
        res[doc_line.id].update({
               'name': data['name'],
               'price_subtotal': data['price_subtotal'],
               'product_id': data['product_id'],
               'financial_id': tuple,
               'account_analytic_id': data['account_analytic_id'],
               'origin_number': origin,
               'state': data['state']
               })
        
        return res   
    
    def _get_model_data(self, cr, uid, ids, field, arg, context=None):
        res = {}
        for doc_line in self.browse(cr, uid, ids, context=context):
            ioc_model = self.pool.get(doc_line.model)
            ioc_field = ioc_model._inherits[self._name]            
            ioc_ids = ioc_model.search(cr, uid, [(ioc_field, '=', doc_line.id)], context=context)
            # _get_model_fields_list
            res_fields = self._get_model_fields_list(doc_line)
            data = ioc_model.read(cr, uid, ioc_ids[0], res_fields, context=context)
            # _get_model_fields_dict
            outcome = True
            if doc_line.model == 'sale.order.line':
                outcome = False
            elif doc_line.model == 'account.invoice.line':
                type = self.pool.get('account.invoice.line').browse(cr, uid, data['id'], context=context).invoice_id.type
                if type == 'out_invoice':
                    outcome = False                 
            res.update(self._get_model_fields_dict(cr, uid, doc_line, data, outcome))
        return res
    
    def _any_payable_stepped(self, cr, uid, ids, context=None):
        stepped = (False, -1)
        line_objs = self.browse(cr, uid, ids, context)
        payable_doc_ids = list(frozenset([x.payable_document_id.id for x in line_objs]))
        payable = self.pool.get('df.payment.order.payable.document')
        for pay_doc in payable.browse(cr, uid, payable_doc_ids, context):
            if pay_doc.is_stepped:
                stepped = (True, pay_doc.stepped_currency)
                break
        return stepped
    
    def _get_residual(self, cr, uid, ids, field, arg, context=None):
        
        res = {}
        cur_obj = self.pool.get('res.currency')
        first_line = self.browse(cr, uid, ids[0], context=context)
        related_pay_doc = first_line.payable_document_id
        company_id = self.pool.get('res.company')._company_default_get(cr, uid,
                                        'df.payment.order.payable.document.line', context=context)
        company = self.pool.get('res.company').browse(cr, uid, company_id,
                                                            context=context)
        base_currency = related_pay_doc.currency_id.id
        change_currency = company.currency_id.id  # Moneda base de la company
        stepped_currency = self._any_payable_stepped(cr, uid, ids)
        change = base_currency not in [x.currency.id for x in company.bank_ids] or stepped_currency[0]
        
        if stepped_currency[0]:
           change_currency = stepped_currency[1]  # Moneda tramitada 
        
        for doc_line in self.browse(cr, uid, ids, context=context):
            related_doc_type = doc_line.payable_document_id.related_document_type
            model = 'df.purchase.payment.request.line'
            relation_field = 'request_order_line_id'
            if related_doc_type == 'payment.order':
                model = 'df.purchase.payment.order.line'
                relation_field = 'payment_order_line_id'
                 
            ppl_ids = self.pool.get(model).search(cr, uid, [(relation_field, '=', doc_line.id)], context=context)
            mult = doc_line.price_subtotal
            amount = mult if not change else cur_obj.compute(cr, uid, base_currency, change_currency, mult, context=context)
            if ppl_ids:
                pl_obj = self.pool.get(model).browse(cr, uid, ppl_ids, context=context)
                if model == 'df.purchase.payment.request.line':
                    po_ids = [x.inherit_request_line_id.id for x in pl_obj]
                else:
                    po_ids = [x.inherit_order_line_id.id for x in pl_obj]
                total = 0.0
                if po_ids:
                    finance_model = 'df.payment.order.line' if model == 'df.purchase.payment.order.line' else 'df.payment.request.line'
                    # is_stepped = related_pay_doc.is_stepped
                    po_obj = self.pool.get(finance_model).browse(cr, uid, po_ids, context=context)
                    for x in po_obj:
                         if x.state not in ['rejected', 'canceled']:
                             total += x.amount  
                    res[doc_line.id] = round(amount - total, 5)
            else:
                res[doc_line.id] = amount

        return res
    
    
    _columns = {
        'name': fields.function(_get_model_data, type='char', string='Description', method=True,
                                readonly=True, multi='ref_field'),
        'state': fields.function(_get_model_data, type='char', string='State', method=True,
                                readonly=True, multi='ref_field'),
        'origin_number': fields.function(_get_model_data, type='char', string='Origin', method=True,
                                readonly=True, multi='ref_field'),
        'price_subtotal': fields.function(_get_model_data, type='float', string='Subtotal', method=True,
                                readonly=True, multi='ref_field'),
        'product_id': fields.function(_get_model_data, type='many2one', string='Product',
                                        relation='product.product', method=True, readonly=True, multi='ref_field'),
        'financial_id': fields.function(_get_model_data, type='many2one', string='Indicator',
                                        relation='df.indicator', method=True, readonly=True, multi='ref_field'),
        'account_analytic_id': fields.function(_get_model_data, type='many2one', string='Analytic Account', method=True,
                                readonly=True, multi='ref_field', relation='account.analytic.account'),
        'residual': fields.function(_get_residual, digits_compute=dp.get_precision('Payment Term'), string='Residual', method=True,
                                readonly=True),
        'model': fields.char('Reference Model', size=30, required=True, invisible=True, readonly=True),
        'payable_document_id': fields.many2one('df.payment.order.payable.document', required=False, ondelete='cascade'),
        }
    
df_payable_document_line()


class df_payment_order_extension(osv.osv):
    
    _name = 'df.payment.order'
    _inherit = 'df.payment.order'
    
    def __init__(self, pool, cr):

        sale = tuple(['sale', _('Sale')])
        if sale not in self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(sale)
            
        purchase = tuple(['purchase', _('Purchase')])
        if purchase not in self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(purchase)    
        
        super(df_payment_order_extension, self).__init__(pool, cr)
    
    def _validate(self, cr, uid, ids, context=None):
        if not context or not 'no_validate' in context or not context['no_validate']:
            super(df_payment_order_extension, self)._validate(cr, uid, ids, context=context)
        
df_payment_order_extension()

class df_request_order_extension(osv.osv):
    
    _name = 'df.payment.request'
    _inherit = 'df.payment.request'
    
    def __init__(self, pool, cr):

        purchase = tuple(['purchase', _('Purchase')])
        if purchase not in self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(purchase)
        
        super(df_request_order_extension, self).__init__(pool, cr)
    
    def _validate(self, cr, uid, ids, context=None):
        if not context or not 'no_validate' in context or not context['no_validate']:
            super(df_request_order_extension, self)._validate(cr, uid, ids, context=context)
        
df_request_order_extension()

    
class df_purchase_payment_order(osv.osv):
    
    _name = 'df.purchase.payment.order'
    _inherits = {'df.payment.order': 'inherit_order_id'}
    
    _columns = {
        'inherit_order_id': fields.many2one('df.payment.order', required=True, ondelete='cascade'),
        'purchase_detail_lines_ids': fields.one2many('df.purchase.payment.order.line', 'purchase_payment_order_id'),
        }
    
    _defaults = {
        'emission_date': lambda * a: date.today().strftime('%Y-%m-%d'),
        }  
    
    
df_purchase_payment_order()


class df_purchase_payment_order_line(osv.osv):
    
    _name = 'df.purchase.payment.order.line'
    _inherits = {'df.payment.order.line': 'inherit_order_line_id'}
    
    def create(self, cr, uid, vals, context=None):
        """
        Function create: We override the create function in df.purchase.payment.order.line model.

        @param vals: the current values for all fields to save,

        @return: Returns the function 'create' with the new values​​.
        """

        if 'purchase_payment_order_id' in vals:
            data = self.pool.get('df.purchase.payment.order').read(cr, uid, vals['purchase_payment_order_id'], ['inherit_order_id'], context=context)
            
            if data:
                vals['payment_order_id'] = data['inherit_order_id'][0]
        
        return super(df_purchase_payment_order_line, self).create(cr, uid, vals, context=context)
    
    def write(self, cr, uid, ids, vals, context=None):

        if 'purchase_payment_order_id' in vals:
            data = self.pool.get('df.purchase.payment.order').read(cr, uid, vals['purchase_payment_order_id'], ['inherit_order_id'], context=context)
        
        if data:
            vals['payment_order_id'] = data['inherit_order_id'][0]
        
        return super(df_purchase_payment_order_line, self).write(cr, uid, ids, vals, context=context)
    
    _columns = {
        'purchase_payment_order_id': fields.many2one('df.purchase.payment.order', required=True, ondelete='cascade'),
        'payment_order_line_id': fields.many2one('df.payment.order.payable.document.line', required=True, ondelete='restrict'),
        'inherit_order_line_id':fields.many2one('df.payment.order.line', required=True, ondelete='cascade'),
        }
    
df_purchase_payment_order_line()


class df_purchase_request_order(osv.osv):
    
    _name = 'df.purchase.request.order'
    _inherits = {'df.payment.request': 'request_order_id'}
    
    _columns = {
        'request_order_id': fields.many2one('df.payment.request', required=True, ondelete='cascade'),
        'request_detail_lines_ids': fields.one2many('df.purchase.payment.request.line', 'request_payment_order_id'),
        }
    
    _defaults = {
        'emission_date': lambda * a: date.today().strftime('%Y-%m-%d'),
        }  
    
    
df_purchase_request_order()


class df_purchase_request_order_line(osv.osv):
    
    _name = 'df.purchase.payment.request.line'
    _inherits = {'df.payment.request.line': 'inherit_request_line_id'}
    
    def create(self, cr, uid, vals, context=None):
        """
        Function create: We override the create function in df.purchase.payment.request.line model.

        @param vals: the current values for all fields to save,

        @return: Returns the function 'create' with the new values​​.
        """
        if 'request_payment_order_id' in vals:
            data = self.pool.get('df.purchase.request.order').read(cr, uid, vals['request_payment_order_id'], ['request_order_id'], context=context)
            
            if data:
                vals['payment_request_id'] = data['request_order_id'][0]
        
        return super(df_purchase_request_order_line, self).create(cr, uid, vals, context=context)
    
    def write(self, cr, uid, ids, vals, context=None):

        if 'request_payment_order_id' in vals:
            data = self.pool.get('df.purchase.request.order').read(cr, uid, vals['request_payment_order_id'], ['request_order_id'], context=context)
        
        if data:
            vals['payment_request_id'] = data['request_order_id'][0]
        
        return super(df_purchase_request_order_line, self).write(cr, uid, ids, vals, context=context)
    
    _columns = {
        'request_payment_order_id': fields.many2one('df.purchase.request.order', required=True, ondelete='cascade'),
        'request_order_line_id': fields.many2one('df.payment.order.payable.document.line', required=True, ondelete='restrict'),
        'inherit_request_line_id':fields.many2one('df.payment.request.line', required=True, ondelete='cascade'),
        }
    
df_purchase_request_order_line()
