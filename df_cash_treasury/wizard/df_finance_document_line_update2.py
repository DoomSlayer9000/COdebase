from osv import osv, fields
from tools.translate import _


class df_finance_document_line_update2(osv.osv_memory):
    _name = "df.finance.document.line.update2"

    _columns = {
         'fund_id':
                fields.many2one('df.cash.fund', 'Cash Fund',
                    domain="[('fund_type', 'in', ['reimbursement', 'mixed']), ('journal_id', '!=', False)]",
                    help="It is used for accounting for this document",
                    required=True),
        'note':
                fields.text('Note'),
    }

    _defaults = {
        }

    def open_financial_document_line_update2(self, cr, uid, ids,
                                             detail_line_id, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        fund_state = 'draft'
        currency = False
        if detail_line_id:
            detail_line = self.pool.get('df.finance.document.line').browse(cr,
                                       uid, detail_line_id, context=context)
            currency = detail_line.document_id.currency_id.id
            if detail_line.pay_ord_line_id:
                provenance = detail_line.pay_ord_line_id.payment_order_id.\
                                                                    provenance
                if provenance == 'cash':
                    fund_state = 'constituted'
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_cash_treasury',
                                'df_finance_document_line_update2_form')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id

        value = {
                'name': _('Update Financial Document Line'),
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.finance.document.line.update2',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'),
                           (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {'detail_line_id': detail_line_id,
                            'fund_state': fund_state,
                            'currency': currency,
                            }
                 }
        return value

    def update_financial_document_line(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        if 'detail_line_id' in context:
            obj_detail_line = self.pool.get('df.finance.document.line').\
                            browse(cr, uid, context['detail_line_id'],
                                   context=context)
            note = self.browse(cr, uid, ids[0], context=context).note
            fund_id = self.browse(cr, uid, ids[0], context=context).fund_id
            if fund_id.maximum_amount < obj_detail_line.amount:
                raise osv.except_osv(_("Error!"), _("Check amount is bigger "
                                        " than maximum amount of cash fund."))
            obj_detail_line.write({'fund_id': fund_id.id, 'note': note})
        return {'type': 'ir.actions.act_window_close'}

df_finance_document_line_update2()
