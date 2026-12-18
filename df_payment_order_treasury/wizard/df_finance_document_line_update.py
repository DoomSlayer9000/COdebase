from osv import osv, fields
from tools.translate import _


class df_finance_document_line_update(osv.osv_memory):

    _name = "df.finance.document.line.update"

    _columns = {
        'amount': fields.float('Amount', required=True,
                                 help="Amount of the line"),
        'note': fields.text('Note'),
        'document_id': fields.many2one('df.finance.document', 'Document',
                                required=True,
                                    ondelete='cascade'),
        'indicator_id': fields.many2one('df.indicator', 'Indicator',
                            select="1", domain="[('type', '=', 'normal')]",
                                required=True,
                                    help="Financial indicator of the line"),
         'analytic_id': fields.many2one('account.analytic.account',
                          'Analytic Account',
                             domain="[('type', '=', 'normal')]",
                                help="Relation with the Analytic Account"),
         'concept_id': fields.many2one('df.concept', 'Operation',
                        domain="[('property_account_id', '!=', 'False')]"),
    }

    _defaults = {
                 'document_id': lambda self, cr, uid,
                                     context: context.get('document_id'),
                 'amount': lambda self, cr, uid,
                                     context: context.get('amount'),
                 'note': lambda self, cr, uid,
                                        context: context.get('note'),
                 'indicator_id': lambda self, cr, uid,
                                context: context.get('indicator_id'),
                 'analytic_id': lambda self, cr, uid,
                                        context: context.get('analytic_id'),
                 'concept_id': lambda self, cr, uid,
                                        context: context.get('concept_id'),
        }

    def open_financial_document_line_update(self, cr, uid, ids, amount,
                            note, document_id, indicator_id,
                                analytic_id, concept_id, detail_line_id,
                                    context=None):
        if context is None:
            context = {}
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_payment_order_treasury',
                                'df_finance_document_line_update_form')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id

        value = {
                'name': _('Update Financial Document Line'),
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.finance.document.line.update',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'),
                           (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {'amount': amount,
                            'note': note,
                            'document_id': document_id,
                            'indicator_id': indicator_id,
                            'analytic_id': analytic_id,
                            'concept_id': concept_id,
                            'detail_line_id': detail_line_id,
                            }
                 }
        return value

    def update_financial_document_line(self, cr, uid, ids, context=None):
        obj_detail_line = self.pool.get('df.finance.document.line'). \
             browse(cr, uid, context.get('detail_line_id'), context)
        concept_id = self.browse(cr, uid, ids[0], context).concept_id.id
        note = self.browse(cr, uid, ids[0], context).note
        obj_detail_line.write({'concept_id': concept_id, 'note': note})
        context['type'] = context.get('type_id')
        return {
                'name': _("df.finance.document"),
                'view_mode': 'form,tree',
                'view_id': False,
                'view_type': 'form',
                'res_model': 'df.finance.document',
                'res_id': context.get('document_id'),
                'type': 'ir.actions.act_window',
                'nodestroy': True,
                'context': context}

df_finance_document_line_update()
