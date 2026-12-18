# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
from osv import osv
from osv import fields
from osv import orm
from tools.translate import _
import tools
import time
from lxml import etree
import decimal_precision as dp
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP


class df_finance_document_line(osv.osv):
    """
    This class allows you to define the lines of financial documents.
    amount: type float, help="Amount of the line",
    equivalent_amount: help="Equivalent Amount of the line",
    note: type text,
    document_id: type many2one,
    indicator_id: type many2one, domain="[('type', '=', 'normal')]",
    help="Financial indicator of the line",
    analytic_id: type many2one, domain="[('type', '=', 'normal')]",
    help="Relation with the Analytic Account",
    concept_id: type many2one,
    domain="[('property_account_id', '!=', 'False')]",
    help="It is used for accounting for this document",
    state: type related,
    type: type related,
    advanced: type boolean,
    have_operation: type related,
    have_advanced: type related,
    _check_amount: The amount of detail lines must be greater than zero.
    """

    _name = "df.finance.document.line"
    _description = "Document line"
    _rec_name = 'amount'

    def _equivalent_amount_compute(self, cr, uid, ids, field_name, args,
                             context=None):
        """
        This function _function_nature_aux: Function used for the translation
        of the nature of the financial document..
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone
        @return: Returns the nature of the document for translate.
        """
        if context is None:
            context = {}
        result = {}
        equivalent_amount = 0.00
        for line in self.browse(cr, uid, ids, context=context):
            equivalent_amount = line.amount
            context['date'] = line.document_id.emission_date
            if line.document_id.company_bank_account_id:
                document_currency_id = line.document_id.currency_id.id
                line_currency_id = \
                        line.document_id.partner_bank_account_id.currency.id
                company_bank_currency = line_currency_id = \
                        line.document_id.company_bank_account_id.currency.id
                if document_currency_id != line_currency_id:
                    equivalent_amount = self.pool.get('res.currency').compute(
                                          cr, uid, line_currency_id,
                                          document_currency_id, line.amount,
                                          context=context)
                elif document_currency_id != company_bank_currency:
                    equivalent_amount = self.pool.get('res.currency').compute(
                                          cr, uid, document_currency_id,
                                          company_bank_currency, line.amount,
                                          context=context)
            result[line.id] = equivalent_amount
        return result

    _columns = {
                'amount':
                    fields.float('Amount', required=True,
                                 help="Amount of the line"),
                'equivalent_amount':
                    fields.function(_equivalent_amount_compute, method=True,
                                    type='float', string='Equivalent Amount',
                                    store={
                                           'df.finance.document.line':
                                                (lambda s, c, u, i,
                                                 ctx=None: i,
                                                ['amount', 'document_id'], 10),
                                           },
                                    help="Equivalent Amount of the line"),
                'note':
                    fields.text('Note'),
                'document_id':
                    fields.many2one('df.finance.document', 'Document',
                                    required=True,
                                    ondelete='cascade'),
                'indicator_id':
                    fields.many2one('df.indicator', 'Indicator', select="1",
                                    domain="[('type', '=', 'normal')]",
                                    required=True,
                                    help="Financial indicator of the line"),
                'analytic_id':
                    fields.many2one('account.analytic.account',
                                    'Analytic Account',
                                    domain="[('type', '=', 'normal')]",
                                    help="Relation with the Analytic Account"),
                'concept_id':
                    fields.many2one('df.concept', 'Operation',
                        domain="[('property_account_id', '!=', 'False')]",
                        help="It is used for accounting for this document"),
                'state':
                    fields.related('document_id', 'state', type='char',
                                           string='State', invisible=True),
                'type':
                    fields.related('document_id', 'type_id', 'type_id', 'type',
                                type='char', string='Type', invisible=True),
                'advanced':
                    fields.boolean('Advanced'),
                'have_operation':
                    fields.related('document_id', 'have_operation',
                                   type='boolean'),
                'have_advanced':
                    fields.related('document_id', 'have_advanced',
                                   type='boolean'),
    }

    def onchange_indicator_operation(self, cr, uid, ids, indicator_id,
                                     concept_id, context=None):
        """
        This onchange onchange_indicator_operation: Onchange that defines
        the behavior of the indicator and the associated
        operation detail line financial document.
        A filter for each document and the nature of the accounts
        that can be listed is made.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param indicator_id: indicator id,
        @param concept_id: concept id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contain the behavior
        of the indicator and the associated operation detail
        line financial document.
        A filter for each document and the nature of the accounts
        that can be listed is made.
        """
        domain2 = []
        res = {}
        if context is None:
            context = {}
        user_obj = self.pool.get('res.users').browse(cr, uid, uid,
                                                             context=context)
        domain2.append(('property_account_id.company_currency_id', '=',
                        user_obj.company_id.currency_id.id))
        domain2.append(('property_account_id.currency_id', '=', False))
        domain2.append(('property_account_id', '!=', False))
        if 'type_id' in context and 'nature' in context:
            flag = False
            if context['type_id'] == DOCUMENT_GROUP['treasury'][0] and \
                                                context['nature'] == 'debit':
#                list_ = ['101', '102', '103', '104', '105', '106', '107',
#                         '108']
                type_ = 'liquidity'
                flag = True
            elif context['type_id'] == DOCUMENT_GROUP['treasury'][4]:
#                    list_ = ['440', '441', '442', '443', '444', '445', '446',
#                             '447', '448', '449']
                    type_ = 'payable'
                    flag = True
            elif context['type_id'] == DOCUMENT_GROUP['treasury'][1]:
                if context['nature'] == 'debit':
#                    list_ = ['350']
                    type_ = 'other'
                    flag = True
                elif context['nature'] == 'credit':
#                    list_ = ['575']
                    type_ = 'other'
                    flag = True
            elif context['type_id'] in DOCUMENT_GROUP['bank']:
                if context['type_id'] == DOCUMENT_GROUP['bank'][2]:
                    if context['nature'] == 'debit':
#                        list_ = ['334', '335', '336', '337', '338', '339',
#                                 '340', '341', '342']
                        type_ = 'receivable'
                        flag = True
                    elif context['nature'] == 'credit':
#                        list_ = ['565', '566', '567', '568', '569']
                        type_ = 'payable'
                        flag = True
                else:
                    if context['nature'] == 'debit':
#                        list_ = ['835', '836', '837', '838', '839', '840']
                        type_ = 'expense'
                        flag = True
                    elif context['nature'] == 'credit':
#                        list_ = ['920', '921', '922', '923', '924', '925']
                        type_ = 'income'
                        flag = True
            elif context['type_id'] == DOCUMENT_GROUP['cash'][0]:
#                list_ = ['950', '951', '952']
                type_ = 'income'
                flag = True
            elif context['type_id'] in [DOCUMENT_GROUP['cash'][2],
                                        DOCUMENT_GROUP['cash'][3],
                                        DOCUMENT_GROUP['cash'][6]]:
#                list_ = ['161', '162', '163']
                type_ = 'receivable'
                flag = True

            if flag:
                account_ids = self.pool.get('account.account').search(cr, uid,
                                                      [('type', '=', type_)],
                                                      context=context)
                domain2.append(('property_account_id', 'in', account_ids))
        if indicator_id:
            domain2.append(('indicator_id', '=', indicator_id))
        if concept_id:
            obj_operation = self.pool.get('df.concept').browse(cr, uid,
                                                               concept_id,
                                                               context=context)
            if not obj_operation.property_account_id:
                res['concept_id'] = None
            res['indicator_id'] = obj_operation.indicator_id.id
            if indicator_id and obj_operation.indicator_id.id != indicator_id:
                res['concept_id'] = None
        return {'value': res, 'domain': {'concept_id': domain2}}

    def update_context(self, cr, uid, context=None):
        """
        This function update_context: Function that updates
        the values ​​of the context.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the context updated.
        """
        var = {}
        category_type = context.get('type_id', False)
        category_type_nature = context.get('nature', False)
        if category_type == 'check' and category_type_nature == 'debit':
                var.update({'type': 'check',
                            'nature': 'debit',
                            'pad_r': True,
                            'dom_t': ['check', 'transfer', 'change_letter',
                                      'be_payment', 'liquidity_letter'],
                            'dom_t_c': ['check', 'transfer'],
                            'supplier': True,
                            'dd_r': True,
                            'adv_i': True,
                            'op_r': False})
        elif category_type == 'onat_model':
                var.update({'type': 'onat_model',
                             'nature': 'debit',
                             'dom_t': ['onat_model'],
                             'dom_t_c': ['onat_model'],
                             'pad_r': True,
                             'supplier': True,
                             'dd_r': True,
                             'op_r': False})
        elif category_type == 'reimbursement':
            var.update({'type': 'reimbursement',
                             'nature': 'credit',
                             'partner_invisible': 1,
                             'company_invisible': 1,
                             'ppvi': 0,
                             'advanced_traveler_payment_invisible': 0,
                             'fund_type': ['reimbursement'],
                             'fund_state': 'constituted',
                             'pi': 1,
                             'aui': 0,
                             'pai': 0})
        elif category_type == 'surcharge':
            var.update({'type': 'surcharge',
                           'nature': 'debit',
                           'bco_i': True,
                           'child_ro': True,
                           'code_r': True,
                           'pc_i': True,
                           'pbaid_i': True,
                           'pid_i': True,
                           'dd_i': True,
                           'la_i': True,
                           'pc_i': True,
                           'cc_i': True,
                           'cbaid_r': True,
                           'paid_r': True,
                           'op_r': False})
        return var

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """
        This function fields_view_get: Function that show or hide field
        of the form and define the filter of others.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current user’s ID for security checks,
        @param view_id: view id,
        @param view_type: view type,
        @param context: context arguments, like lang, time zone,
        @param toolbar: toolbar,
        @param submenu: submenu,
        @return: Returns a dictionary that contains the show or hide field
        of the form and the filter of others fields.
        """

        if context is None:
            context = {}
        res = super(df_finance_document_line, self).fields_view_get(cr, user,
                                          view_id, view_type, context,
                                          toolbar=toolbar,
                                          submenu=submenu)
        if 'type_id' in context and 'nature' in context:
                context.update(self.update_context(cr, user, context=context))
        module_ = ['df_payment_order_purchase',
                   'df_payment_order_sale',
                   'df_payment_order_invoice']
        pool_module = self.pool.get('ir.module.module')
        module_ids = pool_module.search(cr, user,
                                        [('name', 'in', module_),
                                         ('state', 'in', ['installed'])])
        if view_type == 'tree':
            context['not_adv'] = True
        if view_type == 'form':
#            domain = [('child_ids', '=', None)]
            domain = [('type', '=', 'normal')]
            if context.get('nature', False) == 'debit':
#                  Version 2.0 Indicadores
#                domain.append(('nature', '=', 'outcome'))
                domain.append(('outcome', '=', True))
            elif context.get('nature', False) == 'credit':
#                  Version 2.0 Indicadores
#                domain.append(('nature', '=', 'income'))
                domain.append(('income', '=', True))

            if context.get('type_id', False) in DOCUMENT_GROUP['bank']:
                domain.append(('bank', '=', True))
            if context.get('type_id', False) in DOCUMENT_GROUP['cash']:
                domain.append(('cash', '=', True))
            if context.get('type_id', False) in DOCUMENT_GROUP['treasury']:
                domain.append(('treasury', '=', True))
                """Define default values ​​that can take the flag
                field to the type and nature of the line associated
                with financial document. """
            res['fields']['indicator_id']['domain'] = domain

            if 'type_id' in context and 'nature' in context:
                doc = etree.XML(res['arch'])
                nodes = doc.xpath("//field[@name='concept_id']")
                flag = False
                if context['type_id'] == DOCUMENT_GROUP['treasury'][0] and \
                                                'partner_id' in context and \
                                                        context['partner_id']:
                    obj_partner = self.pool.get('res.partner').browse(cr, user,
                                                      context['partner_id'],
                                                      context=context)
                    if obj_partner and obj_partner.employee == True and \
                                                context['nature'] == 'debit':
                        flag = True
                elif context['type_id'] == DOCUMENT_GROUP['treasury'][4]:
                    flag = True
                elif context['type_id'] in DOCUMENT_GROUP['bank'] and \
                            context['type_id'] != DOCUMENT_GROUP['bank'][3]:
                    flag = True

                if flag:
                    if context['type_id'] == DOCUMENT_GROUP['bank'][2]:
                        for node in nodes:
                            node.set('invisible', "False")
                            orm.setup_modifiers(node, None, context=context,
                                                in_tree_view=False)
                    else:
                        for node in nodes:
                            node.set('invisible', "False")
                            node.set('required', "True")
                            orm.setup_modifiers(node, None, context=context,
                                                in_tree_view=False)
                else:
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                            in_tree_view=False)
                res['arch'] = etree.tostring(doc)

                list_ = ['be_payment', 'change_letter', 'credit_letter',
                         'liquidity_letter', 'onat_model']
                list_.extend(DOCUMENT_GROUP['bank'])
                if module_ids or context['type_id'] in list_:
                    nodes = doc.xpath("//field[@name='advanced']")
                    for node in nodes:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                            in_tree_view=False)
                elif 'nature' in context:
                    if context['nature'] == 'debit':
                        res['fields']['advanced']['help'] = _("Define if you "
                                      "want to account for a advance payment")
                    else:
                        res['fields']['advanced']['help'] = _("Define if you "
                                  "want to account for a advanced collection")

                res['arch'] = etree.tostring(doc)
        return res

    def default_get(self, cr, uid, fields, context=None):
        """
        This function default_get: Function that sets default values ​
        in this model if it were found in the category of the document,
        but can be changed.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param fields: list of field,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the default values
        ​​in this model if it were found in the category of the document,
        but can be changed. """
        if context is None:
            context = {}
        cat_doc_id = context.get('cat_doc_id', ' ')
        res = super(df_finance_document_line, self).default_get(cr,
                                        uid, fields, context=context)
        if cat_doc_id:
            cat_doc_obj = self.pool.get('df.finance.document.category').\
                                   browse(cr, uid, cat_doc_id, context=context)
            if  cat_doc_obj and cat_doc_obj.indicator_id.id:
                indicator_id = cat_doc_obj.indicator_id.id
                res['indicator_id'] = indicator_id
                concept_id_ = self.pool.get('df.concept').search(cr, uid,
                                        [('indicator_id', '=', indicator_id)],
                                        context=context)
                if concept_id_:
                    res['concept_id'] = concept_id_[0]
        ta_cl = context.get('ta_cl', False)
        if ta_cl:
            res['amount'] = ta_cl
        return res

    def _check_amount(self, cr, uid, ids, context=None):
        """Check out the amount of line is greater than zero. """
        obj = self.browse(cr, uid, ids[0], context=context)
        if round(obj.amount, 2) > 0:
            return True
        else:
            return False

    def show_update_detail_line_wizard(self, cr, uid, ids, context=None):
        """
        This function show_update_detail_line_wizard: Function that show a
        wizard to edit the fields of the detail line if this is read-only.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a wizard to edit the fields of the detail line
        if this is read-only.
        """
        wiz = self.pool.get('df.finance.document.line.update'). \
                        browse(cr, uid, ids[0])
        obj = self.browse(cr, uid, ids[0], context)
        amount = obj.amount
        note = obj.note
        document_id = obj.document_id.id
        indicator_id = obj.indicator_id.id
        analytic_id = obj.analytic_id.id
        concept_id = obj.concept_id.id
        detail_line_id = obj.id
        wiz_view = wiz.open_financial_document_line_update(amount,
                            note, document_id, indicator_id,
                                analytic_id, concept_id, detail_line_id,
                                    context)
        return wiz_view

    _constraints = [
                    (_check_amount,
                    'The amount of detail lines must be greater than zero.',
                    ['amount']),
    ]

df_finance_document_line()
