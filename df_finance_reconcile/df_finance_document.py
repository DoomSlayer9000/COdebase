# -*- coding: utf-8 -*-
from osv import osv, fields
from openerp import SUPERUSER_ID
from tools.translate import _
import decimal_precision as dp


class df_finance_document(osv.osv):
    _inherit = 'df.finance.document'

    def _name_get(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}.fromkeys(ids, False)
        ng = dict(self.name_get(cr, SUPERUSER_ID, ids, context=context))
        for r in res:
            if r in ng and ng[r]:
                res[r] = ng[r]
        return res

    def _reconcile_movement(self, cr, uid, ids, field, args, context=None):
        ''' return the last movement if that is for invoice reconcilation'''
        res = dict.fromkeys(ids, False)
        for document in self.browse(cr, uid, ids, context=context):
            if document.state_historic_ids:
                for h in document.state_historic_ids:
                    if h.allow_reconciliation:
                        res[document.id] = h.move_id and h.move_id.id or False
                        break
        return res

    def _amount_residual(self, cr, uid, ids, field_name, args=None, context=None):
        res = {}
        for document in self.browse(cr, uid, ids, context=context):
            res[document.id] = 0.0
            if document.state_historic_ids:
                for h in document.state_historic_ids:
                    if h.move_id and h.allow_reconciliation:
                        for m in h.move_id.line_id:
                            if m.account_id.type in ('receivable', 'payable'):
                                res[document.id] += m.amount_residual_currency
        return res

    def _get_document_line(self, cr, uid, ids, context=None):
        res = {}
        for line in self.pool.get('df.finance.document.line').browse(
                cr, uid, ids, context=context):
            res[line.document_id.id] = True
        return res.keys()

    def _get_document_history(self, cr, uid, ids, context=None):
        res = {}
        for h in self.pool.get('df.finance.state.historic').browse(
                cr, uid, ids, context=context):
            if h.allow_reconciliation:
                res[h.financial_document_id.id] = True
        return res.keys()

    def _get_document_from_line(self, cr, uid, ids, context=None):
        move = {}
        for line in self.pool.get('account.move.line').browse(cr, uid, ids,
                                                              context=context):
            if line.reconcile_partial_id:
                for line2 in line.reconcile_partial_id.line_partial_ids:
                    move[line2.move_id.id] = True
            if line.reconcile_id:
                for line2 in line.reconcile_id.line_id:
                    move[line2.move_id.id] = True

        historic_ids = []
        document_ids = []
        if move:
            document_obj = self.pool.get('df.finance.document')
            historic_obj = self.pool.get('df.finance.state.historic')
            historic_ids = historic_obj.search(cr, uid,
                                               [('move_id', 'in', move.keys())],
                                               context=context)
            document_ids = document_obj._get_document_history(cr, uid,
                                                              historic_ids,
                                                              context=context)
        return document_ids

    def _get_document_from_reconcile(self, cr, uid, ids, context=None):
        move = {}
        for r in self.pool.get('account.move.reconcile').browse(cr, uid, ids,
                                                                context=context):
            for line in r.line_partial_ids:
                move[line.move_id.id] = True
            for line in r.line_id:
                move[line.move_id.id] = True

        historic_ids = []
        document_ids = []
        if move:
            document_obj = self.pool.get('df.financial.document')
            historic_obj = self.pool.get('df.finance.state.historic')
            historic_ids = historic_obj.search(cr, uid,
                                               [('move_id', 'in', move.keys())],
                                               context=context)
            document_ids = document_obj._get_document_history(cr, uid,
                                                              historic_ids,
                                                              context=context)
        return document_ids

    _columns = {
        'name': fields.function(_name_get, type='string', string='Name'),
        'reconcile_move_id': fields.function(_reconcile_movement,
                                             type='many2one',
                                             relation='account.move'),
        'residual': fields.function(
            _amount_residual, digits_compute=dp.get_precision('Account'),
            string='Balance', store={
                'df.finance.document': (lambda self, cr, uid, ids, c={}: ids,
                                        None, 50),
                'df.finance.state.historic': (_get_document_history, None, 50),
                'df.finance.document.line': (_get_document_line, None, 50),
                'account.move.line': (_get_document_from_line, None, 50),
                'account.move.reconcile': (_get_document_from_reconcile,
                                           None, 50),
                },
            help="Remaining amount due."),
        }

    def reconcile_payment(self, cr, uid, ids, context=None):
        doc = self.browse(cr, uid, ids[0], context=context)
        return {
            'name': _("Pay Invoice"),
            'view_mode': 'form',
            'view_id': False,
            'view_type': 'form',
            'res_model': 'df.finance.reconcile',
            'type': 'ir.actions.act_window',
            'nodestroy': True,
            'target': 'new',
            'domain': '[]',
            'context': {
                'default_partner_id': doc.partner_id.id,
                'default_amount': doc.residual,
                'default_name': doc.name,
                'default_source': 'document',
                'default_source_id': doc.id,
                'close_after_process': True,
                'document_type': doc.nature,
                'document_id': doc.id,
                'default_type': doc.nature == 'credit' and 'receipt' or 'payment',
                'type': doc.nature == 'credit' and 'receipt' or 'payment'
                }
            }

df_finance_document()
