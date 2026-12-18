from osv import osv, fields
from tools.translate import _


class df_finance_document_line_update1(osv.osv_memory):

    _name = "df.finance.document.line.update1"

    _columns = {
         'fund_id':
                fields.many2one('df.cash.fund', 'Cash Fund',
                    domain="[('fund_type', '=', 'payroll'),('fund_state', '=', 'constituted'), ('journal_id', '!=', False)]",
                    help="It is used for accounting for this document",
                    required=True),
        'note':
                fields.text('Note'),
    }

    _defaults = {
        }

    def open_financial_document_line_update1(self, cr, uid, ids,
                                             detail_line_id, context=None):
        if context is None:
            context = {}
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_payroll_cash',
                                'df_finance_document_line_update1_form')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id

        currency = False
        if detail_line_id:
            detail_line = self.pool.get('df.finance.document.line').browse(cr,
                                       uid, detail_line_id, context=context)
            currency = detail_line.document_id.currency_id.id
        value = {
                'name': _('Update Financial Document Line'),
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.finance.document.line.update1',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'),
                           (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {'detail_line_id': detail_line_id,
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
            obj_detail_line.write({'fund_id': fund_id.id, 'note': note})
        return {'type': 'ir.actions.act_window_close'}

df_finance_document_line_update1()
