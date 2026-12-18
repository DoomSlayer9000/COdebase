#-*- coding:utf-8 -*-
from osv import osv, fields
from tools.translate import _


class df_cash_document_line_update(osv.osv_memory):

    _name = "df.cash.document.line.update"
    _inherits = {'df.finance.document.line.update': "document_line_id"}
    _columns = {
        'amount_used':
                fields.float('Amount Used', required=True,
                             help="Amount used of advance"),
        'property_account_id':
            fields.property('df.finance.document.line', type='many2one',
              relation='account.account', string='Associated expense account',
                method=True, view_load=True, required=True),
        'document_line_id':
            fields.many2one('df.finance.document.line.update', 'Update Line',
                                 ondelete='cascade', required=True),
    }

    _defaults = {
                 'amount_used': lambda self, cr, uid,
                                     context: context.get('amount_used'),
                 'property_account_id': lambda self, cr, uid,
                                context: context.get('property_account_id'),
        }

    def open_financial_document_line_update(self, cr, uid, ids, amount,
                            amount_used, note, document_id, indicator_id,
                                analytic_id, concept_id, detail_line_id,
                                    property_account_id, context=None):
        if context is None:
            context = {}
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_cash',
                                'df_cash_document_line_update_form')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id

        context.update({'amount': amount,
                        'amount_used': amount_used,
                        'property_account_id': property_account_id,
                        'note': note,
                        'document_id': document_id,
                        'indicator_id': indicator_id,
                        'analytic_id': analytic_id,
                        'concept_id': concept_id,
                        'detail_line_id': detail_line_id,
                            })

        value = {
                'name': _('Update Cash Document Line'),
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.cash.document.line.update',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'),
                           (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': context
                 }
        return value

    def update_financial_document_line(self, cr, uid, ids, context=None):
        obj_detail_line = self.pool.get('df.finance.document.line'). \
             browse(cr, uid, context.get('detail_line_id'), context)
        update_line = self.browse(cr, uid, ids[0], context)
        property_account_id = update_line.property_account_id.id
        note = update_line.note
        obj_detail_line.write({'property_account_id': property_account_id,
                        'amount_used': update_line.amount_used, 'note': note})
        if 'type_id' in context and 'nature' in context:
            pool_line = self.pool.get('df.finance.document.line')
            context.update(pool_line.update_context(cr, uid, context=context))
        return {'type': 'ir.actions.act_window_close'}

    def action_cancel(self, cr, uid, ids, context=None):
        return {'type': 'ir.actions.act_window_close'}


df_cash_document_line_update()
