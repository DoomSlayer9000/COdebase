# -*- coding: utf-8 -*-
from osv import osv, fields
from osv import orm
from tools.translate import _
from lxml import etree
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP


class df_finance_document_line_update(osv.osv_memory):
    """
    This wizard is used when the tree line detail of the financial document
    is read-only and you need to edit your data.
    amount: type float, help="Amount of the line",
    old_amount: type float, help="Amount of the line",
    note: type text,
    advanced: type boolean,
    have_operation: type boolean,
    have_advanced: type boolean,
    document_id: type many2one,
    indicator_id: type many2one, domain="[('type', '=', 'normal')]",
    help="Financial indicator of the line",
    analytic_id: type many2one, domain="[('type', '=', 'normal')]",
    help="Relation with the Analytic Account",
    concept_id: type many2one,
    domain="[('property_account_id', '!=', 'False')]"),
    nature: type char,
    _check_amount: "Error: The new amount must be less or equal
    than the old amount."
    """
    _name = "df.finance.document.line.update"

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """
        This function fields_view_get: Function set default accounts to select
        depending on the document type.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current user’s ID for security checks,
        @param view_id: view id,
        @param view_type: view type,
        @param context: context arguments, like lang, time zone,
        @param toolbar: toolbar,
        @param submenu: submenu,
        @return: Returns a dictionary that set default accounts to select
        depending on the document type.
        """
        if context is None:
            context = {}
        res = super(df_finance_document_line_update, self).fields_view_get(cr,
                                          user, view_id, view_type, context,
                                          toolbar=toolbar,
                                          submenu=submenu)
        if view_type == 'form':
            user_obj = self.pool.get('res.users').browse(cr, user, user,
                                                             context=context)
            domain = [('property_account_id.company_currency_id', '=',
                       str(user_obj.company_id.currency_id.id)),
                      ('property_account_id.currency_id', '=', False),
                      ('property_account_id.type', '!=', 'view')]
            if 'indicator_id' in context and context['indicator_id']:
                domain.append(('indicator_id', '=', context['indicator_id']))
            if 'type_id' in context and 'nature' in context:
                flag = False
                if context['type_id'] == DOCUMENT_GROUP['treasury'][0] and \
                                                context['nature'] == 'debit':
#                    list_ = ['101', '102', '103', '104', '105', '106', '107',
#                             '108']
                    type_ = 'liquidity'
                    flag = True
                elif context['type_id'] == DOCUMENT_GROUP['treasury'][4]:
#                        list_ = ['440', '441', '442', '443', '444', '445',
#                                 '446', '447', '448', '449']
                        type_ = 'payable'
                        flag = True
                elif context['type_id'] == DOCUMENT_GROUP['treasury'][1]:
                    if context['nature'] == 'debit':
#                        list_ = ['350']
                        type_ = 'other'
                        flag = True
                    elif context['nature'] == 'credit':
#                        list_ = ['575']
                        type_ = 'other'
                        flag = True
                elif context['type_id'] in DOCUMENT_GROUP['bank']:
                    if context['type_id'] == DOCUMENT_GROUP['bank'][2]:
                        if context['nature'] == 'debit':
#                            list_ = ['334', '335', '336', '337', '338', '339',
#                                     '340', '341', '342']
                            type_ = 'receivable'
                            flag = True
                        elif context['nature'] == 'credit':
#                            list_ = ['565', '566', '567', '568', '569']
                            type_ = 'payable'
                            flag = True
                    else:
                        if context['nature'] == 'debit':
#                            list_ = ['835', '836', '837', '838', '839', '840']
                            type_ = 'expense'
                            flag = True
                        elif context['nature'] == 'credit':
#                            list_ = ['920', '921', '922', '923', '924', '925']
                            type_ = 'income'
                            flag = True
                elif context['type_id'] == DOCUMENT_GROUP['cash'][0]:
#                    list_ = ['950', '951', '952']
                    type_ = 'income'
                    flag = True
                elif context['type_id'] in [DOCUMENT_GROUP['cash'][2],
                                            DOCUMENT_GROUP['cash'][3],
                                            DOCUMENT_GROUP['cash'][6]]:
#                    list_ = ['161', '162', '163']
                    type_ = 'receivable'
                    flag = True

                if flag:
                    account_ids = self.pool.get('account.account').search(cr,
                                                                          user,
                                                      [('type', '=', type_)],
                                                      context=context)
                    domain.append(('property_account_id', 'in', account_ids))
            res['fields']['concept_id']['domain'] = domain
        return res

    _columns = {
        'amount': fields.float('Amount', required=True,
                                 help="Amount of the line"),
        'old_amount': fields.float('Amount', required=True,
                                 help="Amount of the line"),
        'note': fields.text('Note'),
        'advanced': fields.boolean('Advanced'),
        'have_operation': fields.boolean('have_operation', store=False),
        'have_advanced': fields.boolean('have_advanced', store=False),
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
         'nature': fields.char('Nature', size=10),
    }

    _defaults = {
                 'document_id': lambda self, cr, uid,
                                     context: context.get('document_id'),
                 'amount': lambda self, cr, uid,
                                     context: context.get('amount'),
                 'old_amount': lambda self, cr, uid,
                                     context: context.get('amount'),
                 'note': lambda self, cr, uid,
                                        context: context.get('note'),
                 'indicator_id': lambda self, cr, uid,
                                context: context.get('indicator_id'),
                 'analytic_id': lambda self, cr, uid,
                                        context: context.get('analytic_id'),
                 'concept_id': lambda self, cr, uid,
                                            context: context.get('concept_id'),
                 'have_operation': lambda self, cr, uid,
                                        context: context.get('have_operation'),
                 'have_advanced': lambda self, cr, uid,
                                        context: context.get('have_advanced'),
                 'nature': lambda self, cr, uid,
                                        context: context.get('nature'),
        }

    def open_financial_document_line_update(self, cr, uid, ids, amount,
                            note, document_id, indicator_id,
                                analytic_id, concept_id, detail_line_id,
                                    context=None):
        """
        This function open_financial_document_line_update: Function that open
        the wizard for edit the field of this model.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param amount: amount,
        @param note: note,
        @param document_id: document id,
        @param indicator_id: indicator id,
        @param analytic_id: analytic id,
        @param concept_id: concept id,
        @param detail_line_id: detail_line id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the total of stubs
        can be used.
        """

        if context is None:
            context = {}
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_finance',
                                'df_finance_document_line_update_form')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id

        if document_id:
            obj_doc = self.pool.get('df.finance.document').browse(cr, uid,
                                                                  document_id,
                                                              context=context)
            """Context with the values ​​displayed in the
            wizard fields updated. """
            context.update({'amount': amount,
                            'note': note,
                            'document_id': document_id,
                            'indicator_id': indicator_id,
                            'analytic_id': analytic_id,
                            'concept_id': concept_id,
                            'detail_line_id': detail_line_id,
                            'have_operation': obj_doc.have_operation,
                            'have_advanced': obj_doc.have_advanced,
                            'nature': context.get('nature') if 'nature' in \
                                 context else False
                            })
        value = {
                'name': _('Update Financial Document Line'),
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.finance.document.line.update',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'),
                           (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': context
                 }
        return value

    def update_financial_document_line(self, cr, uid, ids, context=None):
        """
        This function update_financial_document_line: Function that save
        the values of the fields.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary to close the window and save de data.
        """
        obj_detail_line = self.pool.get('df.finance.document.line'). \
             browse(cr, uid, context.get('detail_line_id'), context)
        obj = self.browse(cr, uid, ids[0], context)
        concept_id = obj.concept_id.id
        note = obj.note
        amount = obj.amount
        obj_detail_line.write({'concept_id': concept_id, 'note': note,
                               'amount': amount})
        return {'type': 'ir.actions.act_window_close'}

    def action_cancel(self, cr, uid, ids, context=None):
        """
        This function action_cancel: Function that close the window.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary to close the window.
        """
        return {'type': 'ir.actions.act_window_close'}

    def _check_amount(self, cr, uid, ids, context=None):
        """A check is made for the amount entered is not greater
        than that previously had the detail line."""
        for _id in ids:
            obj = self.browse(cr, uid, _id, context=context)
            if obj.amount > obj.old_amount:
                return False
        return True

    _constraints = [(_check_amount,
                  _("Error: The new amount must be less or equal than "
                  "the old amount."),
                    ['amount']),
                    ]

df_finance_document_line_update()
