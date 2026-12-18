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

from osv import fields, osv
from osv import orm
from tools.translate import _
from datetime import datetime
import time
from dateutil.relativedelta import relativedelta
#from lxml import etree
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP
#29 enero 2013 revisando pep8 vivian
#30 enero 2013 revisando pep8 vivian


class df_bank_statement(osv.osv):
    """
    name = "account.bank.statement"
    inherit = "account.bank.statement"
    description = "Account Statement"
    order = 'date_statement asc'
    rec_name = 'statement_number'
    This class allows you to define the Bank Statement.
    account_select: type many2one,
    select_account: type integer,
    journal_id: type many2one,
    reference: type char,
    conciliate: type boolean,
    agency_account: type char,
    statement_number: type char,
    total_credits:type function,
    total_debits: type function,
    in_transit_income: type function,
    in_transit_expenses: type function,
    dedits_indebit: type function,
    credits_indebit: type function,
    total_surcharge: type function,
    ending_balance_book: type function,
    partner_id: type many2one,
    balance_end_bank: type function,
    list_lines: type many2many,
    selected_document_ids: type dummy,
    observations: type text,
    realized_by_id: type many2one,
    approved_by_id: type many2one,
    visible_or_invisible: type function,
    company_id_select:type many2one,
    date_statement: type date
    """
    _name = "account.bank.statement"
    _inherit = "account.bank.statement"
    _description = "Account Statement"
    _order = 'date_statement asc'
    _rec_name = 'statement_number'

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """ This Function that runs before loading the model view.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param user: the current user’s ID for security checks,
            @param obj_id: object id,
            @param view_id: view id,
            @param view_type: view type,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary that contains the view.
            This method is for when loading the search form,
            or add support for multiple fields, and also
            ensures that only the bank accounts of the
            company are loaded."""
        if context is None:
            context = {}
        res = super(df_bank_statement, self).fields_view_get(cr, user,
                                          view_id, view_type, context,
                                          toolbar=toolbar,
                                          submenu=submenu)
        if view_type == 'form':
            help_period_id = _("Date range for accounting.")
            help_balance_start = _('Initial balance statement, it is ')\
                                + _('recorded in the bank account setup.')
            help_balance_end_real = _('Balance entered by the user,')\
            + _('must correspond to the ending balance bank.')
            res['fields']['period_id']['help'] = help_period_id
            res['fields']['balance_start']['help'] = help_balance_start
            res['fields']['balance_end_real']['help'] = help_balance_end_real
            pool_account = self.pool.get('res.partner.bank')
            user_obj = self.pool.get('res.users').browse(cr, user,
                                                         user, context=context)
            account_ids = pool_account.search(cr, user,
                                      [('parent_id', '=', False),
                                       ('partner_id', '=',
                                        user_obj.company_id.partner_id.id)])
            account_objs = pool_account.browse(cr, user, account_ids, context)
            list_journal = []
            for account in account_objs:
                list_journal.append(account.journal_id.id)
            pool = self.pool.get('account.journal')
            if list_journal:
                res['fields']['journal_id']['selection'] = pool.name_get(cr,
                                                          user, list_journal,
                                                              context=context)
        elif view_type == 'search':
            help_period_id = _('Date range for accounting.')
            res['fields']['period_id']['help'] = help_period_id
        return res

    def create(self, cr, uid, vals, context=None):
        """ This Function save the model.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param vals: dictionary of vals,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            It redefines the crate to keep the model specifications."""
        account = int(vals['account_select'])
        line_id = vals['line_ids']
        pool_account = self.pool.get('res.partner.bank')
        context.update({'date_sca': vals['date_statement']})
        if account:
            pool_account.write(cr, uid, account, {'blockaded_statement': True},
                                context=context)
        if line_id:
            ids = []
            self.change_state_document(cr, uid, ids, line_id,
                                       vals['date_statement'],
                                       vals['observations'], context)
            pool_transaction = self.pool.get('account.bank.statement.line')
            for transaction in line_id:
                if 'id' in transaction:
                    pool_transaction.write(cr, uid, transaction.id,
                                    {'statement_date': vals['date_statement']},
                                     context=None)
        obj_account = pool_account.browse(cr, uid, account, context=context)
        satement_ids = self.search(cr, uid, [])
        statement_obj = self.browse(cr, uid, satement_ids,
                                              context=context)
        code = str(self.create_sequence(cr, uid, id, vals, context))

        statemets_objs_ids = self.search(cr, uid,
                                       [('account_select.id', '=', account),
                                                ('state', '=', 'confirm')])
        if statemets_objs_ids:
            statemets_objs_aux = self.browse(cr, uid, statemets_objs_ids,
                                             context=context)
            statemet_objet = statemets_objs_aux[len(statemets_objs_aux) - 1]
            balance_start = statemet_objet.balance_end_bank
        else:
            balance_start = obj_account.balance_bank_available
        vals.update({'statement_number': code,
                     'balance_start': balance_start,
                     'agency_account': obj_account.bank.short_description})
        for st in statement_obj:
            if st.account_select.id == vals['account_select']:
                if st.date_statement == vals['date_statement']:
                    raise osv.except_osv(_('Warning'), _("You can not repeat "
                                        "the Financial Statements in a day "
                                        "belonging to the same bank account"))
        if statement_obj:
            var = statement_obj[len(statement_obj) - 1]
            vardate = datetime.strptime(str(var.date_statement), '%Y-%m-%d')
            date = datetime.today()
            st_date = datetime.strptime(vals['date_statement'], '%Y-%m-%d')
            if st_date < vardate or st_date > date:
                if var.account_select.id == vals['account_select']:
                    raise osv.except_osv(_('Warning'), _("You can not create "
                                            "a statement dated less than the"
                                            "last set,or greater than today "
                                                ))
        return super(df_bank_statement, self).create(cr, uid, vals,
                                                           context=context)

    def create_sequence(self, cr, uid, ids, vals, context=None):
        """ This Function save the model.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: object id,
            @param vals: dictionary of vals,
            @param context: context arguments, like lang, time zone
            @return: Returns seguence.
            The sequence of the statement is created ."""
        var = 0
        statements = self.browse(cr, uid, self.search(cr, uid, []),
                                 context=context)
        today = datetime.today()
        if  statements:
            temp = statements[len(statements) - 1]
            var = int(temp.statement_number) + 1
        else:
            var = today.year * 1000 + 1
        return var

    def write(self, cr, uid, ids, vals, context=None):
        """ This Function save the model.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: object id,
            @param vals: dictionary of vals,
            @param context: context arguments, like lang, time zone
            @return: Returns seguence.
            Write the model is redefined to save changes in our model."""
        if isinstance(ids, (int, long)):
            ids = [ids]
        if context is None:
            context = {}
        for bs_id in ids:
            if vals:
                statement_obj = self.browse(cr, uid, bs_id, context=context)
                if 'date_ec' in context:
                    context.update({'date_sca': context['date_ec']})
                    if 'line_ids' in vals:
                        self.change_state_document(cr, uid, bs_id,
                                                   vals['line_ids'],
                                                   context['date_ec'],
                                                   statement_obj.observations,
                                                   context)
                pool_transaction = self.pool.get('account.bank.statement.line')
                pool_lines = self.pool.get('df.finance.document.line')
                pool_document = self.pool.get('df.finance.document')
                for line in statement_obj.line_ids:
                    trans = pool_transaction.browse(cr, uid, line.id,
                                                     context=context)
                    if trans.type == "surcharge":
                        doc = pool_document.browse(cr, uid,
                                                   trans.document_id.id,
                                                    context=context)
                        for detail_lines in doc.line_ids:
                            lines = pool_lines.browse(cr, uid, detail_lines.id,
                                                    context=context)
                            if not lines.concept_id:
                                raise osv.except_osv(_('Warning'),
                                                     _("You must "
                                                             "associate"
                                                             " an operation"
                                                             " to all lines"
                                                             " surcharge"
                                                             " document"
                                                             " details"
                                            ))
            return super(df_bank_statement, self).write(cr, uid, [bs_id],
                                                        vals, context=context)

    def _function_sum_total_debit(self, cr, uid, ids, name, args,
                                  context=None):
        """ _function_sum_total_debit.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: object id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            Sum total debits."""
        if not ids:
            return {}
        result = {}
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            result[obj.id] = 0.0
            if obj.line_ids:
                for obj1 in obj.line_ids:
                    if obj1.nature == 'debit' and obj1.states != 'returned':
                        result[obj.id] += obj1.document_id.equivalent_amount
        return result

    def _funtion_visible_or_invisible(self, cr, uid, ids, name, args,
                               context=None):
        """ _funtion_visible_or_invisible.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param user: the current user’s ID for security checks,
            @param ids: object id,
            @return: Returns a dictionary.
            Function determines whether to display buttons and undo
            confirmed the statement in the tree view ."""
        result = {}
        if ids:
            list_statemente = self.browse(cr, uid, ids, context)
            list_account = []
            for obj in list_statemente:
                if obj.account_select:
                    account = obj.account_select.id
                    for temp in list_statemente:
                        if temp.account_select.id == account:
                            list_account.append(temp)
                    if obj.state == "confirm" and\
                        obj.id == list_account[-1:][0].id:
                        result[obj.id] = False
                    else:
                        result[obj.id] = True
        return result

    def _funtion_not_confirm(self, cr, uid, ids, lists,
                                   context=None):
        """  _funtion_not_confirm
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: object id,
            @param lists: list of bank statement,
            @param context: context arguments, like lang, time zone
            @return: Returns seguence.
            To see if this one statement confirmed."""
        for aux in lists:
            if aux.state != "confirm":
                return True
            else:
                return False

    def _function_sum_total_credit(self, cr, uid, ids, name, args,
                                   context=None):
        """ _function_sum_total_credit.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: object id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            Sum total credit."""
        if not ids:
            return {}
        result = {}
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            result[obj.id] = 0.0
            if obj.line_ids:
                for obj1 in obj.line_ids:
                    if obj1.nature == 'credit' and obj1.states != 'returned':
                        result[obj.id] += obj1.document_id.equivalent_amount
        return result

    def _get_document_domain(self, cr, uid, date, account, context=None):
        """ _get_document_domain.
           @param self: the self object of class Python,
           @param cr: the current row, from the database cursor,
           @param date: date of bank statement,
           @param account: id of bank account,
           @param context: context arguments, like lang, time zone
           @return: Returns a dictionary.
           Determines the selection of types of financial documents."""
        document_pool = self.pool.get('df.finance.document')
        documen_list_id = []
        list_not_bank = ['check_deposit']
        list_not_bank.extend(DOCUMENT_GROUP['bank'])
        doc_list_search = document_pool.search(cr, uid,
                             [('type', 'not in', list_not_bank), '|',
                             ('company_bank_account_id.id', '=', account.id),
                             ('company_bank_account_id.parent_id.id', '=',
                              account.id),
                             ('state', 'in', ['deposited', 'confirmed',
                                                'processed', 'transit',
                                                'pending'])])
        doc_list_bank_search = document_pool.search(cr, uid,
                             [('type', 'in', DOCUMENT_GROUP['bank']), '|',
                             ('company_bank_account_id.id', '=', account.id),
                             ('company_bank_account_id.parent_id.id', '=',
                              account.id),
                             ('state', '=', 'processed')])
        if doc_list_search:
            for document in document_pool.browse(cr, uid, doc_list_search,
                                                 context=context):
                if document.type not in ['change_letter', 'credit_letter',
                                         'be_payment', 'check_deposit']:
                    if document.emission_date <= date:
                        documen_list_id.append(document.id)
                else:
                    if not document.child_ids and document.due_date <= date:
                        documen_list_id.append(document.id)
        if doc_list_bank_search:
            for document in document_pool.browse(cr, uid, doc_list_bank_search,
                                                 context=context):
                if document.emission_date <= date:
                    documen_list_id.append(document.id)
        return documen_list_id

    def _function_sum_total_expenses_in_transit(self, cr, uid, ids, name, args,
                                                context=None):
        """ _function_sum_total_expenses_in_transit.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: object id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            sum total expenses in transit."""
        document_pool = self.pool.get('df.finance.document')
        if not ids:
            return {}
        result = {}
        trans_objs = self.browse(cr, uid, ids, context=context)
        for trans_obj in trans_objs:
            list_doc_ids = self._get_document_domain(cr, uid,
                      trans_obj.date_statement, trans_obj.account_select)
            if list_doc_ids:
                result[trans_obj.id] = 0.0
                for doc_obj in document_pool.browse(cr, uid, list_doc_ids,
                                                    context):
                    if doc_obj.nature == 'debit':
                        if doc_obj.state == 'transit':
                            result[trans_obj.id] += doc_obj.equivalent_amount
                return result
            return {}

    def _function_sum_total_income_in_transit(self, cr, uid, ids, name, args,
                                   context=None):
        """ _function_sum_total_income_in_transit.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: object id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            Sum total income in transit."""
        document_pool = self.pool.get('df.finance.document')
        if not ids:
            return {}
        result = {}
        trans_objs = self.browse(cr, uid, ids, context=context)
        for trans_obj in trans_objs:
            list_doc_ids = self._get_document_domain(cr, uid,
                      trans_obj.date_statement, trans_obj.account_select)
            if list_doc_ids:
                result[trans_obj.id] = 0.0
                for doc_obj in document_pool.browse(cr, uid, list_doc_ids,
                                                    context):
                    if doc_obj.nature == 'credit':
                        if doc_obj.state == 'deposited':
                            result[trans_obj.id] += doc_obj.equivalent_amount
                return result
            return {}

    def _function_sum_ending_balance_book(self, cr, uid, ids, name, args,
                                   context=None):
        """ _function_sum_ending_balance_book.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: object id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            calculate ending balance book."""
        if not ids:
            return {}
        result = {}
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            result[obj.id] = obj.balance_end_bank + obj.in_transit_income -\
             obj.in_transit_expenses + obj.credits_indebit - obj.dedits_indebit
        return result

    def _function_end_balance(self, cursor, user, ids, name, attr,
                               context=None):
        """ _function_end_balance.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: object id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            calculate end balance."""
        res = {}
        statements = self.browse(cursor, user, ids, context=context)
        for statement in statements:
            if statement.state in ('draft', 'open'):
                    res[statement.id] = statement.balance_start +\
                     statement.total_credits - statement.total_debits
        for r in res:
            res[r] = round(res[r], 2)
        return res

    def _function_update_account(self, cr, uid, account_select, st_id,
                                  context=None):
        """ _function_update_account.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: object id,
            @param account_select: account id selected,
            @param st_id: bank statement id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            update dates bank account asociate a bank statement."""
        pool_account = self.pool.get('res.partner.bank')
        statement = self.browse(cr, uid, st_id, context=context)[0]
        if pool_account.browse(cr, uid, account_select,
                               context=context).first_state_account_date:
            return pool_account.write(cr, uid, account_select,
                                      {'blockaded_statement': False,
                                       'current_balance_bank':
                                       statement.balance_end_bank,
                                       'finish_balance_book':
                                       statement.ending_balance_book,
                                       'last_state_account_date':
                                       statement.date_statement},
                                      context=context)
        else:
            historic_pool = self.pool.get('df.finance.state.historic')
            document_pool = self.pool.get('df.finance.document')
            historic_ids = historic_pool.search(cr, uid,
                              [('state_date', '<', statement.date_statement),
                               ('state_key', 'in',
                                ['processed', 'transit', 'deposited'])])
            historic_obj = historic_pool.browse(cr, uid, historic_ids, context)
            list_document_id = []
            for aux in historic_obj:
                list_document_id.append(aux.finance_document_id.id)
            list_document_id_set = list(set(list_document_id))
            document_objs = document_pool.browse(cr, uid,
                                                 list_document_id_set, context)
            open_balance_book = statement.account_select.open_balance_bank
            for doc in document_objs:
                if doc.nature == 'debit':
                    open_balance_book = open_balance_book - doc.equivalent_amount
                else:
                    open_balance_book = open_balance_book + doc.equivalent_amount
            return pool_account.write(cr, uid, account_select,
                                      {'blockaded_statement': False,
#                                       'open_balance_book': open_balance_book,
                                       'first_state_account_date':
                                       statement.date_statement,
                                       'current_balance_bank':
                                       statement.balance_end_bank,
                                       'finish_balance_book':
                                       statement.ending_balance_book,
                                       'last_state_account_date':
                                       statement.date_statement},
                                      context=context)

    def button_confirm_statement_bank(self, cr, uid, st_id, context=None):
        """ button_confirm_statement_bank.
           @param self: the self object of class Python,
           @param cr: the current row, from the database cursor,
           @param ids: object id,
           @param st_id: bank statement id,
           @param context: context arguments, like lang, time zone
           @return: Returns a dictionary.
           confirm statement bank."""
        st = self.browse(cr, uid, st_id, context=context)[0]
        if  len(st.line_ids) == 0:
            raise osv.except_osv(_("Warning"), _("You must associate at least "
                                  "one statement line"))
        if  not st.balance_end_bank == st.balance_end_real:
            raise osv.except_osv(_("Error!"), _("The statement balance is "
                                 "incorrect !\nThe expected balance is "
                                 "different than the computed one."))
        else:
            observations = ""
            pool_lines = self.pool.get('account.bank.statement.line')
            pool_document = self.pool.get('df.finance.document')
            pool_document_effect = self.pool.get('df.treasury.effect')
            pool_credit_letter = self.pool.get('df.treasury.credit.letter')
            for lines in st.line_ids:
                document = pool_document.browse(cr, uid, lines.document_id.id,
                                              context=context)
                observations = "EC: " + st.statement_number + " Trans: " + \
                                lines.name + " Nota :" + (lines.observation if
                                         lines.observation != False else "")
                if not lines.returns_id and lines.returns_doc == True:
                    if document.type in['change_letter', 'be_payment']:
                        context.update({'nature': document.nature})
                        pool_document_effect.effect_change_state(cr, uid,
                                                              document.id,
                                                              'processed',
                                                              document.date,
                                                              observations,
                                                                  context)
                    elif document.type == 'credit_letter':
                        context.update({'type': document.type,
                                        'nature': document.nature})
                        pool_credit_letter.credit_letter_change_state(cr, uid,
                                                              document.id,
                                                              'processed',
                                                              document.date,
                                                              observations,
                                                                  context)
                    else:
                        context.update({'type': document.type,
                                        'nature': document.nature})
                        pool_document.for_call(cr, uid, [document.id],
                                               'processed',
                                               st.date_statement, observations,
                                               context)
                    pool_lines.change_to_processed(cr, uid, [lines.id])
                    pool_lines.change_to_returned(cr, uid, [lines.id])

                elif lines.returns_id and lines.returns_doc == False:
                    if document.type in ['change_letter', 'be_payment']:
                        context.update({'type': document.type,
                                        'nature': document.nature})
                        pool_document_effect.effect_change_state(cr, uid,
                                                              document.id,
                                                              'returned',
                                                              document.date,
                                                              observations,
                                                                  context)
                    elif document.type == 'credit_letter':
                        context.update({'type': document.type,
                                        'nature': document.nature})
                        pool_credit_letter.credit_letter_change_state(cr, uid,
                                                              document.id,
                                                              'returned',
                                                              document.date,
                                                              observations,
                                                                  context)
                    else:
                        context.update({'type': document.type,
                                        'nature': document.nature})
                        pool_document.for_call(cr, uid, [document.id],
                                               'returned', st.date_statement,
                                                observations, context)
                    pool_lines.change_to_processed(cr, uid, [lines.id])
                else:
                    context.update({'type': document.type,
                                    'nature': document.nature})
                    pool_lines.change_to_processed(cr, uid, [lines.id])
                    pool_document.for_call(cr, uid, [lines.document_id.id],
                                           'processed', st.date_statement,
                                           observations, context)
                pool_lines.write(cr, uid, lines.id,
                                         {'statement_id': st.id,
                                          'statement_date': st.date_statement},
                                                               context=None)
            self._function_update_account(cr, uid, st.account_select.id, st_id,
                                           context)

        self.write(cr, uid, st_id, {'state': 'confirm'},
                          context=context)
        return {
                'name': _("Bank Statement"),
                'view_mode': 'tree,form',
                'view_id': False,
                'view_type': 'form',
                'res_model': 'account.bank.statement',
                'res_id': st_id[0],
                'type': 'ir.actions.act_window',
                'nodestroy': True,
                'context': context}

    def _function_sum_total_surcharge(self, cr, uid, ids, name, args,
                                   context=None):
        """ _function_sum_total_surcharge.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        Sum total surcharge."""
        if not ids:
            return {}
        result = {}
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            result[obj.id] = 0.0
            if obj.line_ids:
                for obj1 in obj.line_ids:
                    if obj1.document_category_id.type_id.type == 'surcharge':
                        if obj1.equivalent_amount:
                            result[obj.id] += obj1.equivalent_amount
        return result

    def _function_sum_total_dedits_indebit(self, cr, uid, ids, name, args,
                                   context=None):
        """ _function_sum_total_dedits_indebit.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        sum total dedits indebit."""
        if not ids:
            return {}
        result = {}
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            result[obj.id] = 0.0
            if obj.line_ids:
                for obj1 in obj.line_ids:
                    if obj1.document_category_id.type_id.type == \
                        'adjustment' and obj1.document_id.nature == 'debit':
                        if obj1.equivalent_amount:
                            result[obj.id] += obj1.equivalent_amount
        return result

    def  _function_sum_total_credits_indebit(self, cr, uid, ids, name, args,
                                   context=None):
        """ _function_sum_total_credits_indebit.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        sum total credits indebit."""
        if not ids:
            return {}
        result = {}
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            result[obj.id] = 0.0
            if obj.line_ids:
                for obj1 in obj.line_ids:
                    if obj1.document_category_id.type_id.type == \
                        'adjustment' and obj1.document_id.nature == 'credit':
                        if obj1.equivalent_amount:
                            result[obj.id] += obj1.equivalent_amount
        return result

    def function_see_credits_indebit(self, cr, uid, ids, context=None):
        """ function_see_credits_indebit.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        see credits indebit."""
        objs = self.browse(cr, uid, ids, context=context)
        if context is None:
            context = {}
        value = {
                'name': _("Credits indebit"),
                'view_mode': 'tree',
                'view_type': 'form',
                'res_model': 'df.finance.document',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'domain': "[('type','=','adjustment'),('nature','=','credit'),('emission_date','=','"+objs[0].date_statement+"')]",
                'target': 'new',
            }
        return value

    def function_see_dedits_indebit(self, cr, uid, ids, context=None):
        """ function_see_dedits_indebit.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        see dedits indebit."""
        objs = self.browse(cr, uid, ids, context=context)
        if context is None:
            context = {}
        value = {
                'name': _("Dedits indebit"),
                'view_mode': 'tree',
                'view_type': 'form',
                'res_model': 'df.finance.document',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'domain': "[('type','=','adjustment'),('nature','=','debit'),('emission_date','=','"+objs[0].date_statement+"')]",
                'target': 'new',
            }
        return value

    def _get_ending_balance_book(self, cr, uid, context=None):
        """ _get_ending_balance_book.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        get ending balance book."""
        result = {}
        return result

    def function_returns_transaction(self, cr, uid, ids, name, args,
                                     context=None):
        """ function_returns_transaction.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        function returns transaction."""
        pool_transaction = self.pool.get('account.bank.statement.line')
        pool_transaction.function_returns(self, cr, uid, ids, name, args,
                                           context=None)
        return {}

    def _change_state_doc_bank(self, cr, uid, ids, type_categ, date_statement,
                               observations, context=None):
        """ _change_state_doc_bank.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        change state doc bank."""
        pool_document = self.pool.get('df.finance.document')
        doc = pool_document.browse(cr, uid, ids, context)
        context.update({'type': doc.type, 'nature': doc.nature})
        if doc.state == 'draft':
            pool_document.for_call(cr, uid, [doc.id], 'confirmed',
                                   date_statement, observations, context)
            pool_document.document_bank_statement(cr, uid, [doc.id],
                                                  context)
        elif doc.state == 'confirmed':
            pool_document.document_bank_statement(cr, uid, [doc.id],
                                                  context)

    def change_state_document(self, cr, uid, ids, line_id, date_statement,
                              observations, context=None):
        """ change_state_document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param line_id: transaction of bank statement,
        @param date_statement: date of bank statement,
        @param observations: observations,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        change state documents."""
        transaction_pool = self.pool.get('account.bank.statement.line')
        for l in line_id:
            if l[0] == 0:
                doc_id = l[2]['document_id']
                self.change_state(cr, uid, doc_id, date_statement,
                             observations, context)
            elif l[0] == 1:
                if 'document_id' in l[2]:
                    doc_id = l[2]['document_id']
                else:
                    doc_id = transaction_pool.browse(cr, uid, l[1],
                                                     context).document_id.id
                self.change_state(cr, uid, doc_id, date_statement,
                                  observations, context)
        return {}

    def change_state(self, cr, uid, doc_id, date_statement, observations,
                     context=None):
        """ change_state.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param doc_id: document id,
        @param date_statement: date of bank statement,
        @param observations: observations,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        change state of documents."""
        state = ''
        pool_document = self.pool.get('df.finance.document')
        doc = pool_document.browse(cr, uid, doc_id, context=context)
        context.update({'type': doc.type, 'nature': doc.nature})
        if doc.state != 'processed':
            state = 'bank_statement'
        else:
            state = 'bank_statement_r'
        if doc.type in DOCUMENT_GROUP['bank']:
            self._change_state_doc_bank(cr, uid, doc_id, type, date_statement,
                                        observations, context=context)
        elif doc.type in ['check', 'transfer', 'cash_deposit']:
            if doc.state != 'processed':
                self.change_state_document_transaction(cr, uid, doc_id,
                                           date_statement, observations,
                                           context=context)
                pool_document.document_bank_statement(cr, uid, [doc_id],
                                                      context)
            else:
                pool_document.document_bank_statement_r(cr, uid, [doc_id],
                                                        context)
        elif doc.type in  ['change_letter', 'be_payment']:
            pool_document_effect = self.pool.get('df.treasury.effect')
            effect_id = pool_document_effect.search(cr, uid,
                                           [('document_id.id', '=', doc_id)])
            pool_document_effect.effect_change_state(cr, uid, effect_id, state,
                                      date_statement, observations, context)
        elif doc.type in  ['credit_letter']:
            pool_credit_letter = self.pool.get('df.treasury.credit.letter')
            credit_letter_id = pool_credit_letter.search(cr, uid,
                                           [('document_id.id', '=', doc_id)])
            pool_credit_letter.credit_letter_change_state(cr, uid,
             credit_letter_id, state, date_statement, observations, context)
        else:
            if doc.state != 'processed':
                pool_document.document_bank_statement(cr, uid, [doc_id],
                                                      context)
            else:
                pool_document.document_bank_statement_r(cr, uid, [doc_id],
                                                        context)

    def onchange_line_ids(self, cr, uid, ids, line_ids, context=None):
        """ onchange_line_ids.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param line_id: transaction of bank statement,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        Function that is activated when any change is made to
        the transactions statement."""
        transaction_obj = self.pool.get('account.bank.statement.line')
        category_obj = self.pool.get('df.finance.document.category')
        document_ids = []
        sel_doc_ids = []
        for l in line_ids:
            if l[0] == 0:
                categ = category_obj.browse(cr, uid,
                                            l[2]['document_category_id'])
                if categ.type_id.type == 'check':
                    document_ids.append(l[2]['document_id'])
                sel_doc_ids.append(l[2]['document_id'])
            elif l[0] == 1:
                if 'document_category_id' in l[2]:
                    categ = category_obj.browse(cr, uid,
                                                l[2]['document_category_id'])
                    if categ.type_id.type == 'check':
                        document_ids.append(l[2]['document_id'])
                    sel_doc_ids.append(l[2]['document_id'])
                else:
                    trans = transaction_obj.browse(cr, uid, l[1], context)
                    if trans.document_category_id.type_id.type == 'check':
                        document_ids.append(trans.id)
                    sel_doc_ids.append(trans.document_id.id)
            elif l[0] == 4:
                trans = transaction_obj.browse(cr, uid, l[1], context)
                if trans.document_category_id.type_id.type == 'check':
                    document_ids.append(trans.id)
                sel_doc_ids.append(trans.document_id.id)
        res = {}

        if document_ids:
            document_ids = list(set(document_ids))
            res['list_lines'] = document_ids

        res['selected_document_ids'] = str(sel_doc_ids)

        return {'value': res}

    def function_undo(self, cr, uid, ids, context=None):
        """ function_undo.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        function for undo bank statement."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if ids:
            self.button_cancel(cr, uid, ids, context=context)
            statement_obj = self.browse(cr, uid, ids[0], context=context)
            docum_pool = self.pool.get('df.finance.document')
            for lines in statement_obj.line_ids:
                if lines.document_id.type in DOCUMENT_GROUP['bank']:
                    if lines.document_id.type != DOCUMENT_GROUP['bank'][2]:
                        docum_pool.write(cr, uid, lines.document_id.id,
                                          {'state': 'draft',
                                            'status_bar': 'draft'},
                                          context=context)

            self.unlink(cr, uid, ids, context)
#        return {
#                'name': _("Bank Statement"),
#                'view_mode': 'tree,form',
#                'view_id': False,
#                'view_type': 'form',
#                'res_model': 'account.bank.statement',
##                'res_id': False,
#                'type': 'ir.actions.act_window',
##                'nodestroy': True,
#                'context': context}

    def unlink(self, cr, uid, ids, context=None):
        """ unlink.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        function for unlink bank statement."""
        pool_account = self.pool.get('res.partner.bank')
        statement_obj = self.browse(cr, uid, ids, context=context)[0]
        pool_document = self.pool.get('df.finance.document')
        pool_trans = self.pool.get('account.bank.statement.line')
        pool_account.write(cr, uid, statement_obj.account_select.id,
                           {'blockaded_statement': False})
        stat = self.read(cr, uid, ids, ['state'], context=context)
        unlink_ids = []
        unlink_docs = []
        unlink_trans = []
        for t in stat:
            if t['state'] in ('draft'):
                unlink_ids.append(t['id'])
                for line in statement_obj.line_ids:
                    unlink_trans.append(line.id)
                    doc_obj = pool_document.browse(cr, uid,
                                                   line.document_id.id,
                                                            context=context)
                    if doc_obj.state == 'bank_statement_r':
                        pool_document.for_call(cr, uid, [doc_obj.id],
                                   'processed', statement_obj.date_statement,
                                       statement_obj.observations, context)
                    else:
                        if doc_obj.type == DOCUMENT_GROUP['bank'][0]:
                            for aux in doc_obj.child_ids:
                                pool_document.write(cr, uid, aux.id,
                                                    {'percent_surcharge': 0,
                                                    'amount_surcharge': False},
                                                    context)
                            unlink_docs.append(doc_obj.id)
                        elif doc_obj.type == DOCUMENT_GROUP['bank'][2]:
                            unlink_docs.append(doc_obj.id)
                        self.change_state_document_transaction(cr, uid,
                             line.document_id.id, statement_obj.date_statement,
                              statement_obj.observations, context)
                pool_trans.unlink(cr, uid, unlink_trans, context=context)
                pool_document.unlink(cr, uid, unlink_docs, context=context)
            else:
                last_state = self.search(cr, uid, [], order='date ASC',
                                         limit=1)
                if ids != last_state:
                    raise osv.except_osv(_("Error!"), _("You can only Delete,"
                     "Cancel or Undo the last statement because it balances "
                     "would be imbalanced,"))
                else:
                    raise osv.except_osv(_('Invalid action !'),
                                         _('In order to'
                    'delete a bank statement, you must first cancel it'
                    ' to delete related journal items.'))
        osv.osv.unlink(self, cr, uid, unlink_ids, context=context)
        return True

    def change_state_document_transaction(self, cr, uid, document_id,
                                date_statement, observations, context=None):
        """ change_state_document_transaction.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param document_id: document id,
        @param date_statement: date of bank statement,
        @param observations: observations,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        Function to change state when the business document
        associated with a transaction, change the status of
        the transaction.."""
        pool_document = self.pool.get('df.finance.document')
        pool_document_effect = self.pool.get('df.treasury.effect')
        document_obj = pool_document.browse(cr, uid, document_id,
                                            context=context)
        context.update({'type': document_obj.type,
                        'nature': document_obj.nature})
        if document_obj.nature == 'credit':
            if document_obj.type == 'cash_deposit':
                pool_document_cash = self.pool.get('df.cash.document')
                document_cash_ids = pool_document_cash.search(cr, uid,
                                      [('document_id', '=', document_obj.id)],
                                      context=context)
                pool_document_cash.doc_deposit(cr, uid, document_cash_ids,
                                               context)
            elif document_obj.type == 'check':
                if document_obj.state != 'deposited':
                    pool_document.for_call(cr, uid, [document_obj.id],
                                           'deposited', date_statement,
                                           observations, context)
            elif document_obj.type in ['transfer', 'liquidity_letter']:
                if document_obj.state != 'confirmed':
                    pool_document.for_call(cr, uid, [document_obj.id],
                                           'confirmed', date_statement,
                                           observations, context)
            elif document_obj.type in ['change_letter', 'be_payment']:
                effect_id = pool_document_effect.search(cr, uid,
                                     [('document_id.id', '=', document_id)])
                if document_obj.state != 'confirmed':
                    pool_document_effect.effect_change_state(cr, uid,
                                     effect_id, 'confirmed', date_statement,
                                         observations, context)
        elif document_obj.nature == 'debit':
            if document_obj.type in ['transfer', 'check', 'onat_model',
                                     'liquidity_letter']:
                if document_obj.state != 'transit':
                    pool_document.for_call(cr, uid, [document_obj.id],
                                           'transit', date_statement,
                                           observations, context)
            elif document_obj.type in ['change_letter', 'be_payment']:
                effect_id = pool_document_effect.search(cr, uid,
                                     [('document_id.id', '=', document_id)])
                if document_obj.state != 'pending':
                    pool_document_effect.effect_change_state(cr, uid,
                                       effect_id, 'pending', date_statement,
                                           observations, context)
            elif document_obj.type == 'credit_letter':
                pool_credit_letter = self.pool.get('df.treasury.credit.letter')
                credit_letter_id = pool_credit_letter.search(cr, uid,
                                     [('document_id.id', '=', document_id)])
                if document_obj.state != 'pending':
                    pool_credit_letter.credit_letter_change_state(cr, uid,
                                      credit_letter_id, 'pending',
                                      date_statement, observations, context)
        return {}

    def view_header_get(self, cr, uid, view_id, view_type, context=None):
        if view_type == 'form':
            return _('Bank Statement')
        elif view_type == 'search' or view_type == 'tree':
            return _('Bank Statements')
        return False

    _columns = {
        'account_select':
            fields.many2one('res.partner.bank', 'Bank Account', required=True,
                        help=_("Bank account that applies the statement.")),
        'select_account':
            fields.integer('select', store=False),
        'journal_id': fields.many2one('account.journal', 'Journal',
                                      required=True, readonly=True,
                                      states={'draft': [('readonly', False)]},
                                      help=_("Select bank journal to record")
                                            + _("payments from customers and")
                                            + _("suppliers.")),
        'reference':
            fields.char('Reference', size=64, required=False, readonly=False,
                        help=_("Alternative number statement.")),
        'conciliate':
            fields.boolean('Conciliate'),
        'agency_account':
            fields.char('Agency', size=64, readonly=True,
                        help=_("Banking agency or bank to which belongs the")
                            + _(" bank account.")),
        'statement_number':
            fields.char('Statement Number', size=64, required=False,
                        readonly=True, help=_("Consecutive automatically")
                                            + _("generated,which restarts at")
                                            + _("the end of the year.")),
        'total_credits':
            fields.function(_function_sum_total_credit, type='float',
                            string='Total Credits', store=True,
                            help=_('Sum of all registered credits in the')
                                 + _('statement.')),
        'total_debits':
            fields.function(_function_sum_total_debit, type='float',
                            string='Total Debits', store=True,
                            help=_('Sum of all registered debits in the')
                                 + _(' statement.')),
         'in_transit_income':
            fields.function(_function_sum_total_income_in_transit,
                             type='float', string='In transit income',
                              store=True,
                              help=_('Income to be credited by bank.')),
        'in_transit_expenses':
            fields.function(_function_sum_total_expenses_in_transit,
                            type='float', string='In transit expenses',
                            store=True,
                            help=_('Expenses to be credited by bank.')),
        'dedits_indebit':
            fields.function(_function_sum_total_credits_indebit,
                             type='float', string='Dedits indebit',
                              store=True,
                              help=_('Credits indebit.')),
        'credits_indebit':
            fields.function(_function_sum_total_dedits_indebit,
                            type='float', string='Credits indebit',
                            store=True,
                            help=_('Dedits indebit.')),
        'total_surcharge':
            fields.function(_function_sum_total_surcharge, type='float',
                            string='Total Surcharge', store=True,
                            help=_('Sum of all charges imposed on the ')
                                   + _('account statement.')),
        'ending_balance_book':
            fields.function(_function_sum_ending_balance_book, type='float',
                            string='Ending Balance Book', store=True,
                            readonly=True,
                            help=_('Transactions recorded in the accounts,')
                        + _('results of adding bank ending balance plus')
                        + _('income in transit minus expenditure in transit')
                             ),
        'partner_id':
            fields.many2one('res.partner', 'Partner', required=False,
                             store=False),
        'balance_end_bank': fields.function(_function_end_balance,
                                            type='float',
                                            store=True,
                                            string="Balance end bank",
                                            help=_('Results of adding the')
                                                + _('beginning balance plus')
                                                + _('total bank credits minus')
                                                + _('total debits.')),
        'list_lines': fields.many2many('df.finance.document',
                                       'df_bank_statement_document_rel',
                                       'statement_id', 'document_id',
                                       'Documents'),
        'selected_document_ids':
            fields.dummy(string='Selected Document',
                         relation='df.finance.document', type='char'),
        'observations':
            fields.text('Observations', help=_("Comments on the statement.")),
        'realized_by_id':
            fields.many2one('hr.employee', 'Realized by', required=True,
                            help=_("Personal elaborates ​​the statement.")),
        'approved_by_id':
            fields.many2one('hr.employee', 'Approved by', required=True,
                            help=_("Personal responsible for approving the")
                                 + _("statement.")),
        'visible_or_invisible':
            fields.function(_funtion_visible_or_invisible, type='boolean',
                            string='visible or invisible', store=False),
        'company_id_select':
            fields.many2one('res.company', 'company_id_select', required=False,
                             store=False),
        'date_statement': fields.date('Emission Date', required=True,
                                      help=_("Creation date statement.")),
    }
    _defaults = {
        'company_id_select': lambda self, cr, uid, c:\
         self.pool.get('res.company')._company_default_get(cr, uid,
                                        'account.bank.statement', context=c),
        'partner_id': lambda self, cr, uid, c:\
         self._get_company_partner_id(cr, uid, 'account.bank.statement',
                                      context=None),
        'selected_document_ids': False
    }

    def _check_realized_by_approved_by(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if ids:
            for obj in self.browse(cr, uid, ids, context=context):
                if obj.realized_by_id == obj.approved_by_id:
                    return False
                else:
                    return True

    _constraints = [
                    (_check_realized_by_approved_by,
                     "Error! The person who realized the bank statements must "
                     " be different from the person who approved.",
                    ['realized_by_id', 'approved_by_id']),
    ]

    def _get_company_partner_id(self, cr, uid, object_=False, field=False,
                                 context=None):
        """ _get_company_partner_id.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        Check if the object for this company have a default value."""
        if not context:
            context = {}
        company_id = self.pool.get('res.company')._company_default_get(cr, uid,
                                        'account.bank.statement', context=None)
#        args = [('object_id.model', '=', object_), ('field_id', '=', field)]

        company_obj = self.pool.get('res.company').browse(cr, uid, company_id,
                                                   context=context)
        return company_obj.partner_id.id

    def function_select_document_memory(self, cr, uid, ids, context=None):
        """ function_select_document_memory.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        Function that allows you to select the documents to be
        added to the statement."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        vals = {}
        if ids:
            context['active_id'] = ids[0]
            obj = self.browse(cr, uid, ids[0], context)
            document_ids = [line.document_id.id for line in obj.line_ids]
            if document_ids:
                document_to_save = list(set(document_ids))
                vals.update({'document_ids': [(6, 0, document_to_save)]})
        jspm_obj = self.pool.get('df.bank.select.document.memory')
        jspm_id = jspm_obj.create(cr, uid, vals, context=context)
        return {
            'name': _("Select Documents"),
            'view_mode': 'form',
            'view_id': False,
            'view_type': 'form',
            'res_model': 'df.bank.select.document.memory',
            'res_id': jspm_id,
            'type': 'ir.actions.act_window',
            'nodestroy': True,
            'target': 'new',
            'domain': '[]',
            'context': context
        }

    def function_see_transit_income(self, cr, uid, ids, context=None):
        """ function_see_transit_income.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        see transit income."""
        if context is None:
            context = {}
        jspm_obj = self.pool.get('df.bank.see.document.memory')
        jspm_id = jspm_obj.create(cr, uid, {}, context=context)
        value = {
                'name': _("Documents"),
                'view_mode': 'form',
                'view_id': False,
                'view_type': 'tree',
                'res_id': jspm_id,
                'res_model': 'df.bank.see.document.memory',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'nodestroy': True,
                'target': 'new',
                'context': context
            }
        return value

    def function_see_transit_expenses(self, cr, uid, ids, context=None):
        """ function_see_transit_expenses.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        see transit expenses."""
        if context is None:
            context = {}
        jspm_obj = self.pool.get('df.bank.see.document.memory.expenses')
        jspm_id = jspm_obj.create(cr, uid, {}, context=context)
        value = {
                'name': _("Documents"),
                'view_mode': 'form',
                'view_id': False,
                'view_type': 'tree',
                'res_id': jspm_id,
                'res_model': 'df.bank.see.document.memory.expenses',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'nodestroy': True,
                'target': 'new',
                'context': context
            }
        return value

    def onchange_date_statement(self, cr, uid, ids, account_select,
                                 date_statement, context=None):
        """ onchange_date_statement.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param account_select: account select id,
        @param date_statement: dateof bank statement,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        Function that is activated when the date of the balance is
        changed."""
        dateState = datetime.strptime(str(date_statement), '%Y-%m-%d')
        dateDay = datetime.today()
        statement_obj = self.browse(cr, uid, [],
                                              context=context)
        if dateState > dateDay:
            warning = {
              'title': _('Error'),
              'message': _("You can not create "
                              "a statement date greater than today.")}
            return {'warning': warning, 'value': {'date_statement': False}}
        if statement_obj:
            var = statement_obj[len(statement_obj) - 1]
            vardate = datetime.strptime(str(var.date_statement), '%Y-%m-%d')
            if dateState < vardate or dateState > dateDay:
                if var.account_select.id == account_select:
                    warning = {
                    'title': _('Error'),
                    'message': _("You can not create "
                                            "a statement dated less than the"
                                            "last set,or greater than today.")}
                    return {'warning': warning,
                            'value': {'date_statement': False}}
                elif dateState > dateDay:
                    warning = {
                    'title': _('Error'),
                    'message': _("You can not create "
                                    "a statement date greater than today.")}
                    return {'warning': warning,
                            'value': {'date_statement': False}}

        period = self.pool.get('account.period')
        period_objs = period.browse(cr, uid, period.search(cr, uid, []),
                                     context=context)
        date = time.strptime(str(date_statement), "%Y-%m-%d")
        month = date.tm_mon
        period_id = []
        for aux in period_objs:
            month1 = time.strptime(str(aux.date_start), "%Y-%m-%d")
            month2 = time.strptime(str(aux.date_stop), "%Y-%m-%d")
            if month >= month1.tm_mon and  month <= month2.tm_mon:
                period_id = aux.id
                break
        if date.tm_wday == 6:
            date = datetime.strptime(date_statement,
                                     '%Y-%m-%d') + relativedelta(days=+1)
        else:
            date = datetime.strptime(date_statement, '%Y-%m-%d')
        return {'value': {'date_statement': date.strftime('%Y-%m-%d'),
                          'period_id': period_id}}

    def onchange_period(self, cr, uid, ids, date_statement, period_id,
                        context=None):
        """ onchange_date_statement.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param period_id: period id,
        @param date_statement: dateof bank statement,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        Function that is activated when the period of the balance is
        changed."""
        period = self.pool.get('account.period')
        if date_statement:
            date = time.strptime(str(date_statement), "%Y-%m-%d")
            period_objs = period.browse(cr, uid, period.search(cr, uid, []),
                                         context=context)
            month = date.tm_mon
            period_id = []
            for aux in period_objs:
                month1 = time.strptime(str(aux.date_start), "%Y-%m-%d")
                month2 = time.strptime(str(aux.date_stop), "%Y-%m-%d")
                if aux.date_start != aux.date_stop:
                    if month >= month1.tm_mon and  month <= month2.tm_mon:
                        period_id = aux.id
                        break
        return {'value': {'period_id': period_id}}

    def onchange_assigning_balance(self, cr, uid, ids, account_select,
                                   select_account, date, context=None):
        """ onchange_date_statement.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param account_select: account id,
        @param select_account: account id,
        @param date: date of bank statement,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        Function that assigning balance."""
        if account_select:
            account_obj = self.pool.get('res.partner.bank')
            bank_account = account_obj.browse(cr, uid, account_select,
                                                   context=context)
            statemets_objs = self.search(cr, uid, [('account_select.id', '=',
                                                    account_select),
                                                   ('date_statement', '=',
                                                    date)],
                                          limit=1)
            statemets_objs_date = self.search(cr, uid,
                                               [('account_select.id', '=',
                                                  account_select),
                                                 ('state', '=', 'draft')],
                                                  limit=1)
            date_aux = ' '
            if len(statemets_objs) != 0:
                    warning = {
                       'title': _('Warning !'),
                       'message': _('There is already a\
                                  statement with the same account at \
                                  the same date that you are trying to create')
                               }
                    return {'value': {'account_select': []},
                        'warning': warning}
            elif len(statemets_objs_date) != 0:
                    warning = {
                           'title': _('Warning !'),
                           'message': _('there is already a statement in draft\
                            status with the same bank account')
                        }
                    return {'value': {'account_select': []},
                             'warning': warning}

            else:
                if select_account != 0:
                    bank_account_select = account_obj.browse(cr, uid,
                                                             select_account,
                                                             context=context)
                    if bank_account_select:
                        account_obj.write(cr, uid, select_account,
                                         {'blockaded_statement': False},
                                          context=context)
                statemets_objs_ids = self.search(cr, uid,
                                               [('account_select.id', '=',
                                                  account_select),
                                                 ('state', '=', 'confirm')])
                if statemets_objs_ids:
                    statemets_objs_aux = self.browse(cr, uid,
                                                         statemets_objs_ids,
                                                             context=context)
                    statemet_objet = \
                                statemets_objs_aux[len(statemets_objs_aux) - 1]
                    balance_start = statemet_objet.balance_end_bank
                    date_aux = datetime.strptime(statemet_objet.date_statement,
                                         '%Y-%m-%d') + relativedelta(days=+1)
                else:
                    balance_start = bank_account.balance_bank_available
                return {'value': {
                                  'balance_start': balance_start,
                                  'select_account': account_select,
                                  'date_statement': \
                                            date_aux.strftime('%Y-%m-%d') \
                                                if date_aux != ' ' else date,
                                  'agency_account': \
                                        bank_account.bank.short_description}}
        return {}

    def onchange_journal(self, cr, uid, ids, journal_id, context=None):
        """ onchange_journal.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param journal_id: journal id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        Function that is activated when the journal of the balance is
        changed."""
        final_account_list = []
        list_acco = []
        list_aux = []
        if journal_id:
            journal_obj = self.pool.get('account.journal')
            journal = journal_obj.browse(cr, uid, journal_id,
                                          context=context)
            list_acco = self._get_account(cr, uid, context)
            account_obj = self.pool.get('res.partner.bank')
            for aux in list_acco:
                list_aux.append(int(aux[0]))
            bank_account = account_obj.browse(cr, uid, list_aux,
                                              context=context)
            for list_acc in bank_account:
                if list_acc.company_id.id == journal.company_id.id:
                    final_account_list.append(list_acc.id)
            return {'value': {'account_id': final_account_list}}
        return {}

    def button_cancel(self, cr, uid, ids, context=None):
        """ button_cancel.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: object id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary.
        Function that cancel the bank statement."""
        statement_obj = self.browse(cr, uid, ids[0], context)
        pool_account = self.pool.get('res.partner.bank')
        pool_transaction = self.pool.get('account.bank.statement.line')
        pool_document = self.pool.get('df.finance.document')
        if statement_obj.period_id and \
                                    statement_obj.period_id.state == 'draft':
            if statement_obj.account_select:
                pool_account.write(cr, uid, statement_obj.account_select.id,
                    {'blockaded_statement': False,
                     'current_balance_bank':
                     statement_obj.account_select.current_balance_bank +
                     statement_obj.total_debits - statement_obj.total_credits,
                     'finish_balance_book': statement_obj.ending_balance_book +
                                           statement_obj.total_debits -
                                           statement_obj.total_credits},
                                           context=context)
            for lines in statement_obj.line_ids:
                pool_transaction.change_to_draft(cr, uid, [lines.id])
                aux = pool_transaction.search(cr, uid,
                                              [('statement_id.id', '=',
                                                     statement_obj.id),
                                                    ('document_id.id', '=',
                                                     lines.document_id.id)])
                if len(aux) != 2:
                    if lines.returns_id:
                        pool_document.document_bank_statement_r(cr, uid,
                                                     [lines.document_id.id],
                                                         context)
                    else:
                        pool_document.document_bank_statement(cr, uid,
                                                     [lines.document_id.id],
                                                         context)
                elif lines.document_id.state != 'bank_statement':
                        pool_document.document_bank_statement(cr, uid,
                                                     [lines.document_id.id],
                                                         context)
        else:
            raise osv.except_osv(_("Error!"), _("You can not Cancel the"
                                   "statement ,because the period is done"))
        return super(df_bank_statement, self).button_cancel(cr, uid, ids,
                                                            context)

df_bank_statement()

#Esta clase es para crear el objeto en memoria que
# permite mostrar y agregar los documentos al estado
#de cuentas por el boton agregar documentos.


class df_bank_select_document_memory(osv.osv_memory):

    _name = "df.bank.select.document.memory"

    def _function_create_document_ids(self, cr, uid, ids, name, args,
                                       context=None):
        return {'value': {'document_ids': {}}}

    def _get_document_domain(self, cr, uid, date, account, context=None):
        statement_pool = self.pool.get('account.bank.statement')
        list_doc = statement_pool._get_document_domain(cr, uid, date, account,
                                                       context)
        return str(list_doc)

    def _function_document_id_select(self, cr, uid, ids, name, args,
                                     context=None):
        if not ids:
            return {}
        result = {}
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            result[obj.id] = self._get_document_domain(cr, uid, obj.date,
                                                       obj.account_id,
                                                       context)
        return result

    _columns = {
        'document_ids': fields.many2many('df.finance.document',
                                       'df_bank_document_memory_rel',
                                       'select_document_id', 'document_id',
                                       'Documents'),
        'date':
            fields.date('Date', invisible=True),
        'account_id':
            fields.many2one('res.partner.bank', 'Account', invisible=True),
        'document_id_select':
            fields.function(_function_document_id_select, type='char',
                            string='Document id select'),
        'confirmed':
            fields.boolean('confirmed', store=False),
    }

    def default_get(self, cr, uid, fields, context=None):
        """Define default values ​​for df.bank.select.document.memory"""
        if context is None:
            context = {}
        res = super(df_bank_select_document_memory, self).default_get(cr,
                                        uid, fields, context=context)
        if 'date_ec' in context:
            res['date'] = context['date_ec']
        if 'account' in context:
            res['account_id'] = context['account']
        return res

    def confirm(self, cr, uid, ids, context=None):
        document_ids = self.browse(cr, uid, ids[0],
                                   context=context).document_ids
        model = self.pool.get(context['active_model'])
        transactions = model.browse(cr, uid, context['active_id'],
                                     context).line_ids
        document_model_ids = [(t.document_id.id, t.id) for t in transactions]
        document_memory_ids = [m.id for m in document_ids]
        document_to_save = list(set(document_memory_ids).
                           difference(set(dict(document_model_ids).keys())))
        document_to_delete = list(set(dict(document_model_ids).keys()).
                                       difference(set(document_memory_ids)))
        document_obj = self.pool.get('df.finance.document')
        transaction_list = []
        if document_to_save:
            for d in document_obj.browse(cr, uid, document_to_save, context):
                if d.nature == 'debit':
                    na = 'credit'
                else:
                    na = 'debit'
                if d.state == "processed":
                    data = {
                        'document_category_id': d.type_id.id,
                        'nature': na,
                        'amount': d.equivalent_amount,
                        'document_id': d.id,
                        'type': d.type_id.type,
                        'observation': d.description,
                        'partner_id': d.partner_id.id,
                        'ref': d.acronym,
                        'lot': d.lot,
                        'journal_id': d.journal_id.id,
                        'returns_id': d.id,
                        'returns_doc': False
                    }
                    transaction_list.append((0, 0, data))
                else:
                    data = {
                        'document_category_id': d.type_id.id,
                        'nature': d.nature,
                        'amount': d.equivalent_amount,
                        'document_id': d.id,
                        'type': d.type_id.type,
                        'observation': d.description,
                        'partner_id': d.partner_id.id,
                        'ref': d.acronym,
                        'lot': d.lot,
                        'journal_id': d.journal_id.id,
                        'returns_doc': False}
                    transaction_list.append((0, 0, data))

        for doc_delete in document_to_delete:
            for doc_model in document_model_ids:
                init_dict = {doc_model[0]: []}
                {doc_model[0]: init_dict[doc_model[0]].append(doc_model[1])}
                if doc_delete in dict(init_dict):
                    transaction_list.append((2, dict(init_dict)[doc_delete]))
        if transaction_list:
            model.write(cr, uid, context['active_id'], {'line_ids':
                                                        transaction_list},
                                                         context=context)
        return {'type': 'ir.actions.act_window_close'}

df_bank_select_document_memory()

#Esta clase es para crear el objeto en memoria que
# permite mostrar y agregar los documentos de banco al estado
#de cuentas por el boton agregar documentos.


class df_bank_see_document_memory(osv.osv_memory):

    _name = "df.bank.see.document.memory"

    def _get_document_domain(self, cr, uid, date, account, context=None):
        statement_pool = self.pool.get('account.bank.statement')
        list_doc = statement_pool._get_document_domain(cr, uid, date, account,
                                                       context)
        return list_doc

    def _function_document_id_see1(self, cr, uid, ids, name, args,
                                     context=None):
        document_pool = self.pool.get('df.finance.document')
        statement_pool = self.pool.get('account.bank.statement')
        idsEstatement = context['active_ids']
        if not ids:
            return {}
        result = {}
        list_ = []
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            trans_objs = statement_pool.browse(cr, uid, idsEstatement,
                                               context=context)
            for trans_obj in trans_objs:
                list_doc_ids = self._get_document_domain(cr, uid,
                         trans_obj.date_statement, trans_obj.account_select.id)
                if list_doc_ids:
                    result[obj.id] = []
                    for doc_obj in document_pool.browse(cr, uid, list_doc_ids,
                                                        context=context):
                        if doc_obj.nature == 'credit':
                            if doc_obj.state == 'deposited':
                                list_.append(doc_obj.id)
            result[obj.id] = list_
        return result

    def _function_document_id_canceled1(self, cr, uid, ids, name, args,
                                     context=None):
        document_pool = self.pool.get('df.finance.document')
        statement_pool = self.pool.get('account.bank.statement')
        idsEstatement = context['active_ids']
        if context is None:
            context = {}
        result = {}
        list_ = []
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            statement_objs = statement_pool.browse(cr, uid, idsEstatement,
                                                   context=context)
            if statement_objs:
                for aux in statement_objs:
                    if aux.date_statement and aux.account_select:
                        document_ids = document_pool.search(cr, uid,
                                  [('emission_date', '<=', aux.date_statement),
                                   ('state', '=', 'cancelled')])
                    document_objs = document_pool.browse(cr, uid,
                                                         document_ids, context)
                    for doc_obj in document_objs:
                        if doc_obj.nature == 'credit' and \
                                    doc_obj.company_bank_account_id.id == \
                                            statement_objs.account_select.id:
                            list_.append(doc_obj.id)
                    result[obj.id] = list_
        return result

    _columns = {
        'document_id_see':
            fields.function(_function_document_id_see1, type='one2many',
                    string='Document id see', relation="df.finance.document"),
        'document_id_canceled':
            fields.function(_function_document_id_canceled1, type='one2many',
                string='Document id canceled', relation="df.finance.document"),
    }

df_bank_see_document_memory()

#Esta clase es para crear el objeto en memoria que
# permite mostrar los documentos de banco que estan
# asociados al estado de cuentas


class df_bank_see_document_memory_expenses(osv.osv_memory):

    _name = "df.bank.see.document.memory.expenses"

    def _get_document_domain(self, cr, uid, date, account, context=None):
        statement_pool = self.pool.get('account.bank.statement')
        list_doc = statement_pool._get_document_domain(cr, uid, date, account,
                                                       context)
        return list_doc

    def _function_document_id_see(self, cr, uid, ids, name, args,
                                     context=None):
        document_pool = self.pool.get('df.finance.document')
        statement_pool = self.pool.get('account.bank.statement')
        idsEstatement = context['active_ids']
        if not ids:
            return {}
        result = {}
        list_ = []
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            trans_objs = statement_pool.browse(cr, uid, idsEstatement,
                                               context=context)
            for trans_obj in trans_objs:
                list_doc_ids = self._get_document_domain(cr, uid,
                         trans_obj.date_statement, trans_obj.account_select.id)
                if list_doc_ids:
                    result[obj.id] = []
                    for doc_obj in document_pool.browse(cr, uid, list_doc_ids,
                                                        context=context):
                        if doc_obj.nature == 'debit':
                            if doc_obj.state == 'transit':
                                list_.append(doc_obj.id)
            result[obj.id] = list_
        return result

    def _function_document_id_canceled(self, cr, uid, ids, name, args,
                                     context=None):
        document_pool = self.pool.get('df.finance.document')
        statement_pool = self.pool.get('account.bank.statement')
        idsEstatement = context['active_ids']
        if context is None:
            context = {}
        result = {}
        list_ = []
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            statement_objs = statement_pool.browse(cr, uid, idsEstatement,
                                                   context=context)
            if statement_objs:
                for aux in statement_objs:
                    if aux.date_statement and aux.account_select:
                        document_ids = document_pool.search(cr, uid,
                                  [('emission_date', '<=', aux.date_statement),
                                   ('state', '=', 'cancelled')])
                    document_objs = document_pool.browse(cr, uid,
                                                         document_ids, context)
                    for doc_obj in document_objs:
                        if doc_obj.nature == 'debit' and \
                                    doc_obj.company_bank_account_id.id == \
                                                        aux.account_select.id:
                            list_.append(doc_obj.id)
                    result[obj.id] = list_
        return result

    _columns = {
        'document_id_see':
            fields.function(_function_document_id_see, type='one2many',
                    string='Document id see', relation="df.finance.document"),
        'document_id_canceled':
            fields.function(_function_document_id_canceled, type='one2many',
                string='Document id canceled', relation="df.finance.document"),
    }

df_bank_see_document_memory_expenses()

#Se hereda del modelo res.parthet.bank para redefinir
# algunas de sus funciones para lograr su correcto
#funcionamiento en esta solucion.


class df_bank_account(osv.osv):

    '''Nomenclature Bank Account'''
    _name = 'res.partner.bank'
    _inherit = 'res.partner.bank'

    def _function_open_balance(self, cr, uid, ids, name, args,
                                   context=None):
        result = {}
        if ids:
            pool_statement = self.pool.get('account.bank.statement')
            pool_statement_ids = pool_statement.search(cr, uid, [])
            pool_statement_obj = pool_statement.browse(cr, uid,
                                                        pool_statement_ids,
                                                         context=context)
            account = self.browse(cr, uid, ids, context=context)[0]
            if len(pool_statement_obj) != 0:
                for statement in pool_statement_obj:
                    if statement.account_select.id == account.id:
                        result[account.id] = True
                    else:
                        result[account.id] = False
        return result

    _columns = {
                 'open_balance_re':
                fields.function(_function_open_balance, type='boolean'),

            }

    def unlink(self, cr, uid, ids, context=None):
        acc_doc = False
        pool_statement = self.pool.get('account.bank.statement')
        pool_statement_ids = pool_statement.search(cr, uid, [])
        pool_statement_obj = pool_statement.browse(cr, uid, pool_statement_ids,
                                            context=context)
        myaccount = self.browse(cr, uid, ids, context=context)[0]

        for statement in pool_statement_obj:
            if statement.account_select.id == myaccount.id:
                acc_doc = True
                break

        if acc_doc:
            raise osv.except_osv("Warning",
                                 "You can not remove this bank account because"
                                  "it is associated with a statement")
        else:
            return super(df_bank_account, self).unlink(cr, uid, ids, context)

df_bank_account()
