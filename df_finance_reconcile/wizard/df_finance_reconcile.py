# -*- coding: utf-8 -*-
from osv import osv, fields
from tools.translate import _
import decimal_precision as dp
import time


class df_finance_reconcile(osv.osv_memory):
    _name = 'df.finance.reconcile'

    _columns = {
        'type': fields.selection([
            ('payment', 'Payment'),
            ('receipt', 'Receipt'),
            ], 'Default Type', readonly=True, invisible=True),
        'source': fields.char('Source', size=64, readonly=True,
                              invisible=True),
        'source_id': fields.integer('Source Id', size=64, readonly=True,
                                    invisible=True),
        'partner_id': fields.many2one('res.partner', 'Partner', readonly=True,
                                      invisible=True),
        'reconcile_document_ids': fields.one2many(),
        'reconcile_invoice_ids': fields.one2many(),
        }

    def default_get(self, cr, uid, fields_list, context=None):
        if context is None:
            context = {}
        res = super(df_finance_reconcile, self).default_get(cr, uid, fields_list,
                                                            context=context)
        document_ids = []
        invoice_ids = []
        document_pool = self.pool.get('df.finance.document')
        invoice_pool = self.pool.get('account.invoice')
        partner_id = context.get('default_partner_id')
        if 'partner_id' in fields_list:
            res['partner_id'] = partner_id
        if 'type' in fields_list:
            res['type'] = context.get('type')
        if 'source' in fields_list:
            res['source'] = context.get('default_source', 'unknow')
        if 'source_id' in fields_list:
            res['source_id'] = context.get('default_source_id')
        if 'reconcile_document_ids' in fields_list:
            # from invoice to documents
            if context.get('default_source', 'unknow') == 'invoice':
                # search all documents with a residual value for that partner
                ids = document_pool.search(cr, uid, [
                            ('partner_id', '=', partner_id),
                            ('nature', '=', ('credit'
                                             if context.get('type') == 'receipt'
                                             else 'debit')),
                            ('residual', '>', 0.0),
                            ], context=context)
                # compute the max amount to pay
                amount = 0.0
                for d in document_pool.browse(cr, uid, ids, context=context):
                    amount += d.residual
                amount_topay = min(amount, context.get('default_amount', 0.0))
                # mark document as conciliated if is used completely
                amount_available = amount_topay
                for d in document_pool.browse(cr, uid, ids, context=context):
                    if amount_available <= 0.0:
                        break
                    amount_payed = min(d.residual, abs(amount_available))
                    rc = {
                        'name': d.name,
                        'amount_original': d.residual,
                        'amount': amount_payed,
                        'move_id': d.reconcile_move_id.id,
                        }
                    amount_available -= amount_payed
                    rc['reconcile'] = rc['amount_original'] == amount_payed
                    document_ids.append(rc)
            res['reconcile_document_ids'] = document_ids
        if 'reconcile_invoice_ids' in fields_list:
            # from document to invoices
            if context.get('default_source', 'unknow') == 'document':
                # search all pending of payment invoice for that partner
                invoice_type = []
                if context.get('type') == 'receipt':
                    invoice_type = ['out_refund', 'out_invoice']
                else:
                    invoice_type = ['in_refund', 'in_invoice']
                ids = invoice_pool.search(cr, uid, [
                            ('partner_id', '=', partner_id),
                            ('type', 'in', invoice_type),
                            ('residual', '>', 0.0),
                            ], context=context)
                # compute the max amount to pay
                amount = 0.0
                for i in invoice_pool.browse(cr, uid, ids, context=context):
                    amount += i.residual
                amount_topay = min(amount, context.get('default_amount', 0.0))
                # mark invoice as conciliated if is used completely
                amount_available = amount_topay
                for i in invoice_pool.browse(cr, uid, ids, context=context):
                    if amount_available <= 0.0:
                        break
                    amount_payed = min(i.residual, abs(amount_available))
                    rc = {
                        'name': i.number,
                        'amount_original': i.residual,
                        'amount': amount_payed,
                        'move_id': i.move_id.id,
                        }
                    amount_available -= amount_payed
                    rc['reconcile'] = rc['amount_original'] == amount_payed
                    invoice_ids.append(rc)
            res['reconcile_invoice_ids'] = invoice_ids

        return res

    def applay(self, cr, uid, ids, context=None):
        move_line_pool = self.pool.get('account.move.line')
        document_pool = self.pool.get('df.finance.document')
        invoice_pool = self.pool.get('account.invoice')
        for this in self.browse(cr, uid, ids, context=context):
            reconcile_lines = []
            reconcile_partial_lines = []
            refund = {}
            # obtain the movement's type to request
            ttype = this.type
            partner_id = this.partner_id.id
            account_type = 'payable' if ttype == 'payment' else 'receivable'
            # obtain the account move line of the source model
            model = invoice_pool if this.source == 'invoice' else document_pool
            model_id = model.browse(cr, uid, this.source_id, context=context)
            move_id = (model_id.move_id.id
                            if this.source == 'invoice'
                            else model_id.reconcile_move_id.id)
            line_ids = move_line_pool.search(cr, uid, [
                                        ('state', '=', 'valid'),
                                        ('account_id.type', '=', account_type),
                                        ('reconcile_id', '=', False),
                                        ('partner_id', '=', partner_id),
                                        ('move_id', '=', move_id),
                                        ], context=context)
            line_ids.reverse()
            # set this lines as partial reconcile lines
            reconcile_partial_lines.extend(line_ids)

            reconcile_ids = (this.reconcile_document_ids
                                if this.source == 'invoice'
                                else this.reconcile_invoice_ids)
            for reconcile in reconcile_ids:
                if not reconcile.amount:
                    break
                # obtain the amount to pay
                amount_topay = reconcile.amount
                # obtain the account move lines of the reconcile
                line_ids = move_line_pool.search(cr, uid, [
                                ('state', '=', 'valid'),
                                ('account_id.type', '=', account_type),
                                ('reconcile_id', '=', False),
                                ('partner_id', '=', partner_id),
                                ('move_id', '=', reconcile.move_id.id),
                                ], context=context)
                # sort the line by most old first
                line_ids.reverse()
                move_lines = move_line_pool.browse(cr, uid, line_ids,
                                                   context=context)
                # get the move lines that with be used in the payment
                it = iter(move_lines)
                while amount_topay > 0.0:
                    try:
                        line = it.next()
                        amount_residual = line.amount_residual
                        amount = min(amount_topay, amount_residual)
                        if amount == amount_residual:
                            reconcile_lines.append(line.id)
                        else:
                            reconcile_partial_lines.append(line.id)
                            refund.setdefault(line.account_id.id, 0.0)
                            refund[line.account_id.id] += amount_residual - amount
                        amount_topay -= amount
                    except StopIteration:
                        break
            # reconcile lines
            move_line_pool.reconcile_partial(
                                        cr,
                                        uid,
                                        reconcile_lines+reconcile_partial_lines,
                                        context=context)

df_finance_reconcile()


class df_finance_reconcile_invoice(osv.osv_memory):
    _name = "df.finance.reconcile.invoice"

    _columns = {
        'reconcile_id': fields.many2one('df.finance.reconcile', required=True,
                                        string='Finance reconcile'),
        'invoice_id': fields.many2one('account.invoice', required=True,
                                      string='Invoice'),
        'name': fields.related('invoice_id', 'internal_number', type='char',
                               string='Name'),
        'amount_total': fields.related('invoice_id', 'amount_total',
                                       string='Amount Total'),
        'amount_original': fields.related('invoice_id', 'residual',
                                          string='Residual'),
        'reconcile': fields.boolean('Reconcile'),
        'amount': fields.float('Reconcile amount',
                               digits_compute=dp.get_precision('Account'))
        }

    def onchange_reconcile(self, cr, uid, ids, reconcile, amount,
                           amount_original, context=None):
        return onchange_reconcile(self, cr, uid, ids, reconcile, amount,
                                  amount_original, context=context)

    def onchange_amount(self, cr, uid, ids, amount, amount_original,
                        context=None):
        return onchange_amount(self, cr, uid, ids, amount, amount_original,
                               context=context)

df_finance_reconcile_invoice()

class df_finance_reconcile_document(osv.osv_memory):
    _name = "df.finance.reconcile.document"

    _columns = {
        'reconcile_id': fields.many2one('df.finance.reconcile', required=True,
                                        string='Finance reconcile'),
        'document_id': fields.many2one('df.finance.document', required=True,
                                      string='Financial document'),
        'name': fields.related('document_id', 'name', string='Name'),
        'amount_total': fields.related('document_id', 'amount', string='Amount'),
        'amount_original': fields.related('document_id', 'residual', string=''),
        'reconcile': fields.boolean('Reconcile'),
        'amount': fields.float('Reconcile amount',
                               digits_compute=dp.get_precision('Account'))
        }

    def onchange_reconcile(self, cr, uid, ids, reconcile, amount,
                           amount_original, context=None):
        return onchange_reconcile(self, cr, uid, ids, reconcile, amount,
                                  amount_original, context=context)

    def onchange_amount(self, cr, uid, ids, amount, amount_original,
                        context=None):
        return onchange_amount(self, cr, uid, ids, amount, amount_original,
                               context=context)

df_finance_reconcile_document()


def onchange_reconcile(self, cr, uid, ids, reconcile, amount, original,
                       context=None):
    vals = { 'amount': reconcile and original or 0.0}
    return {'value': vals}

def onchange_amount(self, cr, uid, ids, amount, original, context=None):
    vals = {}
    if amount:
        vals['reconcile'] = (amount == original)
    return {'value': vals}
