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
from tools.translate import _
from datetime import datetime
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_TYPES
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_NATURE
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP

#23/dic/2012 pablo
#29/enero/2013 revisando pep8 vivian
#30/enero/2013 revisando pep8 vivian


class df_bank_conciliation(osv.osv):
#    """This is the basic model of bank conciliation."""
    """
    This is the basic model of bank conciliation.
    name = "df.bank.conciliation"
    description = "Bank Conciliation"
    rec_name = "number_statement"
    This class allows you to define the Bank Conciliation.
    dedits_indebit:type float,
    credits_indebit:type float,
    close_conciliation_period:type boolean,
    account_bank_id:type many2one,
    number_statementtype integer,
    date_emission:type date,
    date_emission_statementtype date,
    initial_bank_balance:type float,
    finish_bank_balance:type float,
    finish_bank_balance_comfirm:type float,
    opening_balance_book:type float,
    ending_balance_book:type float,
    total_debits:type float,
    total_credits:type float,
    expenses_in_transit:type float,
    transit_revenue:type float,
    canceled_expenses:type float,
    revenue_canceled:type float,
    canceled_expenses_confirm:type float,
    revenue_canceled_confirm:type float,
    expenses_cast:type float,
    issued_income:type float,
    finish_book_balance_bank_conciliation:type float,
    finish_book_balance_confirmation_books:type float,
    balance_book_CC:type float,
    difference_confirm_conciliation:type float,
    difference_with_balance_book_CC:type float,
    partner_id:type many2one,
    period_idtype many2one,
    state:type selection,
    get_expenses_in_transit:type function,
    get_transit_revenue:type function,
    get_canceled_expenses:type function,
    get_revenue_canceled:type function,
    get_expenses_cast:type function,
    get_issued_income:type function,
    """
    _name = "df.bank.conciliation"
    _description = "Bank Conciliation"
    _rec_name = "number_statement"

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
            This method is responsible for checking the modules
            that are azap installed and from which pericion makes
            the creation of the transaction and depending on the module
            patecion which the categories are done that show and allow
            select."""
        if context is None:
            context = {}
        res = super(df_bank_conciliation, self).fields_view_get(cr, user,
                                          view_id, view_type, context,
                                          toolbar=toolbar,
                                          submenu=submenu)
        return res

    def _get_expenses_in_transit(self, cr, uid, ids, name=None, args=None,
                                 context=None):
        """ _get_expenses_in_transit.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param user: the current user’s ID for security checks,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            Calculate expenses in transit."""
        res = {}
        if context is None:
            context = {}
        pool_account = self.pool.get('df.see.conciliation')
        for conciliation in self.browse(cr, uid, ids, context=context):
            expenses_in_transit = []
            expenses_in_transit = pool_account.search(cr, uid,
                              [('conciliation_date', '=',
                                conciliation.date_emission),
                               ('type', '=', 'expenses_in_transit')])
            res[conciliation.id] = expenses_in_transit
        return res

    def _get_transit_revenue(self, cr, uid, ids, name=None, args=None,
                             context=None):
        """ _get_transit_revenue.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param user: the current user’s ID for security checks,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            Calculate revenue in transit."""
        res = {}
        if context is None:
            context = {}
        pool_account = self.pool.get('df.see.conciliation')
        for conciliation in self.browse(cr, uid, ids, context=context):
            transit_revenue = []
            transit_revenue = pool_account.search(cr, uid,
                              [('conciliation_date', '=',
                                conciliation.date_emission),
                               ('type', '=', 'transit_revenue')])
            res[conciliation.id] = transit_revenue
        return res

    def _get_canceled_expenses(self, cr, uid, ids, name=None, args=None,
                               context=None):
        """ _get_canceled_expenses.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param user: the current user’s ID for security checks,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            Calculate expenses in canceled."""
        res = {}
        if context is None:
            context = {}
        pool_account = self.pool.get('df.see.conciliation')
        for conciliation in self.browse(cr, uid, ids, context=context):
            canceled_expenses = []
            canceled_expenses = pool_account.search(cr, uid,
                              [('conciliation_date', '=',
                                conciliation.date_emission),
                               ('type', '=', 'canceled_expenses')])
            res[conciliation.id] = canceled_expenses
        return res

    def _get_revenue_canceled(self, cr, uid, ids, name=None, args=None,
                              context=None):
        """ _get_revenue_canceled.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param user: the current user’s ID for security checks,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            Calculate earnings canceled."""
        res = {}
        if context is None:
            context = {}
        pool_account = self.pool.get('df.see.conciliation')
        for conciliation in self.browse(cr, uid, ids, context=context):
            revenue_canceled = []
            revenue_canceled = pool_account.search(cr, uid,
                              [('conciliation_date', '=',
                                conciliation.date_emission),
                               ('type', '=', 'revenue_canceled')])
            res[conciliation.id] = revenue_canceled
        return res

    def _get_expenses_cast(self, cr, uid, ids, name=None, args=None,
                           context=None):
        """ _get_expenses_cast.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param user: the current user’s ID for security checks,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            Calculate the expenses on issued."""
        res = {}
        if context is None:
            context = {}
        pool_account = self.pool.get('df.see.conciliation')
        for conciliation in self.browse(cr, uid, ids, context=context):
            expenses_cast = []
            expenses_cast = pool_account.search(cr, uid,
                              [('conciliation_date', '=',
                                conciliation.date_emission),
                               ('type', '=', 'expenses_cast')])
            res[conciliation.id] = expenses_cast
        return res

    def _get_issued_income(self, cr, uid, ids, name=None, args=None,
                           context=None):
        """ _get_issued_income.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param user: the current user’s ID for security checks,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
            Calculate earnings issued."""
        res = {}
        if context is None:
            context = {}
        pool_account = self.pool.get('df.see.conciliation')
        for conciliation in self.browse(cr, uid, ids, context=context):
            issued_income = []
            issued_income = pool_account.search(cr, uid,
                              [('conciliation_date', '=',
                                conciliation.date_emission),
                               ('type', '=', 'issued_income')])
            res[conciliation.id] = issued_income
        return res

    _columns = {
        'dedits_indebit':
            fields.float('Dedits indebit'),
        'credits_indebit':
            fields.float('Credits indebit'),
        'close_conciliation_period':
            fields.boolean('Close conciliation period'),
        'account_bank_id': fields.many2one('res.partner.bank', 'Bank Account',
                            required=True,
                            help=_("Bank account for bank conciliation.")),
        'number_statement':
            fields.integer('Number of statement'),
        'date_emission':
            fields.date('Date of emission', required=False,
                        help=_("Date of emission of bank conciliation.")),
        'date_emission_statement':
            fields.date('Date of emission Statement', required=False,
                help=_("Date of emission of bank conciliation Statement.")),
        'initial_bank_balance':
            fields.float('Initial bank balance'),
        'finish_bank_balance':
            fields.float('Finish bank balance'),
        'finish_bank_balance_comfirm':
            fields.float('Finish bank balance'),
        'opening_balance_book':
            fields.float('Opening balance books'),
        'ending_balance_book':
            fields.float('Ending balance book'),
        'total_debits':
            fields.float('Total debits'),
        'total_credits':
            fields.float('Total credits'),
        'expenses_in_transit':
            fields.float('Less expenses in transit'),
        'transit_revenue':
            fields.float('More transit revenue'),
        'canceled_expenses':
            fields.float('More canceled expenses'),
        'revenue_canceled':
            fields.float('Less revenue canceled'),
        'canceled_expenses_confirm':
            fields.float('More canceled expenses'),
        'revenue_canceled_confirm':
            fields.float('Less revenue canceled'),
        'expenses_cast':
            fields.float('Less expenses in transit'),
        'issued_income':
            fields.float('More transit revenue'),
        'finish_book_balance_bank_conciliation':
            fields.float('Finish bank balance'),
        'finish_book_balance_confirmation_books':
            fields.float('Finish book balance'),
#        'opening_balance_book':
#            fields.float('Opening balance book'),
        'balance_book_CC':
            fields.float('Account balance accounting book'),
        'difference_confirm_conciliation':
            fields.float('Difference between confirmation and conciliation'),
        'difference_with_balance_book_CC':
            fields.float('Difference between balance bank and Account balance accounting book'),
        'partner_id':
            fields.many2one('res.partner', 'Partner', required=False,
                             store=False),
        'period_id': fields.many2one('account.period', 'Period',
                                     required=True),
        'state': fields.selection([('draft', 'New'),
                                   ('closed', 'Closed')],
                                   'State', required=True, readonly="1",
                                   help="when creating a new state "
                                   "reconciliation will draft and when "
                                   "you save will go into closed"),
        'get_expenses_in_transit':
            fields.function(_get_expenses_in_transit,
                            string='Get expenses in transit', store=False,
                            type='one2many', relation="df.see.conciliation"),
        'get_transit_revenue':
            fields.function(_get_transit_revenue,
                            string='Get transit revenue', store=False,
                            type='one2many', relation="df.see.conciliation"),
        'get_canceled_expenses':
            fields.function(_get_canceled_expenses,
                            string='Get canceled expenses', store=False,
                            type='one2many', relation="df.see.conciliation"),
        'get_revenue_canceled':
            fields.function(_get_revenue_canceled,
                            string='Get revenue canceled', store=False,
                            type='one2many', relation="df.see.conciliation"),
        'get_expenses_cast':
            fields.function(_get_expenses_cast,
                            string='Get expenses cast', store=False,
                            type='one2many', relation="df.see.conciliation"),
        'get_issued_income':
            fields.function(_get_issued_income,
                            string='Get issued income', store=False,
                            type='one2many', relation="df.see.conciliation"),
        }

    _defaults = {
                 'state': 'draft',
                 'partner_id': lambda self, cr, uid,
                                c: self._get_company_partner_id(cr, uid,
                                        'df.bank.conciliation', context=None),
    }

# Devuelve el parner de la comañia
    def _get_company_partner_id(self, cr, uid, object_=False, field=False,
                                 context=None):
        """ _get_company_partner_id.
           @param self: the self object of class Python,
           @param cr: the current row, from the database cursor,
           @param user: the current user’s ID for security checks,
           @param context: context arguments, like lang, time zone
           @return: Returns a id partner of company.
           Check if the object for this company have a default value
        """
        if not context:
            context = {}
        company_id = self.pool.get('res.company')._company_default_get(cr, uid,
                                        'df.bank.conciliation', context=None)
#        args = [
#            ('object_id.model', '=', object_),
#            ('field_id', '=', field),
#        ]

        company_obj = self.pool.get('res.company').browse(cr, uid, company_id,
                                                   context=context)
        return company_obj.partner_id.id

    def create(self, cr, uid, vals, context=None):
        """ This Function save the model.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param vals: dictionary of vals,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            redefining create to do all the calculations for conciliation."""
        if context is None:
            context = {}
        date_emission = vals['date_emission']
        account_bank_id = vals['account_bank_id']
        close_conciliation_period = False
        if 'close_conciliation_period' in vals:
            close_conciliation_period = vals['close_conciliation_period']
        initial_bank_balance = 0
        total_debits = 0
        total_credits = 0
        dedits_indebit = 0
        credits_indebit = 0
#        finish_bank_balance = 0
        finish_bank_balance_comfirm = 0
        opening_balance_book = 0
        number_statement = 0
#        expenses_in_transit = 0
#        transit_revenue = 0
#        expenses_cast = 0
#        issued_income = 0
        canceled_expenses = 0
        revenue_canceled = 0
#        finish_book_balance_bank_conciliation = 0
#        finish_book_balance_confirmation_books = 0
#        difference_confirm_conciliation = 0
        balance_book_CC = 0
#        difference_with_balance_book_CC = 0
        date_after_conciliation = '0001-01-01'
        date_emission_statement = ''

        pool_account = self.pool.get('res.partner.bank')
        pool_statement = self.pool.get('account.bank.statement')
        pool_journal = self.pool.get('account.journal')
        pool_account_cont = self.pool.get('account.account')
        acount = pool_account.browse(cr, uid, account_bank_id, context)

        finish_bank_balance = acount.current_balance_bank

        journal = pool_journal.browse(cr, uid, acount.journal_id.id, context)
        account_cont = pool_account_cont.browse(cr, uid,
                                journal.default_debit_account_id.id, context)
        if(account_cont.id == False):
            raise osv.except_osv(_('Warning'),
                 _("You has to define the debit account for the journal."))
        dict = pool_account_cont._account_account__compute(cr, uid,
                                                        [account_cont.id],
                                                        'balance',
                                                         arg=None,
                                                          context=None,
                                                           query='',
                                                            query_params=())
        if 'balance' in dict:
            opening_balance_book = dict['balance']
            balance_book_CC = dict['balance']

        conciliation_objs = self.browse(cr, uid,
                                        self.search(cr, uid, []), context)
        if conciliation_objs:
            conciliation_aux = conciliation_objs[len(conciliation_objs) - 1]
            date_after_conciliation = conciliation_aux.date_emission

        statement_ids = pool_statement.search(cr, uid,
                              [('date_statement', '<=', date_emission),
                               ('date_statement', '>',
                                date_after_conciliation),
                               ('account_select.id', '=', account_bank_id),
                               ('state', '=', 'confirm')])
        statement_obj = pool_statement.browse(cr, uid, statement_ids, context)
        if (statement_obj):
            initial_bank_balance = acount.open_balance_bank
            finish_bank_balance_comfirm = acount.current_balance_bank
            if close_conciliation_period:
                for statement in statement_obj:
                    pool_statement.write(cr, uid, statement.id,
                                         {'conciliate': True}, context=context)
            else:
                for statement in statement_obj:
                    pool_statement.write(cr, uid, statement.id,
                                        {'conciliate': False}, context=context)

            statemen_aux = statement_obj[len(statement_obj) - 1]
            total_debits = statemen_aux.total_debits
            total_credits = statemen_aux.total_credits
            dedits_indebit = statemen_aux.dedits_indebit
            credits_indebit = statemen_aux.credits_indebit
            date_emission_statement = statemen_aux.date_statement
            finish_bank_balance = statemen_aux.balance_end_bank
            finish_bank_balance_comfirm = statemen_aux.balance_end_bank
            number_statement = statemen_aux.statement_number

        expenses_in_transit = self.function_expenses_in_transit(cr, uid, [1],
                                                     date_emission,
                                                      account_bank_id,
                                                      date_after_conciliation,
                                                           context)
        transit_revenue = self.function_transit_revenue(cr, uid, [1],
                                                     date_emission,
                                                      account_bank_id,
                                                      date_after_conciliation,
                                                       context)
        expenses_cast = expenses_in_transit
        issued_income = transit_revenue

        finish_book_balance_confirmation_books = \
                finish_bank_balance - expenses_cast + issued_income + \
                                            credits_indebit - dedits_indebit
        finish_book_balance_bank_conciliation = \
                opening_balance_book + expenses_in_transit - \
                            transit_revenue - credits_indebit + dedits_indebit
        difference_confirm_conciliation = \
                        finish_book_balance_bank_conciliation - \
                                        finish_book_balance_confirmation_books
        difference_with_balance_book_CC = \
                    balance_book_CC - finish_book_balance_confirmation_books

        if finish_book_balance_bank_conciliation == \
                                        finish_book_balance_confirmation_books:
            if statement_obj:
                statemen_aux = statement_obj[len(statement_obj) - 1]
                pool_statement.write(cr, uid, statemen_aux.id,
                    {'in_transit_income': transit_revenue,
                     'in_transit_expenses': transit_revenue,
                     'ending_balance_book': \
                                        finish_book_balance_bank_conciliation},
                                          context=context)

        vals.update({'initial_bank_balance': initial_bank_balance,
                           'total_debits': total_debits,
                           'total_credits': total_credits,
                           'finish_bank_balance': finish_bank_balance,
                           'finish_bank_balance_comfirm': \
                                                finish_bank_balance_comfirm,
                           'number_statement': number_statement,
                           'opening_balance_book': opening_balance_book,
                           'expenses_in_transit': expenses_in_transit,
                           'transit_revenue': transit_revenue,
                           'expenses_cast': expenses_cast,
                           'issued_income': issued_income,
                           'dedits_indebit': dedits_indebit,
                           'credits_indebit': credits_indebit,
                           'canceled_expenses': canceled_expenses,
                           'date_emission_statement': date_emission_statement,
                           'canceled_expenses_confirm': credits_indebit,
                           'revenue_canceled': revenue_canceled,
                           'revenue_canceled_confirm': dedits_indebit,
                           'finish_book_balance_bank_conciliation': \
                                        finish_book_balance_bank_conciliation,
                           'finish_book_balance_confirmation_books': \
                                        finish_book_balance_confirmation_books,
                           'difference_confirm_conciliation': \
                                            difference_confirm_conciliation,
                           'balance_book_CC': balance_book_CC,
                           'difference_with_balance_book_CC': \
                                            difference_with_balance_book_CC})
        return super(df_bank_conciliation, self).create(cr, uid, vals,
                                                           context=context)

    def write(self, cr, uid, ids, vals, context=None):
        """ This Function write the model.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param vals: dictionary of vals,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            redefining the edit to make all relevant calculations to
            conciliation."""
        if context is None:
            context = {}
        conciliation_objs = self.browse(cr, uid, ids, context)[0]
        if 'close_conciliation_period' in vals:
            if(conciliation_objs.difference_confirm_conciliation):
                if(conciliation_objs.difference_confirm_conciliation != 0):
                    raise osv.except_osv(_('Warning'),
                                         _("not be sawing the bank"
                                           " reconciliation because"
                                           " there are differences"
                                           " between the final books"
                                           " balances ."))
            else:
                if(conciliation_objs.difference_with_balance_book_CC):
                    if(conciliation_objs.difference_with_balance_book_CC != 0):
                        raise osv.except_osv(_('Warning'),
                                             _("not be sawing the"
                                               " bank reconciliation"
                                               " because there are"
                                               " differences between"
                                               " the carrying amounts"
                                               " and the final books"
                                               " account balance"
                                               " accounting."))
        pool_see_conciliation = self.pool.get('df.see.conciliation')
        see_conciliation_ids = pool_see_conciliation.search(cr, uid,
                                            [('conciliation_date', '=',
                                             conciliation_objs.date_emission)])
        pool_see_conciliation.unlink(cr, uid, see_conciliation_ids,
                                     context=context)
        context.update({'write': True})
        value = self.onchange_account_bank_id(cr, uid, ids,
                                          conciliation_objs.account_bank_id.id,
                                          conciliation_objs.date_emission,
                                          context)
        value = value['value']
        if value['finish_book_balance_bank_conciliation'] == \
                            value['finish_book_balance_confirmation_books']:
            pool_statement = self.pool.get('account.bank.statement')
            statement_ids = pool_statement.search(cr, uid,
                              [('statement_number', '<=',
                                 value['number_statement'])])
            statement_obj = pool_statement.browse(cr, uid, statement_ids,
                                                   context)
            if statement_obj:
                pool_statement.write(cr, uid, statement_obj[0].id,
                    {'in_transit_income': value['transit_revenue'],
                     'in_transit_expenses': value['transit_revenue'],
                     'ending_balance_book': \
                            value['finish_book_balance_bank_conciliation']},
                                          context=context)
        vals.update(value)
        return super(df_bank_conciliation, self).write(cr, uid, ids, vals,
                                                       context=context)

    def unlink(self, cr, uid, ids, context=None):
        """ This Function unlink the model.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param vals: dictionary of vals,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            redefining remove to put the statement to which it belongs that
            is not reconciled."""
        if context is None:
            context = {}
        pool_statement = self.pool.get('account.bank.statement')
        date_after_conciliation = '0001/01/01'
        if isinstance(ids, (int, long)):
            ids = [ids]
        for conciliation in ids:
            conciliation_obj = self.browse(cr, uid, conciliation, context)
            conciliations_objs = self.browse(cr, uid,
                                             self.search(cr, uid, []), context)
            for aux in conciliations_objs:
                if aux.id == conciliation_obj.id:
                    break
                else:
                    date_after_conciliation = aux.date_emission
            statement_ids = pool_statement.search(cr, uid,
                                      [('date_statement', '<=',
                                        conciliation_obj.date_emission),
                                       ('date_statement', '>',
                                        date_after_conciliation),
                                       ('account_select.id', '=',
                                        conciliation_obj.account_bank_id.id),
                                       ('state', '=', 'confirm')])
            statement_obj = pool_statement.browse(cr, uid, statement_ids,
                                                  context)
            for statement_aux in statement_obj:
                pool_statement.write(cr, uid, statement_aux.id,
                                     {'conciliate': False}, context=context)
            pool_see_conciliation = self.pool.get('df.see.conciliation')
            see_conciliation_ids = pool_see_conciliation.search(cr, uid,
                                            [('conciliation_date', '=',
                                              conciliation_obj.date_emission)])
            pool_see_conciliation.unlink(cr, uid, see_conciliation_ids,
                                         context=context)

        return super(df_bank_conciliation, self).unlink(cr, uid, ids,
                                                           context)

            # Calcular los egresos en transito para la conciliacion en curso
    def function_expenses_in_transit(self, cr, uid, ids, date, acount_id,
                                     date_after_conciliation,  context=None):
        """ function_expenses_in_transit.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param date: date,
            @param acount_id: acount id,
            @param date_after_conciliation: date after conciliation,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            Calculate in transit expenditures for ongoing conciliation"""
        if context is None:
            context = {}
        document_pool = self.pool.get('df.finance.document')
        result = 0
        if date and acount_id:
            see_conciliation_pool = self.pool.get('df.see.conciliation')
            historic_pool = self.pool.get('df.finance.state.historic')
            if date_after_conciliation == '0001-01-01':
                historic_ids = historic_pool.search(cr, uid,
                                              [('state_date', '<=', date),
                                               ('state_key', '=', 'transit')])
            else:
                historic_ids = historic_pool.search(cr, uid,
                                              [('state_date', '<=', date),
                                               ('state_date', '>',
                                                date_after_conciliation),
                                               ('state_key', '=', 'transit')])
            historic_obj = historic_pool.browse(cr, uid, historic_ids, context)
            list_document_id = []
            for aux in historic_obj:
                list_document_id.append(aux.finance_document_id.id)
            document_objs = document_pool.browse(cr, uid,
                                                 list(set(list_document_id)),
                                                 context)
            for doc_obj in document_objs:
                if date_after_conciliation == '0001-01-01':
                    historic_ids_aux = historic_pool.search(cr, uid,
                                              [('state_date', '<=', date),
                                               ('finance_document_id', '=',
                                                doc_obj.id)])
                else:
                    historic_ids_aux = historic_pool.search(cr, uid,
                                             [('state_date', '<=', date),
                                              ('state_date', '>',
                                               date_after_conciliation),
                                              ('finance_document_id', '=',
                                               doc_obj.id)])
                historic_obj_aux = historic_pool.browse(cr, uid,
                                                    historic_ids_aux, context)
                if historic_obj_aux:
                    if historic_obj_aux[len(historic_obj_aux) - 1].\
                                                        state_key == 'transit':
                        if doc_obj.nature == 'debit' and \
                            doc_obj.company_bank_account_id.id == acount_id:
                            result += doc_obj.equivalent_amount
                            if ids or 'write' in context:
                                data = {
                                        'acronym': doc_obj.acronym,
                                        'code': doc_obj.code,
                                        'lot': doc_obj.lot,
                                        'partner_id': doc_obj.partner_id.id,
                                        'emission_date': doc_obj.emission_date,
                                        'due_date': doc_obj.due_date,
                                        'nature': doc_obj.nature,
                                        'state': doc_obj.state,
                                        'company_bank_account_id': \
                                            doc_obj.company_bank_account_id.id,
                                        'state_date': historic_obj_aux[len(historic_obj_aux) - 1].state_date,
                                        'debits': doc_obj.equivalent_amount,
                                        'conciliation_date': date,
                                        'type': 'expenses_in_transit'
                                    }
                                see_conciliation_pool.create(cr, uid, data,
                                                             context=context)

        return result

    def function_transit_revenue(self, cr, uid, ids, date, acount_id,
                                 date_after_conciliation, context=None):
        """ function_transit_revenue.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param date: date,
            @param acount_id: acount id,
            @param date_after_conciliation: date after conciliation,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            Calculate transit revenues for ongoing conciliation."""
        if context is None:
            context = {}
        document_pool = self.pool.get('df.finance.document')
        result = 0
        if date and acount_id:
            see_conciliation_pool = self.pool.get('df.see.conciliation')
            historic_pool = self.pool.get('df.finance.state.historic')
            if date_after_conciliation == '0001-01-01':
                historic_ids = historic_pool.search(cr, uid,
                                          [('state_date', '<=', date),
                                           ('state_key', '=', 'deposited')])
            else:
                historic_ids = historic_pool.search(cr, uid,
                                          [('state_date', '<=', date),
                                           ('state_date', '>',
                                            date_after_conciliation),
                                           ('state_key', '=', 'deposited')])
            historic_obj = historic_pool.browse(cr, uid, historic_ids, context)
            list_document_id = []
            for aux in historic_obj:
                list_document_id.append(aux.finance_document_id.id)
            document_objs = document_pool.browse(cr, uid,
                                         list(set(list_document_id)), context)
            for doc_obj in document_objs:
                if date_after_conciliation == '0001-01-01':
                    historic_ids_aux = historic_pool.search(cr, uid,
                                          [('state_date', '<=', date),
                                           ('finance_document_id', '=',
                                            doc_obj.id)])
                else:
                    historic_ids_aux = historic_pool.search(cr, uid,
                                          [('state_date', '<=', date),
                                           ('state_date', '>',
                                            date_after_conciliation),
                                           ('finance_document_id', '=',
                                            doc_obj.id)])
                historic_obj_aux = historic_pool.browse(cr, uid,
                                                    historic_ids_aux, context)
                historic_obj_aux = historic_pool.browse(cr, uid,
                                                    historic_ids_aux, context)
                if historic_obj_aux:
                    if historic_obj_aux[len(historic_obj_aux) - 1].\
                                                        state_key == 'transit':
                        if doc_obj.nature == 'credit' and \
                            doc_obj.company_bank_account_id.id == acount_id:
                            result += doc_obj.equivalent_amount
                            if ids or 'write' in context:
                                data = {
                                        'acronym': doc_obj.acronym,
                                        'code': doc_obj.code,
                                        'lot': doc_obj.lot,
                                        'partner_id': doc_obj.partner_id.id,
                                        'emission_date': doc_obj.emission_date,
                                        'due_date': doc_obj.due_date,
                                        'nature': doc_obj.nature,
                                        'state': doc_obj.state,
                                        'company_bank_account_id': \
                                            doc_obj.company_bank_account_id.id,
                                        'state_date': historic_obj_aux[len(historic_obj_aux) - 1].state_date,
                                        'credits': doc_obj.equivalent_amount,
                                        'conciliation_date': date,
                                        'type': 'transit_revenue'
                                    }
                                see_conciliation_pool.create(cr, uid, data,
                                                               context=context)
        return result

    def function_expenses_cast(self, cr, uid, ids, date, acount_id,
                               date_after_conciliation, context=None):
        """ function_expenses_cast.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param date: date,
            @param acount_id: acount id,
            @param date_after_conciliation: date after conciliation,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            Calculate issued for expenditures in the current conciliation."""
        if context is None:
            context = {}
        document_pool = self.pool.get('df.finance.document')
        result = 0
        if date and acount_id:
            see_conciliation_pool = self.pool.get('df.see.conciliation')
            historic_pool = self.pool.get('df.finance.state.historic')
            if date_after_conciliation == '0001-01-01':
                historic_ids = historic_pool.search(cr, uid,
                                          [('state_date', '<', date),
                                           ('state_key', 'in', ['processed'])])
                historic_ids_dev = historic_pool.search(cr, uid,
                                              [('state_date', '<', date),
                                               ('state_key', '=', 'returned')])
            else:
                historic_ids = historic_pool.search(cr, uid,
                                              [('state_date', '<=', date),
                                               ('state_date', '>',
                                                date_after_conciliation),
                                               ('state_key', 'in',
                                                ['processed'])])
                historic_ids_dev = historic_pool.search(cr, uid,
                                              [('state_date', '<=', date),
                                               ('state_date', '>',
                                                date_after_conciliation),
                                               ('state_key', '=', 'returned')])

            historic_obj_dev = historic_pool.browse(cr, uid,
                                                    historic_ids_dev, context)
            historic_obj = historic_pool.browse(cr, uid,
                                                historic_ids, context)
            list_document_id = []
            list_document_id_dev = []
            for aux in historic_obj:
                list_document_id.append(aux.finance_document_id.id)
            for aux1 in historic_obj_dev:
                list_document_id_dev.append(aux1.finance_document_id.id)
            list_document_id_set = list(set(list_document_id))
            document_objs = document_pool.browse(cr, uid,
                                                 list_document_id_set, context)
            document_objs_dev = document_pool.browse(cr, uid,
                                                 list_document_id_dev, context)
            for doc_obj in document_objs:
                if doc_obj.nature == 'debit' and \
                            doc_obj.company_bank_account_id.id == acount_id:
                    result += doc_obj.equivalent_amount
                    if ids or 'write' in context:
                        historic_ids_aux = historic_pool.search(cr, uid,
                                  [('finance_document_id', '=', doc_obj.id)])
                        historic_obj_aux = historic_pool.browse(cr, uid,
                                                    historic_ids_aux, context)
                        data = {
                                        'acronym': doc_obj.acronym,
                                        'code': doc_obj.code,
                                        'lot': doc_obj.lot,
                                        'partner_id': doc_obj.partner_id.id,
                                        'emission_date': doc_obj.emission_date,
                                        'debits': doc_obj.equivalent_amount,
                                        'due_date': doc_obj.due_date,
                                        'nature': doc_obj.nature,
                                        'state': doc_obj.state,
                                        'company_bank_account_id': \
                                            doc_obj.company_bank_account_id.id,
                                        'state_date': historic_obj_aux[len(historic_obj_aux) - 1].state_date,
                                        'conciliation_date': date,
                                        'type': 'expenses_cast'
                                    }
                        see_conciliation_pool.create(cr, uid, data,
                                                               context=context)
            for doc_obj_dev in document_objs_dev:
                if doc_obj_dev.nature == 'debit' and \
                        doc_obj_dev.company_bank_account_id.id == acount_id:
                    result = result + doc_obj_dev.equivalent_amount
                    if ids:
                        historic_ids_aux = historic_pool.search(cr, uid,
                                                  [('finance_document_id', '=',
                                                    doc_obj.id)])
                        historic_obj_aux = historic_pool.browse(cr, uid,
                                                    historic_ids_aux, context)
                        data = {
                                        'acronym': doc_obj_dev.acronym,
                                        'code': doc_obj_dev.code,
                                        'lot': doc_obj_dev.lot,
                                        'partner_id': \
                                                    doc_obj_dev.partner_id.id,
                                        'emission_date': \
                                                    doc_obj_dev.emission_date,
                                        'due_date': doc_obj_dev.due_date,
                                        'nature': doc_obj_dev.nature,
                                        'state': doc_obj_dev.state,
                                        'company_bank_account_id': doc_obj_dev.company_bank_account_id.id,
                                        'state_date': historic_obj_aux[len(historic_obj_aux) - 1].state_date,
                                        'credits': \
                                                doc_obj_dev.equivalent_amount,
                                        'conciliation_date': date,
                                        'type': 'expenses_cast'
                                    }
                        see_conciliation_pool.create(cr, uid, data,
                                                               context=context)
        return result

    def function_issued_income(self, cr, uid, ids, date, acount_id,
                               date_after_conciliation,  context=None):
        """ function_issued_income.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param date: date,
            @param acount_id: acount id,
            @param date_after_conciliation: date after conciliation,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            Calculate earnings issued for ongoing conciliation."""
        if context is None:
            context = {}
        document_pool = self.pool.get('df.finance.document')
        result = 0
        if date and acount_id:
            see_conciliation_pool = self.pool.get('df.see.conciliation')
            historic_pool = self.pool.get('df.finance.state.historic')
            if date_after_conciliation == '0001-01-01':
                historic_ids = historic_pool.search(cr, uid,
                                          [('state_date', '<', date),
                                           ('state_key', 'in', ['processed'])])
                historic_ids_dev = historic_pool.search(cr, uid,
                                          [('state_date', '<', date),
                                           ('state_key', '=', 'returned')])
            else:
                historic_ids = historic_pool.search(cr, uid,
                                          [('state_date', '<=', date),
                                           ('state_date', '>',
                                            date_after_conciliation),
                                           ('state_key', 'in', ['processed'])])
                historic_ids_dev = historic_pool.search(cr, uid,
                                          [('state_date', '<=', date),
                                           ('state_date', '>',
                                            date_after_conciliation),
                                           ('state_key', '=', 'returned')])
            historic_obj_dev = historic_pool.browse(cr, uid,
                                                    historic_ids_dev, context)
            historic_obj = historic_pool.browse(cr, uid,
                                                historic_ids, context)
            list_document_id = []
            list_document_id_dev = []
            for aux in historic_obj:
                list_document_id.append(aux.finance_document_id.id)
            for aux1 in historic_obj_dev:
                list_document_id_dev.append(aux1.finance_document_id.id)
            list_document_id_set = list(set(list_document_id))
            document_objs = document_pool.browse(cr, uid,
                                                 list_document_id_set, context)
            document_objs_dev = document_pool.browse(cr, uid,
                                                 list_document_id_dev, context)
            for doc_obj in document_objs:
                if doc_obj.nature == 'credit' and \
                            doc_obj.company_bank_account_id.id == acount_id:
                    result += doc_obj.equivalent_amount
                    if ids or 'write' in context:
                        historic_ids_aux = historic_pool.search(cr, uid,
                                              [('finance_document_id', '=',
                                                doc_obj.id)])
                        historic_obj_aux = historic_pool.browse(cr, uid,
                                                    historic_ids_aux, context)
                        data = {
                                        'acronym': doc_obj.acronym,
                                        'code': doc_obj.code,
                                        'lot': doc_obj.lot,
                                        'partner_id': doc_obj.partner_id.id,
                                        'emission_date': doc_obj.emission_date,
                                        'due_date': doc_obj.due_date,
                                        'nature': doc_obj.nature,
                                        'state': doc_obj.state,
                                        'company_bank_account_id': \
                                            doc_obj.company_bank_account_id.id,
                                        'state_date': historic_obj_aux[len(historic_obj_aux) - 1].state_date,
                                        'credits': doc_obj.equivalent_amount,
                                        'conciliation_date': date,
                                        'type': 'issued_income'
                                    }
                        see_conciliation_pool.create(cr, uid, data,
                                                               context=context)
            for doc_obj_dev in document_objs_dev:
                if doc_obj_dev.nature == 'credit' and \
                        doc_obj_dev.company_bank_account_id.id == acount_id:
                    result = result - doc_obj_dev.equivalent_amount
                    if ids:
                        historic_ids_aux = historic_pool.search(cr, uid,
                                              [('finance_document_id', '=',
                                                doc_obj.id)])
                        historic_obj_aux = historic_pool.browse(cr, uid,
                                                    historic_ids_aux, context)
                        data = {
                                        'acronym': doc_obj_dev.acronym,
                                        'code': doc_obj_dev.code,
                                        'lot': doc_obj_dev.lot,
                                        'partner_id': \
                                                    doc_obj_dev.partner_id.id,
                                        'emission_date': \
                                                    doc_obj_dev.emission_date,
                                        'due_date': doc_obj_dev.due_date,
                                        'nature': doc_obj_dev.nature,
                                        'state': doc_obj_dev.state,
                                        'company_bank_account_id': doc_obj_dev.company_bank_account_id.id,
                                        'state_date': historic_obj_aux[len(historic_obj_aux) - 1].state_date,
                                        'debits': \
                                                doc_obj_dev.equivalent_amount,
                                        'conciliation_date': date,
                                        'type': 'expenses_cast'
                                    }
                        see_conciliation_pool.create(cr, uid, data,
                                                               context=context)
        return result

    def function_canceled_expenses(self, cr, uid, ids, date, acount_id,
                                   date_after_conciliation,  context=None):
        """ function_canceled_expenses.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param date: date,
            @param acount_id: acount id,
            @param date_after_conciliation: date after conciliation,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            Calculate canceled for expenditures in ongoing conciliation."""
        if context is None:
            context = {}
        document_pool = self.pool.get('df.finance.document')
        result = 0
        if date and acount_id:
            see_conciliation_pool = self.pool.get('df.see.conciliation')
            historic_pool = self.pool.get('df.finance.state.historic')
            if date_after_conciliation == '0001-01-01':
                historic_ids = historic_pool.search(cr, uid,
                                     [('state_date', '<', date),
                                      ('state_key', '=', 'cancelled')])
            else:
                historic_ids = historic_pool.search(cr, uid,
                                      [('state_date', '<=', date),
                                       ('state_date', '>',
                                        date_after_conciliation),
                                       ('state_key', '=', 'cancelled')])
            historic_obj = historic_pool.browse(cr, uid,
                                                historic_ids, context)
            list_document_id = []
            for aux in historic_obj:
                list_document_id.append(aux.finance_document_id.id)
            document_objs = document_pool.browse(cr, uid,
                                                 list_document_id, context)
            for doc_obj in document_objs:
                if doc_obj.nature == 'debit' and \
                            doc_obj.company_bank_account_id.id == acount_id:
                    result += doc_obj.equivalent_amount
                    if ids or 'write' in context:
                        historic_ids_aux = historic_pool.search(cr, uid,
                                              [('finance_document_id', '=',
                                                doc_obj.id)])
                        historic_obj_aux = historic_pool.browse(cr, uid,
                                                    historic_ids_aux, context)
                        data = {
                                        'acronym': doc_obj.acronym,
                                        'code': doc_obj.code,
                                        'lot': doc_obj.lot,
                                        'partner_id': doc_obj.partner_id.id,
                                        'emission_date': doc_obj.emission_date,
                                        'due_date': doc_obj.due_date,
                                        'nature': doc_obj.nature,
                                        'state': doc_obj.state,
                                        'company_bank_account_id': \
                                            doc_obj.company_bank_account_id.id,
                                        'state_date': historic_obj_aux[len(historic_obj_aux) - 1].state_date,
                                        'debits': doc_obj.equivalent_amount,
                                        'conciliation_date': date,
                                        'type': 'canceled_expenses'
                                    }
                        see_conciliation_pool.create(cr, uid, data,
                                                               context=context)
        return result

            # Calcular los ingresos en emitidos para la conciliacion en curso
    def function_revenue_canceled(self, cr, uid, ids, date, acount_id,
                                  date_after_conciliation,   context=None):
        """ function_revenue_canceled.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param date: date,
            @param acount_id: acount id,
            @param date_after_conciliation: date after conciliation,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            Calculate earnings issued for ongoing conciliation."""
        if context is None:
            context = {}
        document_pool = self.pool.get('df.finance.document')
        result = 0
        if date and acount_id:
            see_conciliation_pool = self.pool.get('df.see.conciliation')
            historic_pool = self.pool.get('df.finance.state.historic')
            if date_after_conciliation == '0001-01-01':
                historic_ids = historic_pool.search(cr, uid,
                                     [('state_date', '<', date),
                                      ('state_key', '=', 'cancelled')])
            else:
                historic_ids = historic_pool.search(cr, uid,
                              [('state_date', '<=', date),
                               ('state_date', '>', date_after_conciliation),
                               ('state_key', '=', 'cancelled')])
            historic_obj = historic_pool.browse(cr, uid,
                                                historic_ids, context)
            list_document_id = []
            for aux in historic_obj:
                list_document_id.append(aux.finance_document_id.id)
            document_objs = document_pool.browse(cr, uid,
                                                 list_document_id, context)
            for doc_obj in document_objs:
                if doc_obj.nature == 'credit' and \
                            doc_obj.company_bank_account_id.id == acount_id:
                    result += doc_obj.equivalent_amount
                    if ids or 'write' in context:
                        historic_ids_aux = historic_pool.search(cr, uid,
                                              [('finance_document_id', '=',
                                                doc_obj.id)])
                        historic_obj_aux = historic_pool.browse(cr, uid,
                                                    historic_ids_aux, context)
                        data = {
                                        'acronym': doc_obj.acronym,
                                        'code': doc_obj.code,
                                        'lot': doc_obj.lot,
                                        'partner_id': doc_obj.partner_id.id,
                                        'emission_date': doc_obj.emission_date,
                                        'due_date': doc_obj.due_date,
                                        'nature': doc_obj.nature,
                                        'state': doc_obj.state,
                                        'company_bank_account_id': \
                                            doc_obj.company_bank_account_id.id,
                                        'state_date': historic_obj_aux[len(historic_obj_aux) - 1].state_date,
                                        'credits': doc_obj.equivalent_amount,
                                        'conciliation_date': date,
                                        'type': 'revenue_canceled'
                                    }
                        see_conciliation_pool.create(cr, uid, data,
                                                               context=context)
        return result

# Al escojer la fecha se verifica que se pueda crear una conciliacion con esa
#fecha y con el estado de cuenta seleccionado
    def onchange_date_emission(self, cr, uid, ids, date_emission,
                               context=None):
        """ onchange_date_emission.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param date_emission: date emission,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            When choosing the date is verified you can create a\
             conciliation with that date and the state selected\
              account."""
        if context is None:
            context = {}
        pool_statement = self.pool.get('account.bank.statement')
        statement_obj = pool_statement.browse(cr, uid,
                                  pool_statement.search(cr, uid, []), context)
        if statement_obj == []:
            warning = {
                   'title': _('Error'),
                   'message': _("before create this bank conciliation you "
                                "most first create a bank statement.")}
            return {'value': {'date_emission': False}, 'warning': warning}
        elif statement_obj != []:
            if statement_obj[0].state != 'confirm':
                warning = {
                       'title': _('Error'),
                       'message': _("before create this bank conciliation "
                                "you most first confirm a bank statement.")}
                return {'value': {'date_emission': False},
                        'warning': warning}
        return{}

    def onchange_close_conciliation_period(self, cr, uid, ids,
                                           difference_confirm_conciliation,
                                           difference_with_balance_book_CC,
                                           context=None):
        return{}

# Al escojer la cuenta bancaria se hacen todos los calculos correspondientes a
#la conciliacion en curso y se llenan todos los campos implicados
    def onchange_account_bank_id(self, cr, uid, ids, account_bank_id,
                                 date_emission, context=None):
        """ onchange_account_bank_id.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param date_emission: date emission,
            @param account_bank_id: account bank id,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
            When choosing the bank account all calculations relating\
             to the ongoing conciliation become involved and all the\
              fields are filled."""
        if context is None:
            context = {}
        initial_bank_balance = 0
        total_debits = 0
        total_credits = 0
        dedits_indebit = 0
        credits_indebit = 0
#        finish_bank_balance = 0
        finish_bank_balance_comfirm = 0
        opening_balance_book = 0
        number_statement = 0
#        expenses_in_transit = 0
#        transit_revenue = 0
#        expenses_cast = 0
#        issued_income = 0
        canceled_expenses = 0
        revenue_canceled = 0
#        finish_book_balance_bank_conciliation = 0
#        finish_book_balance_confirmation_books = 0
#        difference_confirm_conciliation = 0
        balance_book_CC = 0
#        difference_with_balance_book_CC = 0
        date_after_conciliation = '0001-01-01'
        date_emission_statement = ''
        pool_account = self.pool.get('res.partner.bank')
        pool_statement = self.pool.get('account.bank.statement')
        pool_journal = self.pool.get('account.journal')
        pool_account_cont = self.pool.get('account.account')
        acount = pool_account.browse(cr, uid, account_bank_id, context)
        finish_bank_balance = acount.current_balance_bank
        journal = pool_journal.browse(cr, uid, acount.journal_id.id, context)
        account_cont = pool_account_cont.browse(cr, uid,
                                journal.default_debit_account_id.id, context)
        conciliations = self.browse(cr, uid, self.search(cr, uid, []), context)
        if(conciliations):
            if(date_emission < conciliations[len(conciliations) - 1].\
                                                                date_emission\
                                and account_bank_id == \
                        conciliations[len(conciliations) - 1].account_bank_id.id):
                warning = {
                          'title': _('Error'),
                          'message': _("The date of the bank"
                                       " reconciliation must be"
                                       " greater than the date of"
                                       " the last bank reconciliation"
                                       " performed.")}
                return {'warning': warning, 'value': {'account_bank_id': False}}
            else:
                for conciliationaux in conciliations:
                    if conciliationaux.date_emission == date_emission and \
                    account_bank_id == conciliationaux.account_bank_id.id:
                        warning = {
                          'title': _('Error'),
                          'message': _("already a conciliation on this date and this account bank.")}
                        return {'warning': warning,
                                'value': {'account_bank_id': False}}
        dict_ = {}
        if(account_cont.id == False):
            raise osv.except_osv(_('Warning'),
                     _("You has to define the debit account for the journal."))
        dict_ = pool_account_cont._account_account__compute(cr, uid,
                                                        [account_cont.id],
                                                        'balance',
                                                         arg=None,
                                                          context=None,
                                                           query='',
                                                            query_params=())
        if 'balance' in dict_:
            opening_balance_book = dict_['balance']
            balance_book_CC = dict_['balance']
        conciliation_objs = self.browse(cr, uid,
                                        self.search(cr, uid, []), context)
        if conciliation_objs:
            conciliation_aux = conciliation_objs[len(conciliation_objs) - 1]
            date_after_conciliation = conciliation_aux.date_emission

        statement_ids = pool_statement.search(cr, uid,
                                  [('date_statement', '<=', date_emission),
                                   ('date_statement', '>',
                                    date_after_conciliation),
                                   ('account_select.id', '=', account_bank_id),
                                   ('state', '=', 'confirm')])
        statement_obj = pool_statement.browse(cr, uid, statement_ids, context)
        if (statement_obj):
            initial_bank_balance = acount.open_balance_bank
            finish_bank_balance_comfirm = acount.current_balance_bank
            statemen_aux = statement_obj[len(statement_obj) - 1]
            total_debits = statemen_aux.total_debits
            total_credits = statemen_aux.total_credits
            dedits_indebit = statemen_aux.dedits_indebit
            credits_indebit = statemen_aux.credits_indebit
            date_emission_statement = statemen_aux.date_statement
            finish_bank_balance = statemen_aux.balance_end_bank
            finish_bank_balance_comfirm = statemen_aux.balance_end_bank
            number_statement = statemen_aux.statement_number
        expenses_in_transit = self.function_expenses_in_transit(cr, uid, [],
                                                     date_emission,
                                                      account_bank_id,
                                                      date_after_conciliation,
                                                       context)
        transit_revenue = self.function_transit_revenue(cr, uid, [],
                                                     date_emission,
                                                      account_bank_id,
                                                      date_after_conciliation,
                                                       context)
        expenses_cast = expenses_in_transit
        issued_income = transit_revenue

        finish_book_balance_confirmation_books = \
                    finish_bank_balance - expenses_cast + issued_income + \
                                            credits_indebit - dedits_indebit
        finish_book_balance_bank_conciliation = \
                    opening_balance_book + expenses_in_transit - \
                            transit_revenue - credits_indebit + dedits_indebit
        difference_confirm_conciliation = \
                    finish_book_balance_bank_conciliation - \
                                    finish_book_balance_confirmation_books
        difference_with_balance_book_CC = \
                    balance_book_CC - finish_book_balance_confirmation_books

        return {'value': {'initial_bank_balance': initial_bank_balance,
                           'total_debits': total_debits,
                           'date_emission_statement': date_emission_statement,
                           'total_credits': total_credits,
                           'dedits_indebit': dedits_indebit,
                           'credits_indebit': credits_indebit,
                           'finish_bank_balance': finish_bank_balance,
                           'finish_bank_balance_comfirm': \
                                                finish_bank_balance_comfirm,
                           'number_statement': number_statement,
                           'opening_balance_book': opening_balance_book,
                           'expenses_in_transit': expenses_in_transit,
                           'transit_revenue': transit_revenue,
                           'expenses_cast': expenses_cast,
                           'issued_income': issued_income,
                           'canceled_expenses': canceled_expenses,
                           'canceled_expenses_confirm': credits_indebit,
                           'revenue_canceled': revenue_canceled,
                           'revenue_canceled_confirm': dedits_indebit,
                           'finish_book_balance_bank_conciliation': \
                                        finish_book_balance_bank_conciliation,
                           'finish_book_balance_confirmation_books': \
                                        finish_book_balance_confirmation_books,
                           'difference_confirm_conciliation': \
                                            difference_confirm_conciliation,
                           'balance_book_CC': balance_book_CC,
                           'difference_with_balance_book_CC': \
                                            difference_with_balance_book_CC}}

    def see_expenses_in_transit(self, cr, uid, ids, context=None):
        """ see_expenses_in_transit.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param context: context arguments, like lang, time zone
            @return: value.
           Current transition in Wizar expenditures in transit."""
        if context is None:
            context = {}
        value = {
                'name': _("Expenses in transit"),
                'view_mode': 'tree',
                'view_type': 'form',
                'res_model': 'df.see.conciliation',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'domain': "[('conciliation_date','=','"+str(context['date'])+"'),('type','=','expenses_in_transit'),('nature','=','debit')]",
                'target': 'new',
            }
        return value

#Muesta en un wizar los egresos en cancelados
    def see_canceled_expenses(self, cr, uid, ids, context=None):
        """ see_canceled_expenses.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param context: context arguments, like lang, time zone
            @return: value.
           Current transition in expenditures in Wizar canceled."""
        if context is None:
            context = {}
        value = {
                'name': _("Canceled expenses"),
                'view_mode': 'tree',
                'view_type': 'form',
                'res_model': 'df.see.conciliation',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'domain': "[('conciliation_date','=','"+str(context['date'])+"'),('type','=','canceled_expenses'),('nature','=','debit')]",
                'target': 'new',
            }
        return value

    def see_transit_revenue(self, cr, uid, ids, context=None):
        """ see_transit_revenue.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param context: context arguments, like lang, time zone
            @return: value.
           Current transition in revenue in transit Wizar."""
        if context is None:
            context = {}
        value = {
                'name': _("Transit revenue"),
                'view_mode': 'tree',
                'view_type': 'form',
                'res_model': 'df.see.conciliation',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'domain': "[('conciliation_date','=','"+str(context['date'])+"'),('type','=','transit_revenue'),('nature','=','credit')]",
                'target': 'new',
            }
        return value

    #Muesta en un wizar los ingresos en cancelados
    def see_revenue_canceled(self, cr, uid, ids, context=None):
        """ see_revenue_canceled.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param context: context arguments, like lang, time zone
            @return: value.
           Current transition in income Wizar canceled."""
        if context is None:
            context = {}
        value = {
                'name': _("Revenue canceled"),
                'view_mode': 'tree',
                'view_type': 'form',
                'res_model': 'df.see.conciliation',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'domain': "[('conciliation_date','=','"+str(context['date'])+"'),('type','=','revenue_canceled'),('nature','=','credit')]",
                'target': 'new',
            }
        return value

#Muesta en un wizar los egresos emitidos
    def see_expenses_cast(self, cr, uid, ids, context=None):
        """ see_expenses_cast.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param context: context arguments, like lang, time zone
            @return: value.
           Current transition in expenditures issued Wizar."""
        if context is None:
            context = {}
        value = {
                'name': _("Expenses cast"),
                'view_mode': 'tree',
                'view_type': 'form',
                'res_model': 'df.see.conciliation',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'domain': "[('conciliation_date','=','"+str(context['date'])+"'),('type','=','expenses_cast'),('nature','=','debit')]",
                'target': 'new',
            }
        return value

    def see_issued_income(self, cr, uid, ids, context=None):
        """ see_issued_income.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param context: context arguments, like lang, time zone
            @return: value.
           Current transition to a revenue issued Wizar."""
        if context is None:
            context = {}
        value = {
                'name': _("Issued income"),
                'view_mode': 'tree',
                'view_type': 'form',
                'res_model': 'df.see.conciliation',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'domain': "[('conciliation_date','=','"+str(context['date'])+"'),('type','=','issued_income'),('nature','=','credit')]",
                'target': 'new',
            }
        return value

    def function_see_credits_indebit(self, cr, uid, ids, context=None):
        """ function_see_credits_indebit.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param context: context arguments, like lang, time zone
            @return: value.
           Calculates and displays undue credit."""
#        objs = self.browse(cr, uid, ids, context=context)
        if context is None:
            context = {}
        value = {
                'name': _("Credits indebit"),
                'view_mode': 'tree',
                'view_type': 'form',
                'res_model': 'df.finance.document',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'domain': "[('type','=','adjustment'),('nature','=','debit'),('emission_date','=','"+str(context['date'])+"')]",
                'target': 'new',
            }
        return value

    def function_see_dedits_indebit(self, cr, uid, ids, context=None):
        """ function_see_dedits_indebit.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param context: context arguments, like lang, time zone
            @return: value.
           Calculates and displays improper debits."""
#        objs = self.browse(cr, uid, ids, context=context)
        if context is None:
            context = {}
        value = {
                'name': _("Dedits indebit"),
                'view_mode': 'tree',
                'view_type': 'form',
                'res_model': 'df.finance.document',
                'view_id': False,
                'type': 'ir.actions.act_window',
                'domain': "[('type','=','adjustment'),('nature','=','credit'),('emission_date','=','"+str(context['date'])+"')]",
                'target': 'new',
            }
        return value

    def reconcile(self, cr, uid, ids, context=None):
        """ reconcile.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: objet id,
            @param context: context arguments, like lang, time zone
            @return: value.
           Recalculate the conciliation."""
        if context is None:
            context = {}
        value = self.onchange_account_bank_id(cr, uid, ids,
                                              context['account_id'],
                                              context['date'], context)
        value = value['value']
        return value

df_bank_conciliation()


class df_see_conciliation(osv.osv):
    """This is the basic model of df.see.conciliation. """
    _name = "df.see.conciliation"
    _description = "See Conciliation"
    _rec_name = "code"

    _columns = {
        'code':
            fields.char('Code', size=64, help="Code of document"),
        'lot':
            fields.char('Lot', size=64, help="Lot of the document"),
        'acronym':
            fields.char('Acronym', size=64, help="Acronym of the document"),
        'type':
            fields.char('Type', size=64, help="Type"),
        'partner_id':
            fields.many2one('res.partner', 'Partner',
                                    help="Partner of the company"),
        'emission_date':
            fields.date('Emission date', required=True,
                                help="Emission date of document"),
        'conciliation_date':
            fields.date('Conciliation date', required=True,
                                help="Conciliation date"),
        'due_date':
            fields.date('Due date', help="Due date of document"),
        'nature':
            fields.char('Nature', size=64, help="Nature of the document"),
        'state':
            fields.char('State', size=64, help="State of the document"),
        'state_date':
            fields.date('State date', help="State date of document"),
        'debits':
            fields.float('Debits'),
        'credits':
            fields.float('Credits'),
        'company_bank_account_id':
            fields.many2one('res.partner.bank',
                            'Company Bank account',
                            help="My company bank account"),
        }
df_see_conciliation()


class account_period_close(osv.osv):
    _name = "account.period"
    _inherit = 'account.period'

    def check_close_module(self, cr, uid, subsystems={}, context=None):
        if context is None:
            context = {}
        pool_conciliation = self.pool.get('df.bank.conciliation')
        conciliation_objs = pool_conciliation.browse(cr,
                                                  uid,
                                                  pool_conciliation.search(cr,
                                                                   uid, []),
                                                     context)
        aux = conciliation_objs[len(conciliation_objs) - 1]
        if aux.close_conciliation_period:
            subsystems[_('Bank')] = [True, ""]
        elif aux.difference_confirm_conciliation != 0:
            subsystems[_('Bank')] = [False, "not be sawing the bank"
                                            " reconciliation because"
                                            " there are differences"
                                            " between the final books"
                                            " balances."]
        elif aux.difference_with_balance_book_CC != 0:
            subsystems[_('Bank')] = [False, "not be sawing the"
                                            " bank reconciliation"
                                            " because there are"
                                            " differences between"
                                            " the carrying amounts"
                                            " and the final books"
                                            " account balance"
                                            " accounting."]
        elif aux.difference_with_balance_book_CC == 0 and \
                                    aux.difference_confirm_conciliation != 0:
            subsystems[_('Bank')] = [False, "todos los saldos coinciden pero"
                                     " aun no se ha realizado la conciliacion"
                                     " de cierre."]
        return super(account_period_close, self).\
            check_close_module(cr, uid, subsystems, context=context)

account_period_close()
