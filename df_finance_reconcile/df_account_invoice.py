# -*- coding: utf-8 -*-
from osv import osv
from tools.translate import _


class df_account_invoice(osv.osv):
    _inherit = "account.invoice"

    def reconcile_payment(self, cr, uid, ids, context=None):
        inv = self.browse(cr, uid, ids[0], context=context)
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
                'default_partner_id': inv.partner_id.id,
                'default_amount': inv.residual,
                'default_name': inv.name,
                'default_source': 'invoice',
                'default_source_id': inv.id,
                'close_after_process': True,
                'invoice_type': inv.type,
                'default_type': (inv.type in ('out_invoice', 'out_refund') and
                                'receipt' or 'payment'),
                'type': (inv.type in ('out_invoice', 'out_refund') and
                        'receipt' or 'payment'),
                }
            }

df_account_invoice()
