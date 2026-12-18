# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Business Applications
#    Copyright (c) 2011 OpenERP S.A. <http://openerp.com>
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

from datetime import datetime
from dateutil.relativedelta import relativedelta
from lxml import etree
from openerp.addons.df_finance.df_amount_to_text_en import *
from openerp.addons.df_finance.df_amount_to_text_es import *
from osv import fields, osv, orm
from threading import Semaphore
from tools import amount_to_text_en
from tools.amount_to_text import *
from tools.translate import _
import decimal_precision as dp

add_amount_to_text_function('es', amount_to_text_es)
amount_to_text_en._translate_funcs.update({'es': amount_to_text_es})
add_amount_to_text_function('en', amount_to_text_enx)
amount_to_text_en._translate_funcs.update({'en': amount_to_text_enx})

sync_lines_mutex = Semaphore()


class df_treasury_term(osv.osv):
    _name = 'df.treasury.term'
    _description = 'Term'
    _rec_name = 'number_days'


    _columns = {
            # Shipment that contains the term
            'shipment_id': fields.many2one('df.treasury.shipment', 'Shipment',
                                           ondelete='cascade'),
            # Percent to pay of the shipment's amount 
            'payment_percent': fields.float('Percent to pay'),
            # Number of days of duration of a term
            'number_days': fields.integer('Number of days', size=64),
            # Date of the term
            'term_date': fields.date('Term date'),
            # Debt of the term
            'debt': fields.float('Debt',
                                 digits_compute=dp.get_precision('Account')),
            # Principal amount
            'amount': fields.float('Principal',
                                   digits_compute=dp.get_precision('Account')),
             # Interest of the term
            'interest_amount': fields.float('Interest amount',
                                digits_compute=dp.get_precision('Account')),
            # Sum of the principal and interest amount of the term
            'total_amount': fields.float('Total amount',
                                digits_compute=dp.get_precision('Account')),
            # Credit letter that will pay the term
            'credit_letter_id': fields.many2one('df.treasury.credit.letter',
                                                'Letter of credit'),
    }

df_treasury_term()


class df_treasury_shipment(osv.osv):
    _name = 'df.treasury.shipment'
    _description = 'Shipment'
    _rec_name = 'bl'

    def _compute(self, cr, uid, ids, name, arg, context=None):
        """
        This function calculates shipment's interest amount and total amount
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of shipment’s IDs
        @param name: Names of fields.
        @param arg: User defined arguments
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values.
        """
        res = {}
        # For each shipment
        for shipment in self.browse(cr, uid, ids, context=context):
            # Shipment's interest is computed as sum of associated
            # term's interest
            interest_amount = sum(term.interest_amount
                                  for term in shipment.terms_ids)
            total_amount = shipment.amount + interest_amount
            res[shipment.id] = {
                                'interest_amount': interest_amount,
                                'total_amount': total_amount}
        return res

    _columns = {
            # Credit letter which the shipment corresponds to
            'credit_letter_id': fields.many2one('df.treasury.credit.letter',
                                       'Letter of credit', ondelete='cascade'),
            # Identification of the shipment
            'bl': fields.char('Bill of lading', size=64),
            # Shipment date
            'bl_date': fields.date('Bill of lading date', readonly=True),
            # Principal amount
            'amount': fields.float('Principal amount',  readonly=True,
                                   digits_compute=dp.get_precision('Account')),
            # Sum of the interest amount of all terms of shipment
            'interest_amount': fields.function(_compute,
                                    digits_compute=dp.get_precision('Account'),
                                    method=True, type='float',
                                    string='Interest amount', store=True,
                                    multi='amounts'),
            # Sum of the interest amount of all terms and amount of shipment
            'total_amount': fields.function(_compute,
                                    digits_compute=dp.get_precision('Account'),
                                    method=True, type='float',
                                    string='Total amount', store=True,
                                    multi='amounts'),
            # List of terms of the shipment
            'terms_ids': fields.one2many('df.treasury.term', 'shipment_id',
                                        'Terms',  readonly=True),
    }

    def name_get(self, cr, uid, ids, context=None):
        """
        Returns the preferred display value (text representation) for the
        records with the given `ids`. By default this will be the value of
        the `name` column, unless the model implements a custom behavior.
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of shipment’s IDs
        @param context: A standard dictionary for contextual values
        @return: List of pairs (id,text_repr) for all records with the
        given `ids`
        """
        var = []
        if ids:
            # For all shipments object
            for sp_obj in self.browse(cr, uid, ids):
                show_shipment = True
                # For all terms of shipment
                for term in sp_obj.terms_ids:
                    # If the state of term is Processed
                    if term.credit_letter_id.state == 'processed':
                        show_shipment = False
                if show_shipment:
                    # Add the tuple (id, bl of credit letter)
                    var.append((sp_obj.id, sp_obj.bl))
        return var

df_treasury_shipment()


class df_treasury_credit_letter(osv.osv):
    _name = 'df.treasury.credit.letter'
    _description = 'Credit letter'

    _inherits = {'df.finance.document': "document_id"}

    def _status_bar(self, cr, user, context=None):
        """
        This function define the states for credit letter that will be visible
        in the status bar
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param user: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values.
        """
        if context is None:
            context = {}
        res = [
                ('draft', _('Draft')),
                ('pend_signature', _('Pending of Signature')),
                ('pending', _('Pending')),
                ('processed', _('Processed')),
                ('returned', _('Returned')),
                ]
        pool_module = self.pool.get('ir.module.module')
        module = 'df_bank'
        module_ids = pool_module.search(cr, user, [('name', '=', module),
                                               ('state', 'in', ['installed'])])
        # If the df_bank module is installed
        if module_ids:
            # Add the Bank Statement state
            res.insert(3, ('bank_statement', _('From Bank')))
        return res

    def _readonly_delete_schedule_button_form(self, cr, uid, ids, field, arg,
                                              context=None):
        """
        This function disables the button to eliminate
        the credit letter's calendar
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param name: Names of fields.
        @param arg: User defined arguments
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values.
        """
        res = {}
        result = False
        credit_letters = self.browse(cr, uid, ids)
        for credit_letter in credit_letters:
            # If the credit letter is a term
            if not credit_letter.credit_letter_ids:
                # Disable the button
                result = True
            if credit_letter.state != 'draft' and \
               credit_letter.state != 'pend_signature':
                # Disable the button
                result = True
            for child_credit_letter in credit_letter.credit_letter_ids:
                # If the credit letter has at least one term in processed state
                if child_credit_letter.state == 'processed':
                    # Disable the button
                    result = True
                    break
            res[credit_letter.id] = result

        return res

    def _readonly_payment_schedule_button_form(self, cr, uid, ids, field, arg,
                                               context=None):
        """
        This function disables the button to generate
        the credit letter's calendar
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param name: Names of fields.
        @param arg: User defined arguments
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values.
        """
        res = {}
        result = False
        credit_letters = self.browse(cr, uid, ids)
        for credit_letter in credit_letters:
            result = True
            #If the credit letter has terms
            if credit_letter.credit_letter_ids:
                # Disable the button
                result = False
            res[credit_letter.id] = result
        return res

    def _hidden_button_form(self, cr, uid, ids, field, arg, context=None):
        """
        This function showing or hiding the buttons to change
        the credit letter's state
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param field: Names of fields.
        @param arg: User defined arguments
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values.
        """
        res = {}
        result = {}
        pool_module = self.pool.get('ir.module.module')
        module = 'df_bank'
        module_ids = pool_module.search(cr, uid, [('name', '=', module),
                                               ('state', 'in', ['installed'])])
        # Hide all buttons
        states = {'hidden_btn_pend_signature': True,
                  'hidden_btn_pending': True, 'hidden_btn_processed': True,
                  'hidden_btn_returned': True}
        # Get credit letter objects
        cl_objs = self.browse(cr, uid, ids)
        # For each credit letter object
        for c_l_obj in cl_objs:
            state_from = c_l_obj.state
            result = states.copy()
            # If the credit letter is a term
            if not c_l_obj.credit_letter_ids:
                # If the df_bank module is not installed
                if not module_ids:
                    if state_from == 'processed':
                        # Show the Returned button
                        result['hidden_btn_returned'] = False
                    elif state_from == 'returned':
                        # Show the Processed button
                        result['hidden_btn_processed'] = False
                    elif state_from == 'pending':
                        # Show the Processed button
                        result['hidden_btn_processed'] = False
            # If the credit letter has terms
            else:
                if state_from in ['pend_signature', 'pending']:
                    # Retrieve the list of children's IDs of credit letter 
                    # in Pending state and that they have distributed lines
                    list_pend_sig = self._get_terms_in_pend_signature_dist(cr,
                                    uid, c_l_obj.id, 'pend_signature', context)
                    # If the list has at least one item
                    if len(list_pend_sig) > 0:
                        # Show the Pending button
                        result['hidden_btn_pending'] = False
                elif state_from in ['draft']:
                    # Show the Pending of Signature button
                    result['hidden_btn_pend_signature'] = False
            res[c_l_obj.id] = result
        return res

    def _get_company_bank_accounts(self, cr, uid, company_id, context=None):
        """
        This function returns the bank accounts of a company
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param company_id: Company ID
        @param context: A standard dictionary for contextual values
        @return: List of bank account's IDs
        """
        if context is None:
            context = {}
        # Get company object
        company = self.pool.get('res.company').browse(cr, uid, company_id,
                                                      context=context)
        # Get bank accounts of company
        comp_bank_account_ids = self.pool.get('res.partner.bank').search(cr,
                             uid, [('partner_id', '=', company.partner_id.id)],
                             context=context)
        return comp_bank_account_ids

    def _get_categories(self, cr, uid, type_categ, nature, context=None):
        """
        This function returns categories belonging to a type and nature
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param type_categ: Finance document type ID
        @param nature: Nature
        @param context: A standard dictionary for contextual values
        @return: List of finance document categorys's IDs
        """
        if context is None:
            context = {}
        category_ids = self.pool.get('df.finance.document.category').search(cr,
                                                                           uid,
                  [('type_id.type', '=', type_categ), ('nature', '=', nature)],
                                                               context=context)
        return category_ids

    def onchange_principal(self, cr, uid, ids, total_interest_amount,
                           amount_without_interest, company_bank_account_id,
                           context=None):
        """
        This function executes when the value of the field
        amount_without_interest changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param total_interest_amount: Sum of the interest amounts of all terms
                                      of credit letter
        @param amount_without_interest: Amount of credit letter without
                                        adding up interest amount
        @param company_bank_account_id: Bank account of company ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        cl_amount = amount_without_interest + total_interest_amount
        res = {'total_show_amount': cl_amount}
        if company_bank_account_id:
            lang = ((self.pool.get('res.users').browse(cr, uid, uid,
                          context=context).context_lang).split('_')[0]).strip()
            # Get bank account object
            comp_ba = self.pool.get('res.partner.bank').browse(cr, uid,
                                                       company_bank_account_id)
            # If the bank account has defined a currency
            if comp_ba.currency:
                currency = comp_ba.currency
                # Get total amount of credit letter written in characters 
                cl_letter_amount = amount_to_text(cl_amount, lang,
                                                  currency.symbol)
                res['letter_amount'] = cl_letter_amount
        return {'value': res}

    def onchange_line_ids(self, cr, uid, ids, line_ids, amount_orig,
                          context=None):
        """
        This function executes when the value of the field
        line_ids changes for the terms of credit letter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param line_ids: List of detail line’s IDs
        @param amount_orig: Total amount of term of credit letter
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        res = {}
        result = {}
        amount = 0
        doc_line_pool = self.pool.get('df.finance.document.line')
        warning = {}
        # For all detail lines compute the distributing amount of term
        for line in line_ids:
            # If the detail line is being created(0) or modified(1)
            if line[0] == 0 or line[0] == 1:
                if line[2]:
                    # If the amount in the line is defined
                    if 'amount' in line[2]:
                        # Compute
                        amount += line[2].get('amount')
                    # If exists ID in the line
                    elif line[1]:
                        # Get amount of the detail line
                        amount += doc_line_pool.browse(cr, uid, line[1],
                                                       context=context).amount
            # If the line does not change
            elif line[0] == 4:
                # Get amount of the detail line
                amount += doc_line_pool.browse(cr, uid, line[1],
                                               context=context).amount
        # Add the distributing amount to term
        res['distributing'] = amount
        # For all detail lines verify that the amount be > 0
        for line_id in line_ids:
            # If the detail line is being created(0)
            if line_id[0] == 0:
                if line_id[2]['amount'] <= 0:
                    warning = {'title': _("Error!"),
                              'message': _("The amount of detail lines must be"
                                           " greater than zero.")
                                }
            # If the detail line is being modified(1)
            elif line_id[0] == 1:
                if 'amount' in line_id[2]:
                    if line_id[2]['amount'] <= 0:
                        warning = {'title': _("Error!"),
                              'message': _("The amount of detail lines must be"
                                           " greater than zero.")
                                }
        if warning:
            result['warning'] = warning
        result['value'] = res
        return result

    def onchange_terms(self, cr, uid, ids, credit_letter_ids, context=None):
        """
        This function executes when the value of the field
        credit_letter_ids changes for the credit letter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param line_ids: List of term’s IDs
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        res = {}
        cl_data = {}
        count = 0
        total_distributing = 0
        if ids:
            for cl in credit_letter_ids:
                # Reading data of the term
                cl_data = self.read(cr, uid, cl[1], ['state', 'distributing',
                                                 'total_show_amount'], context)
                # If the term does not change
                if cl[0] == 4:
                    # Compute the distributing amount of credit letter
                    total_distributing += self._get_amount_compute(cr, uid,
                                                                cl[1], context)
                # If the term is being modified(1)
                elif cl[0] == 1:
                    # If the detail lines of term is being created(0)
                    # or modified(1)
                    if 'line_ids' in cl[2]:
                        for line in cl[2].get('line_ids'):
                            if line[0] == 0 or line[0] == 1:
                                # If the amount of detail line is being
                                # modified(1)
                                if 'amount' in line[2]:
                                    # Compute the distributing amount of
                                    # credit letter
                                    total_distributing += line[2]['amount']
                    else:
                        # Compute the distributing amount of credit letter
                        total_distributing += self._get_amount_compute(cr, uid,
                                                                cl[1], context)
                # If the state of term is Pending of signature
                if cl_data['state'] == 'pend_signature':
                    if cl[2]:
                        if cl[2].get('distributing'):
                            cl_data['distributing'] = cl[2].get('distributing')
                    # If distributing amount is equal to total amount of term 
                    if cl_data['distributing'] == cl_data['total_show_amount']:
                        # The term can take the Pending state
                        count += 1
                        break
            if count > 0:
                # Show the button Pending
                res['hidden_btn_pending'] = False
            else:
                # Hide the button Pending
                res['hidden_btn_pending'] = True
            # Add the distributing amount to credit letter
            res['distributing'] = total_distributing
        return {'value': res}

    def _get_category(self, cr, uid, type_categ, nature, context=None):
        """
        This function returns category belonging to a type and nature
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param type_categ: Finance document type ID
        @param nature: Nature
        @param context: A standard dictionary for contextual values
        @return: Category's ID
        """
        if context is None:
            context = {}
        # Get category's ID by type and nature
        cat_ids = self.pool.get('df.finance.document.category').search(cr,
                                                                       uid,
                  [('type_id.type', '=', type_categ), ('nature', '=', nature)],
                                                               context=context)
        return cat_ids

    def _get_partner_by_id(self, cr, uid, partner_id, context=None):
        """
        This function returns partner belonging to ID 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param partner_id: Partner ID
        @param context: A standard dictionary for contextual values
        @return: Partner object
        """
        if context is None:
            context = {}
        # Get partner object
        partner_obj = self.pool.get('res.partner').browse(cr, uid, partner_id,
                                                          context)
        return partner_obj

    def _get_bank_account(self, cr, uid, bank_account_id, context=None):
        """
        This function returns bank account belonging to ID 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param partner_id: Bank account ID
        @param context: A standard dictionary for contextual values
        @return: Bank account object
        """
        if context is None:
            context = {}
        # Get bank account object
        bank_account_obj = self.pool.get('res.partner.bank').browse(cr, uid,
                                              bank_account_id, context=context)
        return bank_account_obj

    def _get_bank_account_ids_by_filter(self, cr, uid, pfilter, context=None):
        """
        This function returns bank accounts belonging to filter 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param pfilter: Filter
        @param context: A standard dictionary for contextual values
        @return: Bank accounts's IDs
        """
        if context is None:
            context = {}
        bank_account_ids = self.pool.get('res.partner.bank').search(cr, uid,
                                                                    pfilter)
        return bank_account_ids

    def _get_company(self, cr, uid, company_id, context=None):
        """
        This function returns company belonging to ID 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param company_id: Company ID
        @param context: A standard dictionary for contextual values
        @return: Company object
        """
        if context is None:
            context = {}
        company_obj = self.pool.get('res.company').browse(cr, uid, company_id,
                                                          context=context)
        return company_obj

    def onchange_company(self, cr, uid, ids, company_id, context=None):
        """
        This function executes when the value of the field company_id changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letters IDs
        @param company_id: Company ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        dic_nat = {}
        term = False
        # If the credit letter is a term
        if 'payment' in context:
            term = True
        if company_id:
            # Get the company object
            comp_obj = self._get_company(cr, uid, company_id, context)
            # Get the partner ID of the company
            partner_company_id = comp_obj.partner_id.id
            # Update the partner ID of the company
            dic_nat['partner_company_id'] = partner_company_id
            # Prepare the filter to obtain bank accounts of company
            cfilter = [('partner_id', '=', partner_company_id),
                       ('close_account', '=', False)]
            # If the company has country
            if comp_obj.country_id:
                # Get the country of company
                dic_nat['company_country'] = comp_obj.country_id.name
            # If the credit letter is not a term
            if term == False:
                # Get the bank accounts of the company
                comp_bank_account_ids = \
                         self._get_bank_account_ids_by_filter(cr, uid, cfilter,
                                                              context)
                if len(comp_bank_account_ids) > 0:
                    # Get the first bank account
                    dic_nat['company_bank_account_id'] = \
                                                       comp_bank_account_ids[0]
                else:
                    # Clear the field
                    dic_nat['company_bank_account_id'] = None
        return {'value': dic_nat}

    def onchange_company_bank_account(self, cr, uid, ids, bank_account_id,
                                      partner_company_id, context=None):
        """
        This function executes when the value of the field
        company_bank_account_id changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param bank_account_id: Company’s bank account ID
        @param partner_company_id: Company’s partner ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        dic_nat = {}
        if context is None:
            context = {}
        term = False
        # If the credit letter is a term
        if 'payment' in context:
            term = True
        # If the credit letter is not a term
        if term == False:
            if bank_account_id:
                # Get the bank account object
                bank_account_obj = self._get_bank_account(cr, uid,
                                              bank_account_id, context)
                if bank_account_obj.partner_id.id != partner_company_id:
                    # Clear the field
                    dic_nat['company_bank_account_id'] = None
        return {'value': dic_nat}

    def onchange_partner(self, cr, uid, ids, partner_id, context=None):
        """
        This function executes when the value of the field partner_id changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param partner_id: Partner ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        dic_p = {}
        term = False
        # If the credit letter is a term
        if 'payment' in context:
            term = True
        # If the credit letter not is a term
        if term == False:
            if partner_id:
                # Prepare the filter to obtain bank accounts of partner
                pfilter = [('partner_id', '=', partner_id),
                           ('close_account', '=', False)]
                # Get the partner object
                partner_obj = self._get_partner_by_id(cr, uid, partner_id,
                                                      context)
                # If the partner is not a supplier
                if partner_obj.supplier == False:
                    # Clear the field
                    dic_p['partner_id'] = None
                # If the partner has country
                if partner_obj.country:
                    # Get the country of partner
                    dic_p['partner_country'] = partner_obj.country.name
                # Get the bank accounts of partner
                bank_account_ids = self._get_bank_account_ids_by_filter(cr,
                                                         uid, pfilter, context)
                if len(bank_account_ids) > 0:
                    # Get the first bank account
                    dic_p['partner_bank_account_id'] = bank_account_ids[0]
                else:
                    # Clear the field
                    dic_p['partner_bank_account_id'] = None
        return {'value': dic_p}

    def onchange_partner_bank_account(self, cr, uid, ids, partner_id,
                                      partner_bank_account_id, context=None):
        """
        This function executes when the value of the field
        partner_bank_account_id changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param partner_bank_account_id: Partner’s bank account ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        dic_p = {}
        if partner_bank_account_id:
            # Get bank account object
            bank_account_obj = self._get_bank_account(cr, uid,
                                              partner_bank_account_id, context)
            if partner_id:
                if bank_account_obj.partner_id.id != partner_id:
                    # Clear the field
                    dic_p['partner_bank_account_id'] = None
            else:
                # Clear the field
                dic_p['partner_bank_account_id'] = None
        return {'value': dic_p}

    def _check_interest_percent(self, cr, uid, ids, context=None):
        """
        This function verifies that the interest percent be bigger than zero
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: True or False
        """
        if context is None:
            context = {}
        if ids:
            # Get credit letter object
            cl_obj = self.browse(cr, uid, ids[0], context=context)
            if cl_obj['interest_percent'] <= 0:
                return False
        return True

    def _check_principal(self, cr, uid, ids, context=None):
        """
        This function verifies that the principal amount be bigger than zero
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: True or False
        """
        if context is None:
            context = {}
        if ids:
            # Get credit letter object
            cl_obj = self.browse(cr, uid, ids[0], context=context)
            if cl_obj['amount_without_interest'] <= 0:
                return False
        return True

    def _total_interest_amount_compute(self, cr, uid, ids, field_name, args,
                                 context=None):
        """
        This function calculates credit letter's interest amount 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param field_name: Names of fields.
        @param arg: User defined arguments
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values.
        """
        res = {}
        for c_letter in self.browse(cr, uid, ids):
            obj_interest_amount = 0.0
            if c_letter.interest_amount:
                obj_interest_amount = c_letter.interest_amount
            # If the credit letter has terms 
            if c_letter.credit_letter_ids:
                # For all terms of credit letter
                for child_credit_letter in c_letter.credit_letter_ids:
                    # Compute interest amount of credit letter
                    obj_interest_amount += child_credit_letter.interest_amount
            res[c_letter.id] = obj_interest_amount
        return res

    def _total_amount_compute(self, cr, uid, ids, field_name, args,
                                 context=None):
        """
        This function calculates credit letter's total amount that result
        from the sum of the amounts of all detail lines of all terms
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param field_name: Names of fields.
        @param arg: User defined arguments
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values.
        """
        res = {}
        for c_letter in self.browse(cr, uid, ids):
            obj_interest_amount = 0.0
            # If the credit letter has interest amount
            if c_letter.interest_amount:
                # Get interest amount of credit letter 
                obj_interest_amount = c_letter.interest_amount
            # If the credit letter has terms
            if c_letter.credit_letter_ids:
                # For all terms of credit letter
                for child_credit_letter in c_letter.credit_letter_ids:
                    # Sum interest_amount of term
                    obj_interest_amount += child_credit_letter.interest_amount
            # Compute total amount of credit letter
            res[c_letter.id] = obj_interest_amount + \
                                               c_letter.amount_without_interest
        return res

    def _distributing_compute(self, cr, uid, ids, field_name, args,
                                 context=None):
        """
        This function calculates the sum of the amounts of detail lines of
        credit letter that have already been assigned
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param field_name: Names of fields.
        @param arg: User defined arguments
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values.
        """
        res = {}
        for c_letter in self.browse(cr, uid, ids):
            total_amount = 0.0
            # If the credit letter has terms
            if c_letter.credit_letter_ids:
                # For all terms of credit letter
                for child_credit_letter in c_letter.credit_letter_ids:
                    # Compute distributing amount of credit letter
                    total_amount += self._get_amount_compute(cr, uid,
                                               child_credit_letter.id, context)
            else:
                # Compute distributing amount of credit letter
                total_amount += self._get_amount_compute(cr, uid, c_letter.id,
                                                         context)
            res[c_letter.id] = total_amount
        return res

    def _get_amount_compute(self, cr, uid, ids, context=None):
        """
        This function calculates the sum of the amounts of all detail lines of
        credit letter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: Total amount (float)
        """
        total_amount = 0.0
        # Get credit letter object
        c_letter = self.browse(cr, uid, ids)
        if c_letter.line_ids:
            # For all lines of credit letter
            for line in c_letter.line_ids:
                # Compute the total amount
                total_amount += line.amount
        return total_amount

    def _payed_amount_compute(self, cr, uid, ids, field_name, args,
                              context=None):
        """
        This function calculates the sum of the amounts of detail lines of
        terms of credit letter that have already been processed by the bank and
        the sum of the amounts of all detail lines of terms of credit letter
        that have not yet been processed by the bank
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param field_name: Names of fields.
        @param arg: User defined arguments
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values.
        """
        res = {}
        for c_letter in self.browse(cr, uid, ids):
            payed_amount = 0
            # If the credit letter has terms
            if c_letter.credit_letter_ids:
                # For all terms of credit letter
                for child_credit_letter in c_letter.credit_letter_ids:
                    # If the state of term is Processed
                    if child_credit_letter.state == "processed":
                        # Compute the payed amount of credit letter
                        payed_amount += child_credit_letter.amount
            res[c_letter.id] = {'payed_amount': payed_amount,
                 'not_payed_amount': c_letter.total_show_amount - payed_amount}
        return res

#    def _check_code_uniq(self, cr, uid, ids, context=None):
#        """
#        This function verifies that the code of the credit letter be unique
#        @param self: The object pointer
#        @param cr: The current row, from the database cursor
#        @param uid: The current user’s ID for security checks
#        @param ids: List of credit letters IDs
#        @param context: A standard dictionary for contextual values
#        @return: True if the code is unique, False otherwise
#        """
#        if context is None:
#            context = {}
#        if ids:
#            # Get the credit letter object
#            cl_obj = self.browse(cr, uid, ids[0], context=context)
#            # Get the credit letters IDs with same code
#            cl_ids = self.search(cr, uid, [('id', '!=', ids[0]),
#                                           ('code', '=', cl_obj.code),
#                                           ('company_id', '=', cl_obj.company_id)],
#                                            context=context)
#            # If the code of the credit letter is not unique
#            if cl_ids:
#                return False
#            # If the code of the credit letter is unique
#            else:
#                return True
#        return True

    _columns = {
                # Indicate the id of the credit letter
                # in the model df.finance.document
                'document_id': fields.many2one('df.finance.document',
                                            required=True, ondelete='cascade'),
                # Define the percent of interest that will be applied
                # to the credit letter
                'interest_percent': fields.float('Interest percent',
                                    digits_compute=dp.get_precision('Account'),
                                    required="True",
                             help="Percent of interest applied by the bank "
                                  "to perform operations on credit letter."),
                # It results from the sum of the interest amounts of
                # all terms of credit letter
                'total_interest_amount':
                    fields.function(_total_interest_amount_compute,
                                    string='Interest amount',
                                    digits_compute=dp.get_precision('Account'),
                                    type='float',
                                         help="Sum of the interest amounts of "
                                              "all terms of credit letter."),
                # It results from the sum of the amounts of
                # all detail lines of all terms of credit letter
                'total_show_amount':
                    fields.function(_total_amount_compute,
                                    string='Total amount',  store=True,
                                    digits_compute=dp.get_precision('Account'),
                                    type='float',
                              help="Sum of the amounts of all detail lines of "
                                   "all terms of credit letter."),
                # This amount is calculated only in the terms of credit letter
                # from the formula: Principal of term * quantity of days of the
                # term * interest percent of credit letter/ (360*100)
                'interest_amount': fields.float('Interest amount',
                                   digits_compute=dp.get_precision('Account'),
                          help="Amount calculated from the interest percent on"
                               " the principal amount of credit letter."),
                # Indicate the amount of credit letter without
                # adding up interest amount
                'amount_without_interest': fields.float('Amount',
                                    digits_compute=dp.get_precision('Account'),
                                    required=True,
                         help="Actual amount of credit letter that does not "
                   "include the amount calculated from the interest percent."),
                # List of shipments IDs of credit letter
                'shipments_ids': fields.one2many('df.treasury.shipment',
                                                 'credit_letter_id',
                                                 'Shipments', required=False),
                # Indicate the parent ID of credit letter in case be a term
                'parent_credit_letter_id': fields.many2one(
                                                'df.treasury.credit.letter',
                                                'Parent Credit Letter'),
                # List of terms IDs of credit letter
                'credit_letter_ids': fields.one2many(
                                                'df.treasury.credit.letter',
                                                'parent_credit_letter_id',
                                                'Terms'),
                # Enable or disable the button to eliminate
                # the credit letter's calendar
                'show_delete_schedule':
                    fields.function(_readonly_delete_schedule_button_form,
                                    type='boolean', store=False,
                                    string="Delete Schedule"),
                # Enable or disable the button to generate
                # the credit letter's calendar
                'show_payment_schedule':
                    fields.function(_readonly_payment_schedule_button_form,
                                    type='boolean', store=False,
                                    string="Payment Schedule"),
                # Indicate the sum of the amounts of terms
                # that have already been processed by the bank
                'payed_amount':
                    fields.function(_payed_amount_compute,
                                    string='Payed amount',
                                    digits_compute=dp.get_precision('Account'),
                                    type='float', multi='show_payed_amount',
                      help="Sum of the amounts of all detail lines of terms "
                           "that have already been processed by the bank."),
                # Indicate the sum of the amounts of terms
                # that have not yet been processed by the bank
                'not_payed_amount':
                    fields.function(_payed_amount_compute,
                                    string='Not payed amount',
                                    digits_compute=dp.get_precision('Account'),
                                    type='float', multi='show_payed_amount',
                      help="Sum of the amounts of all detail lines of terms "
                           "that have not yet been processed by the bank."),
                # Indicate the sum of the amounts of detail lines
                # that have already been assigned
                'distributing':
                    fields.function(_distributing_compute,
                                    string='Distributing',
                                    digits_compute=dp.get_precision('Account'),
                                    type='float',
                               help="Sum of the amounts of detail lines "
                                        "that have already been assigned."),
                # Indicate if the button Processed shows or hide
                'hidden_btn_processed':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hidden button processed', multi="show_btn_form"),
                # Indicate if the button Returned shows or hide
                'hidden_btn_returned':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button returned", multi="show_btn_form"),
                # Indicate if the button Pending shows or hide
                'hidden_btn_pending':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button pending", multi="show_btn_form"),
                # Indicate if the button Pending of Signature shows or hide
                'hidden_btn_pend_signature':
                    fields.function(_hidden_button_form, type='boolean',
                 string="Hidden button pend_signature", multi="show_btn_form"),
                'validate':
                    fields.boolean(string='Validate', invisible=True),
                }

    def _get_type(self, cr, uid, context=None):
        """
        This function assign the category of the credit letter automatically
        when the credit letter creates
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Name of the category of the credit letter
        """
        if context is None:
            context = {}
        type_doc = 0
        if 'type_doc' in context:
            # Get the category of the credit letter from the context
            type_doc = context['type_doc']
        else:
            if 'type' in context and 'nature' in context:
                # Get the category of the credit letter by type and nature
                id_list = self._get_category(cr, uid, context['type'],
                                             context['nature'], context)
                if len(id_list) > 0:
                    type_doc = id_list[0]
        return type_doc

    _defaults = {
         'state': lambda *a: 'draft',
         'show_delete_schedule': lambda *a: True,
         'validate': lambda *a: False,
         'type_id': _get_type,
    }

    _constraints = [
                    (_check_interest_percent,
                     "Error! The interest percent can not be less than "
                     "or equal to zero.",
                    ['interest_percent']),
                    (_check_principal,
                    "Error! The principal can not be less than "
                    "or equal to zero.",
                    ['amount_without_interest']),
#                    (_check_code_uniq,
#                     "Error! The code must be unique.",
#                    ['code']),
    ]

    def _sync_lines_credit_letter(self, cr, uid, ids, context=None):
        """
        This function synchronizes the detail lines of detail of the terms
        with the detail lines of the credit letter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: ----
        """
        if context is None:
            context = {}
        if sync_lines_mutex.acquire(False):
            try:
                if isinstance(ids, (int, long)):
                    ids = [ids]
                for cl_obj in self.browse(cr, uid, ids, context=context):
                    # If the credit letter has terms
                    if cl_obj.credit_letter_ids:
                        # Obtain currently lines of the credit letter
                        current_lines = []
                        if len(cl_obj.line_ids):
                            # For all detail lines of the credit letter
                            for line in cl_obj.line_ids:
                                # If the detail line has analytical account
                                if line.analytic_id:
                                    # Add line to list current_lines
                                    # including analytical account
                                    current_lines.append((line.id,
                                              line.indicator_id.id,
                                            line.analytic_id.id, line.amount))
                                # If the detail line not has analytical account
                                else:
                                    # Add line to list current_lines
                                    # not including analytical account
                                    current_lines.append((line.id,
                                              line.indicator_id.id,
                                            False, line.amount))
                        # Compute term'lines from credit letter
                        cl_lines = {}
                        # If the credit letter has terms
                        if len(cl_obj.credit_letter_ids):
                            # For all terms of the credit letter
                            for cl_child in cl_obj.credit_letter_ids:
                                # If the term has detail lines
                                if len(cl_child.line_ids):
                                    # For all detail lines of the term
                                    for line in cl_child.line_ids:
                                        # If the detail line has 
                                        # analytical account
                                        if line.analytic_id:
                                            # If the combination of the line
                                            # indicator - analytical account
                                            # not exists in dict cl_lines
                                            if not (line.indicator_id.id,
                                                    line.analytic_id.id) in \
                                                    cl_lines.keys():
                                                # Add the combination + amount
                                                cl_lines.setdefault((line.\
                                                              indicator_id.id,
                                                        line.analytic_id.id),
                                                                line.amount)
                                            # If the combination of the line
                                            # indicator - analytical account
                                            # exists in dict cl_lines 
                                            else:
                                                # Compute the amount for
                                                # the combination
                                                cl_lines[(line.\
                                                        indicator_id.id,
                                                        line.analytic_id.id)] \
                                                        += line.amount
                                        # If the detail line not has
                                        # analytical account
                                        else:
                                            # If the indicator of the line
                                            # not exists in dict cl_lines
                                            if not (line.indicator_id.id,
                                                    False) in \
                                                    cl_lines.keys():
                                                # Add the combination + amount
                                                cl_lines.setdefault((line.\
                                                              indicator_id.id,
                                                              False),
                                                              line.amount)
                                            # If the indicator of the line
                                            # exists in dict cl_lines
                                            else:
                                                # Compute the amount for
                                                # the indicator
                                                cl_lines[(line.\
                                                        indicator_id.id,
                                                        False)] += line.amount
                        # Prepare for synchronization
                        lines = []
                        # Remove lines that are not in dict cl_lines
                        lines.extend([(2, line[0]) for line in \
                                      filter(lambda l: not (l[1], l[2]) in \
                                        cl_lines.keys(), current_lines)])
                        # Update lines that are in dict cl_lines
                        lines.extend([(1, line[0],
                                       {'indicator_id': line[1],
                                        'analytic_id': line[2],
                                    'amount': cl_lines[(line[1], line[2])]})
                                    for line in filter(lambda l: (l[1], l[2]) \
                                        in cl_lines.keys(), current_lines)])
                        # Retrieve indicator of each line for compare again
                        line_indicators = \
                                 [(line[1], line[2]) for line in current_lines]
                        # Add term lines that has not been founded in lines
                        lines.extend([(0, 0, {'indicator_id': line[0][0],
                                              'analytic_id': line[0][1],
                                              'amount': line[1]})
                                    for line in filter(lambda l: not l[0] \
                                                        in line_indicators,
                                            cl_lines.iteritems())])
                        # Update detail lines of the credit letter
                        self.write(cr, uid, cl_obj.id, {'line_ids': lines},
                                   context=context)
            finally:
                sync_lines_mutex.release()

    def name_get(self, cr, uid, ids, context=None):
        """
        Returns the preferred display value (text representation) for the
        records with the given `ids`. By default this will be the value of
        the `name` column, unless the model implements a custom behavior.
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: List of pairs (id,text_repr) for all records with the
        given `ids`
        """
        var = []
        if isinstance(ids, (int, long)):
            ids = [ids]
        if ids:
            # For all credit letter object
            for cl_obj in self.browse(cr, uid, ids, context=context):
                # Get the category of the credit letter
                cat = self.pool.get('df.finance.document.category').browse(cr,
                                               uid, cl_obj.type_id.id, context)
                # If the credit letter has code
                if cl_obj.code:
                    # If exist the category of the credit letter
                    if cat:
                        # Add the tuple (id, code - type's category - nature)
                        var.append((cl_obj.id, (cl_obj.code and \
                              (cl_obj.code + ' - ' + cat.type_id.type) or '') +
                                ' - ' + cat.nature))
                # If the credit letter does not have code
                else:
                    # If exist the category of the credit letter
                    if cat:
                        # Add the tuple (id, name's category - type's category
                        # - nature)
                        var.append((cl_obj.id, (cat.name and \
                                (cat.name + ' - ' + cat.type_id.type) or '') +
                                ' - ' + cat.nature))
        return var

    def create(self, cr, uid, vals, context=None):
        """
        Create a new record for the model df.treasury.credit.letter.
        The values for the new record are initialized using the `vals`
        argument, and if necessary the result of `default_get()`.
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param vals: A dictionary of field values for new record
        @param context: A standard dictionary for contextual values
        @return: Id of new credit letter created
        """
        if context is None:
            context = {}
        if 'active_model' in context:
            # If is creating a term of credit letter
            if context['active_model'] == 'df.treasury.schedule.step1':
                # Calling the method create of the super
                # (df.finance.document model)
                return super(df_treasury_credit_letter, self).create(cr, uid,
                                                    vals, context=context)
        # Calling the method create of the super (df.finance.document model)
        id_new = super(df_treasury_credit_letter, self).create(cr, uid, vals,
                                                               context=context)
        # Synchronize detail lines of terms with detail lines of credit letter
        self._sync_lines_credit_letter(cr, uid, id_new, context=context)
        return id_new

    def _check_total_amount(self, cr, uid, ids, distributing, context=None):
        """
        This function verifies that the distributing amount be equal to 
        total amount of the credit letter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param distributing: Distributing amount of credit letter
        @param context: A standard dictionary for contextual values
        @return: True or raise Exception
        """
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        # Get credit letter object
        cl_obj = self.browse(cr, uid, ids[0], context=context)
        # If the credit letter's state is Processed or Returned
        if cl_obj.state in ['processed', 'returned']:
            if cl_obj.total_show_amount > 0:
                # If the distributing amount not be equal to total amount
                if distributing != cl_obj.total_show_amount:
                    # raise Exception
                    raise osv.except_osv(_("Error!"),
                     _("The sum of the amounts of detail lines in the term ") +
                             str(cl_obj.code) + _(" is ") + str(distributing) +
                            _(" and has to be equal than the total amount (") +
                           str(cl_obj.total_show_amount) + _(") of the term."))
        return True

    def write(self, cr, uid, ids, vals, context=None):
        """
        Update records with given ids with the given field values
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letters IDs
        @param vals: A dictionary of field values to update
        @param context: A standard dictionary for contextual values
        @return: True or raise Exception
        """
        if context is None:
            context = {}
        # Calling the method write of the super (df.finance.document model)
        result = super(df_treasury_credit_letter, self).write(cr, uid, ids,
                                                         vals, context=context)
        if 'distributing' in vals:
            # Verifies that the distributing amount be equal to total amount
            self._check_total_amount(cr, uid, ids, vals['distributing'],
                                     context=context)
        # Synchronize detail lines of terms with detail lines of credit letter
        self._sync_lines_credit_letter(cr, uid, ids, context=context)
        return result

    def fields_get(self, cr, uid, fields=None, context=None):
        """
        Return the definition of each field
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param fields: List of fields
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        # Calling the method fields_get of the super
        # (df.finance.document model)
        res = super(df_treasury_credit_letter, self).fields_get(cr, uid,
                                                        fields, context)
        # For the Pending state not editing the following attributes
        article = {'pending': [('readonly', True)]}
        states = {'code': article,
                  'emission_date': article,
                  'due_date': article,
                  'delivery_date': article,
                  'date_of_receipt': article,
                  'lot': article,
                  'type_id': article,
                  'partner_id': article,
                  'partner_bank_account_id': article,
                  'company_bank_account_id': article,
                  'received_by': article,
                  'delivered_by': article,
                }
        for field in res:
                if field in states.keys():
                    for key, value in states[field].items():
                        res[field].setdefault('states', {})
                        res[field]['states'][key] = value
        return res

    def _get_document_life(self, cr, uid, type_name, context=None):
        """
        This function return the number of days that the credit letter is valid
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param type_name: Name of the type of the credit letter
        @param context: A standard dictionary for contextual values
        @return: Life of the credit letter (integer)
        """
        if context is None:
            context = {}
        life_cl = 0
        type_pool = self.pool.get('df.finance.document.type')
        # Get the type ID of the credit letter
        type_cl_id = type_pool.search(cr, uid, [('type', '=', type_name)],
                                      context=context)
        # Get life of the type of the credit letter
        life_type = type_pool.read(cr, uid, type_cl_id, ['life'])
        # If the life is bigger than 0 
        if life_type[0]['life'] > 0:
            # Get the life of the credit letter
            life_cl = life_type['life'] - 1
        return life_cl

    def onchange_cl_due_date(self, cr, uid, ids, emission_date, due_date,
                             context=None):
        """
        This function executes when the value of the field
        due_date changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param emission_date: Emission date of the credit letter
        @param due_date: Due date of the credit letter
        @param context: A standard dictionary for contextual values
        @return: --- or raise Exception
        """
        if emission_date and due_date:
            # If the emission date is bigger to the due date
            if emission_date > due_date:
                # Raise Exception
                raise osv.except_osv(_("Error!"), _("The due date can not be "
                                                  "before the emission date."))
        return

    def onchange_emission_date(self, cr, uid, ids, emission_date,
                               context=None):
        """
        This function executes when the value of the field
        emission_date changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param emission_date: Emission date of the credit letter
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values or raise Exception
        """
        res = {}
        if context is None:
            context = {}
        if emission_date:
            # Set the value of the emission date in the fields date_of_receipt
            # and delivery_date
            res['date_of_receipt'] = emission_date
            res['delivery_date'] = emission_date
            today = datetime.strftime(datetime.today(), '%Y-%m-%d')
            # If the emission date is bigger than the current day
            if emission_date > today:
                # Raise Exception
                raise osv.except_osv(_("Error!"), _("The emission date can not"
                                                  " be after the actual day."))
            # If the emission date is not bigger than the current day
            else:
                if 'type' in context:
                    if context['type']:
                        # Get life of the credit letter
                        life = self._get_document_life(cr, uid,
                                              context['type'], context=context)
                        if emission_date and life:
                            # Add the life of the credit letter to the due date
                            due_date = datetime.strptime(emission_date,
                                                '%Y-%m-%d') + \
                                                relativedelta(days=+life)
                            # Update the value of the due date
                            res['due_date'] = due_date.strftime('%Y-%m-%d')
                return {'value': res}

    def _get_company_country(self, cr, uid, company_id, context=None):
        """
        This function returns ID and name of company's country belonging to
        company ID
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param company_id: Company ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values: country id and country's name
        """
        dic_country = {}
        if context is None:
            context = {}
        if company_id:
            # Get the company object
            company_obj = self.pool.get('res.company').browse(cr, uid,
                                                   company_id, context=context)
            # If the company has country
            if company_obj.country_id:
                # Get the country ID and the country's name
                dic_country = {'country_company_id': company_obj.country_id.id,
                           'country_company_name': company_obj.country_id.name}
        return dic_country

    def _set_readonly_fields(self, cr, uid, doc, context=None):
        """
        This function permits that they not edit a collection of fields
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param doc: XML Document
        @param context: A standard dictionary for contextual values
        @return: XML Document
        """
        # If the credit letter is a term
        if 'payment' in context:
            # Not editing the following attributes
            fields_list = ["//field[@name='company_id']",
                           "//field[@name='company_bank_account_id']",
                           "//field[@name='type_id']",
                           "//field[@name='emission_date']",
                           "//field[@name='partner_id']",
                           "//field[@name='partner_bank_account_id']",
                           "//field[@name='due_date']",
                           "//field[@name='code']",
                           "//field[@name='interest_percent']",
                           "//field[@name='amount_without_interest']",
                           "//field[@name='lot']"]
            doc.attrib['string'] = _("Term - ") + doc.attrib['string']
            for field in fields_list:
                nodes = doc.xpath(field)
                for node in nodes:
                    node.set('readonly', "True")
                    orm.setup_modifiers(node, None, context=context,
                                        in_tree_view=False)
        return doc

    def _get_filters(self, cr, uid, context=None):
        """
        This function returns the domain for the fields: type_id, partner_id,
        company_bank_account_id
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        # Get the user object
        user_obj = self.pool.get('res.users').browse(cr, uid, uid,
                                                     context=context)
        # Prepare the domain for the category of the credit letter
        domain_type = [('type', '=', context.get('type', ' ')),
                       ('nature', '=', context.get('nature', ' '))]
        # Prepare the domain for the partner of the credit letter
        domain_partner = [('id', '<>', user_obj.company_id.partner_id.id),
                          ('supplier', '=', True)]
        # Prepare the domain for the company bank account of the credit letter
        domain_company_bank_account = [('partner_id', '=',
                                           user_obj.company_id.partner_id.id),
                                       ('close_account', '=', False)]
        res = {'domain_type': domain_type, 'domain_partner': domain_partner,
               'domain_company_bank_account': domain_company_bank_account}
        return res

    def _get_obj_filters(self, cr, uid, model, domain, context=None):
        """
        This function returns the domain for the fields: type_id, partner_id,
        company_bank_account_id
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param model: Name of the model
        @param domain: List of tuples to filter the objects
        @param context: A standard dictionary for contextual values
        @return: List of tuples
        """
        obj_tuples = []
        # Pool the model
        obj_pool = self.pool.get(model)
        # Get list of object's IDs by domain
        list_ids = obj_pool.search(cr, uid, domain)
        # Get object's list
        obj_list = obj_pool.browse(cr, uid, list_ids)
        if obj_list:
            # For each object in list
            for obj in obj_list:
                # Add the tuple that returns the name_get method of model
                obj_tuples.extend(obj.name_get(context=context))
        return obj_tuples

    def _get_filters_list(self, cr, uid, context=None):
        """
        This function returns the lists of resulting elements right after
        applying the domain to the fields: type_id, partner_id,
        company_bank_account_id
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        # Get the dictionary of domain for the fields: type_id, partner_id,
        # company_bank_account_id
        result = self._get_filters(cr, uid, context)
        # Get the list of tuples for the field type_id
        type_list = self._get_obj_filters(cr, uid,
                'df.finance.document.category', result['domain_type'], context)
        # Get the list of tuples for the field partner_id
        partner_list = self._get_obj_filters(cr, uid, 'res.partner',
                                             result['domain_partner'], context)
        # Get the list of tuples for the field company_bank_account_id
        company_bank_account_list = self._get_obj_filters(cr, uid,
            'res.partner.bank', result['domain_company_bank_account'], context)
        res = {'type_list': type_list, 'partner_list': partner_list,
               'company_bank_account_list': company_bank_account_list}

        return res

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """
        Get the detailed composition of the requested view like fields, model,
        view architecture
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param user: The current user’s ID for security checks
        @param view_id: ID of the view or None
        @param view_type: ID of the view or None
        @param context: A standard dictionary for contextual values
        @param toolbar: True to include contextual actions
        @param submenu: Deprecated
        @return: Dictionary describing the composition of the requested view
        (including inherited views and extensions)
        """
        # Calling the method fields_view_get of the super
        # (df.finance.document model)
        res = super(df_treasury_credit_letter, self).fields_view_get(cr, user,
                 view_id, view_type, context, toolbar=toolbar, submenu=submenu)

        if view_type == 'form':
            doc = etree.XML(res['arch'])
            # Set readonly fields
            doc = self._set_readonly_fields(cr, user, doc, context)
            res['arch'] = etree.tostring(doc)
        if view_type == 'search':
            # Define the states of the credit letter
            res['fields']['state']['selection'] = self._status_bar(cr, user,
                                                               context=context)
            # Get the lists of resulting elements right after
            # applying the domain to the fields: type_id, partner_id,
            # company_bank_account_id
            result = self._get_filters_list(cr, user, context)

            res['fields']['type_id']['selection'] = result['type_list']
            res['fields']['partner_id']['selection'] = result['partner_list']
            res['fields']['company_bank_account_id']['selection'] = \
                                            result['company_bank_account_list']
        return res

    def _create_status_history(self, cr, uid, ids, state, date,
                               observations, context=None):
        """
        This function create a record in the model 'df.finance.state.historic'
        that indicates that the credit letter has changed its state
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letters IDs
        @param state: New state of the credit letter
        @param date: Date in which the credit letter takes the state
        @param observations: Observations of the change of state
        @param context: A standard dictionary for contextual values
        @return: Id of the new record
        """
        if context is None:
            context = {}
        historic_record = {}
        # Reading data of the user
        login_user = self.pool.get('res.users').read(cr, uid, uid, ['name'])
        # Prepare information to the record
        historic_record['user_name'] = login_user['name']
        historic_record['finance_document_id'] = ids
        historic_record['state_date'] = date
        historic_record['state_key'] = state
        historic_record['observations'] = observations
        obj_state_historic = self.pool.get('df.finance.state.historic')
        return obj_state_historic.create(cr, uid, historic_record)

    def _show_wizard_statement(self, cr, uid, ids, state_to, type_doc,
                               context=None):
        """
        This function show the wizard to change state of the credit letter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letters IDs
        @param state_to: New state of the credit letter
        @param type_doc: Type of document
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        wiz = self.pool.get('df.treasury.statement').browse(cr, uid, ids[0])
        # Open wizard to change state of the credit letter
        wiz_view = wiz.open_wizard_statement(state_to, ids[0],
                                'df.treasury.credit.letter', type_doc, context)
        return wiz_view

    def change_state(self, cr, uid, ids, doc_id, state_to, date, observations,
                     context=None):
        """
        This function update the state of the credit letter and create the new
        record of the status history
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letters IDs
        @param doc_id: Credit letter ID
        @param state_to: New state of the credit letter
        @param date: Date in which the credit letter takes the state
        @param observations: Observations of the change of state
        @param context: A standard dictionary for contextual values
        @return: Id of the new record of the status history
        """
        if context is None:
            context = {}
        status_bar = state_to
        if state_to == 'bank_statement_r':
            status_bar = 'bank_statement'
        # Update the new state of the credit letter
        self.write(cr, uid, ids, {'state': state_to, 'status_bar': status_bar},
                   context=context)
        # Create the new record of the status history
        return self._create_status_history(cr, uid, doc_id, state_to, date,
                                           observations, context=context)

    def _change_childs_credit_letters_state(self, cr, uid, credit_letter,
                                            state_to, context=None):
        """
        This function update the state of the credit letter's terms and creates
        his records of the status history
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param credit_letter: Credit letter object
        @param context: A standard dictionary for contextual values
        @return: {}
        """
        # For each term of the credit letter
        for child_credit_letter in credit_letter.credit_letter_ids:
            date = child_credit_letter.emission_date
            observations = child_credit_letter.description
            doc_id = child_credit_letter.document_id.id
            # Change state of the term
            self.change_state(cr, uid, [child_credit_letter.id], doc_id,
                              state_to, date, observations, context=context)
        return {}

    def credit_letter_change_state(self, cr, uid, ids, state_to, date,
                                   observations, context=None):
        """
        This function update the state of the credit letter and creates
        the accounting entry in the event that requires it
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letters IDs
        @param state_to: New state of the credit letter
        @param date: Date in which the credit letter takes the state
        @param observations: Observations of the change of state
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # Get the credit letter object
        cl_obj = self.browse(cr, uid, ids[0])
        doc_id = cl_obj.document_id.id
        state_from = cl_obj.state
        # Change the state of the credit letter and creates his record
        # of the status history
        state_hist_id = self.change_state(cr, uid, ids, doc_id, state_to,
                                          date, observations, context=context)
        # If the credit letter is a term
        if cl_obj.parent_credit_letter_id:
            # Change state of the parent of the term
            self._change_state_parent(cr, uid, cl_obj.parent_credit_letter_id,
                                      context)

        # Verifies if the transition should register in the accounts
        check = self._check_transitions(cr, uid, state_from, state_to, context)
        # and the credit letter is a term
        if not cl_obj.credit_letter_ids and not check:
            # Creates the accounting entry
            self.df_create_account_move(cr, uid, ids, cl_obj.document_id,
                                        state_from, state_to, doc_id, date,
                                        state_hist_id, context)
        return True

    def _check_transitions(self, cr, uid, state_from, state_to, context=None):
        """
        This function verifies if the transition (state_from --> state_to)
        should not register in the accounts
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param state_from: Current state of the credit letter
        @param state_to: New state of the credit letter
        @param context: A standard dictionary for contextual values
        @return: True or False
        """
        check = False
        # Transitions that they do not register in the accounts
        # Pending of Signature - Pending
        pend_sig_to_pend = (state_from == 'pend_signature' and  \
                                                         state_to == 'pending')
        # Pending - Bank Statement
        pend_to_bank = (state_from == 'pending' and  \
                                                  state_to == 'bank_statement')
        # Bank Statement - Pending
        bank_to_pend = (state_from == 'bank_statement' and  \
                                                  state_to == 'pending')
        # Processed - Bank Statement Returned
        proc_to_bank_r = (state_from == 'processed' and  \
                                                state_to == 'bank_statement_r')
        # Returned - Bank Statement
        ret_to_bank = (state_from == 'returned' and \
                                                  state_to == 'bank_statement')
        if pend_sig_to_pend or pend_to_bank or bank_to_pend or \
           proc_to_bank_r or ret_to_bank:
            check = True
        return check

    def credit_letter_draft(self, cr, uid, ids, context=None):
        """
        This function assigns the Draft state to the credit letter 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For all credit letter object
        for cl_obj in self.browse(cr, uid, ids, context=context):    
            state_from = cl_obj.state
            state_to = 'draft'
            # If the current state of the credit letter is not equal
            # to the new state
            if state_from != state_to:
                date = cl_obj.emission_date
                observations = cl_obj.description
                doc_id = cl_obj.document_id.id
                # Change state of the credit letter
                self.change_state(cr, uid, [cl_obj.id], doc_id, state_to, date,
                                  observations, context=context)
                # Change state of the credit letter's children
                self._change_childs_credit_letters_state(cr, uid, cl_obj,
                                                     state_to, context=context)
        return True

    def credit_letter_pend_signature(self, cr, uid, ids, context=None):
        """
        This function assigns the Pending of Signature state to the
        credit letter 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letters IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For all credit letter object
        for cl_obj in self.browse(cr, uid, ids, context=context):    
            state_from = cl_obj.state
            state_to = 'pend_signature'
            # If the current state of the credit letter is not equal
            # to the new state
            if state_from != state_to:
                date = cl_obj.emission_date
                observations = cl_obj.description
                doc_id = cl_obj.document_id.id
                # Change state of the credit letter
                self.change_state(cr, uid, [cl_obj.id], doc_id, state_to, date,
                                  observations, context=context)
                # Change state of the credit letter's children
                self._change_childs_credit_letters_state(cr, uid, cl_obj,
                                                     state_to, context=context)
        return True

    def credit_letter_pending(self, cr, uid, ids, context=None):
        """
        This function assigns the Pending state to the credit letter 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For all credit letter object
        for cl_obj in self.browse(cr, uid, ids, context=context):    
            state_from = cl_obj.state
            state_to = 'pending'
            date = cl_obj.emission_date
            observations = cl_obj.description
            # If the current state of the credit letter is not equal
            # to the new state
            if state_from != state_to:
                # Update the state of the credit letter and creates
                # the accounting entry in the event that requires it
                self.credit_letter_change_state(cr, uid, [cl_obj.id], state_to,
                                                date, observations, context)
            # If the credit letter has term
            if cl_obj.credit_letter_ids:
                # Get list of IDs of the credit letter's terms in 
                # Pending of Signature state and with detail lines distributed
                list_pend_sig = self._get_terms_in_pend_signature_dist(cr, uid,
                                          cl_obj.id, 'pend_signature', context)
                # Change state of terms
                self.credit_letter_pending(cr, uid, list_pend_sig,
                                           context=context)
        return True

    def credit_letter_processed(self, cr, uid, ids, context=None):
        """
        This function assigns the Processed state to the credit letter 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For all credit letter object
        for cl_obj in self.browse(cr, uid, ids, context=context):
            wiz_view = True
            state_from = cl_obj.state
            state_to = 'processed'
            # If the current state of the credit letter is not equal
            # to the new state
            if state_from != state_to:
                date = cl_obj.emission_date
                observations = cl_obj.description
                # If the period is not closed
                if self.pool.get('df.finance.document')._check_period(cr, uid,
                                                    [], date, context=context):
                    # If the credit letter has terms
                    if len(cl_obj.credit_letter_ids):
                        wiz_view = False
                        # Update the state of the credit letter and creates
                        # the accounting entry in the event that requires it
                        self.credit_letter_change_state(cr, uid, [cl_obj.id],
                                         state_to, date, observations, context)
                    # If the credit letter is a term
                    if wiz_view == True:
                        # Show the wizard to change state of the term
                        wiz_view = self._show_wizard_statement(cr, uid,
                               [cl_obj.id], state_to, 'credit_letter', context)
                # If the period is closed
                else:
                    # Raise Exception
                    raise osv.except_osv(_("Error"), _("This period is close"))
        return wiz_view

    def credit_letter_returned(self, cr, uid, ids, context=None):
        """
        This function assigns the Returned state to the credit letter 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For all credit letter object
        for cl_obj in self.browse(cr, uid, ids, context=context):
            wiz_view = True
            state_from = cl_obj.state
            state_to = 'returned'
            # If the current state of the credit letter is not equal
            # to the new state
            if state_from != state_to:
                date = cl_obj.emission_date
                observations = cl_obj.description
                # If the period is not closed
                if self.pool.get('df.finance.document')._check_period(cr, uid,
                                                    [], date, context=context):
                    # If the credit letter has terms
                    if len(cl_obj.credit_letter_ids):
                        wiz_view = False
                        # Update the state of the credit letter and creates
                        # the accounting entry in the event that requires it
                        self.credit_letter_change_state(cr, uid, [cl_obj.id],
                                         state_to, date, observations, context)
                    # If the credit letter is a term
                    if wiz_view == True:
                        # Show the wizard to change state of the term
                        wiz_view = self._show_wizard_statement(cr, uid,
                               [cl_obj.id], state_to, 'credit_letter', context)
                # If the period is closed raise Exception
                else:
                    raise osv.except_osv(_("Error"), _("This period is close"))
        return wiz_view

    def credit_letter_bank_statement(self, cr, uid, ids, context=None):
        """
        This function assigns the Bank Statement state to the credit letter 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For all credit letter object
        for cl_obj in self.browse(cr, uid, ids, context=context):
            date = cl_obj.emission_date
            observations = cl_obj.description
            state_to = 'bank_statement'
            # If the period is not closed
            if self.pool.get('df.finance.document')._check_period(cr, uid, [],
                                                        date, context=context):
                # Update the state of the credit letter and creates
                # the accounting entry in the event that requires it
                self.credit_letter_change_state(cr, uid, [cl_obj.id], state_to,
                                                date, observations, context)
            # If the period is closed raise Exception
            else:
                raise osv.except_osv(_("Error"), _("This period is close"))
        return True

    def credit_letter_bank_statement_r(self, cr, uid, ids, context=None):
        """
        This function assigns the Bank Statement state to the credit letter
        when his current state is Returned 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For all credit letter object
        for cl_obj in self.browse(cr, uid, ids, context=context):
            date = cl_obj.emission_date
            observations = cl_obj.description
            state_to = 'bank_statement_r'
            # If the period is not closed
            if self.pool.get('df.finance.document')._check_period(cr, uid, [],
                                                        date, context=context):
                # Update the state of the credit letter and creates
                # the accounting entry in the event that requires it
                self.credit_letter_change_state(cr, uid, [cl_obj.id], state_to,
                                                date, observations, context)
            # If the period is closed raise Exception
            else:
                raise osv.except_osv(_("Error"), _("This period is close"))
        return True

    def _get_terms_in_state(self, cr, uid, ids, state, context=None):
        """
        This function return the list of IDs of the credit letter's terms 
        given his current state
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param state: State of the credit letter's terms
        @param context: A standard dictionary for contextual values
        @return: List of credit letter's terms IDs
        """
        if context is None:
            context = {}
        list_ids = self.search(cr, uid, [('parent_credit_letter_id', '=', ids),
                                         ('state', '=', state)],
                                               order='id ASC', context=context)
        return list_ids

    def _get_terms_in_pend_signature_dist(self, cr, uid, ids, state,
                                          context=None):
        """
        This function return the list of IDs of the credit letter's terms in 
        Pending of Signature state and with detail lines distributed
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param state: State of the credit letter's terms
        @param context: A standard dictionary for contextual values
        @return: List of credit letter's terms IDs
        """
        if context is None:
            context = {}
        list_term_ids = []
        # Get list of terms IDs in given state 
        list_ids = self._get_terms_in_state(cr, uid, ids, state,
                                            context=context)
        if list_ids:
            # For each term in list_ids
            for term in self.browse(cr, uid, list_ids):
                # If distributing amount of term is equal to total amount
                if term.distributing == term.total_show_amount:
                    # Add term ID to list_term_ids
                    list_term_ids.append(term.id)
        return list_term_ids

    def _change_state_parent(self, cr, uid, parent_c_letter, context=None):
        """
        This function changes the state of the credit letter in dependence
        of the state of its terms
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param parent_c_letter: Credit letter object
        @param context: A standard dictionary for contextual values
        @return: ----
        """
        if context is None:
            context = {}
        # Get the list of IDs of the credit letter's terms in state Pending
        list_pend = self._get_terms_in_state(cr, uid, parent_c_letter.id,
                                             'pending', context)
        # Get the list of IDs of the credit letter's terms in state Processed
        list_proc = self._get_terms_in_state(cr, uid, parent_c_letter.id,
                                             'processed', context)
        # Get the list of IDs of the credit letter's terms in state Returned
        list_ret = self._get_terms_in_state(cr, uid, parent_c_letter.id,
                                            'returned', context)
        # Add the terms in the states Processed and Returned
        count = len(list_proc) + len(list_ret)

        # If all terms of the credit letter are in Returned state
        if len(list_ret) == len(parent_c_letter.credit_letter_ids):
            # Then the credit letter takes this state
            self.credit_letter_returned(cr, uid, [parent_c_letter.id], context)
        # If there is at least one term of the credit letter in Processed state
        # and there is not term in Pending state
        elif list_proc and count == len(parent_c_letter.credit_letter_ids):
            # Then the credit letter takes this state
            self.credit_letter_processed(cr, uid, [parent_c_letter.id],
                                         context)
        # If there is one term of the credit letter in Pending state and
        # the current state of the credit letter is Processed
        elif len(list_pend) == 1 and parent_c_letter.state == 'processed':
            # Then the credit letter takes the Pending state
            self.effect_pending(cr, uid, [parent_c_letter.id], context)

    def delete_schedule(self, cr, uid, ids, context=None):
        """
        This function deletes the children (terms) and the shipments
        of the credit letter 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        # Get credit letter object
        cl_obj = self.browse(cr, uid, ids, context=context)
        # Get list of finance document IDs of the
        # credit letters's children (terms)
        term_doc_ids = self._get_finance_document_children_ids(cr, uid, cl_obj,
                                                               context=context)
        if term_doc_ids:
            # Removing credit letters's children in df.finance.document and
            # df.treasury.credit.letter model 
            self.pool.get('df.finance.document').unlink(cr, uid, term_doc_ids,
                                                        context=context)
        # Get list of shipments IDs of the credit letter
        shipments_ids = self._get_shipments_ids(cr, uid, cl_obj,
                                                context=context)
        if shipments_ids:
            # Removing shipment of the credit letter
            self.pool.get('df.treasury.shipment').unlink(cr, uid,
                                                shipments_ids, context=context)
        # Get list of lines IDs of the credit letter
        line_ids = self._get_line_ids(cr, uid, cl_obj, context=context)
        if line_ids:
            # Removing lines in parent credit letter
            self.pool.get('df.finance.document.line').unlink(cr, uid, line_ids,
                                                             context=context)
        self.write(cr, uid, ids, {'validate': False}, context=context)
        return True

    def unlink(self, cr, uid, ids, context=None):
        """
        This function deletes credit letters and theirs children (terms)
        in finance document and credit letter model
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letters IDs
        @param context: A standard dictionary for contextual values
        """
        # Get credit letter object
        cl_objs = self.browse(cr, uid, ids, context=context)
        # Get the list of finance document IDs of credit letters
        # and theirs children (terms)
        document_ids = self._get_finance_document_ids(cr, uid, cl_objs,
                                                      context)
        if document_ids:
            # Removing credit letters and their children in
            # df.finance.document model 
            self.pool.get('df.finance.document').unlink(cr, uid, document_ids,
                                                        context=context)
        # Calling the method unlink of the super (df.finance.document model)
        return super(df_treasury_credit_letter, self).unlink(cr, uid, ids,
                                                      context=context)

    def _get_finance_document_ids(self, cr, uid, credit_letters, context=None):
        """
        This function returns a list of finance document IDs of credit letters
        and theirs children (terms)
        @param self: The object pointer
        @param cr: the current row, from the database cursor
        @param uid: the current user’s ID for security checks
        @param credit_letters: List of credit letters
        @param context: A standard dictionary for contextual values
        @return: List of finance document's IDs.
        """
        finance_document_ids = []
        # For each credit letter in list
        for credit_letter in credit_letters:
            # Insert ID of credit letter in df.finance.document model
            finance_document_ids.append(credit_letter.document_id.id)
            # For each child of credit letter
            for child in credit_letter.child_ids:
                # Insert ID of child in df.finance.document model
                finance_document_ids.append(child.id)
        return finance_document_ids

    def _get_finance_document_children_ids(self, cr, uid, credit_letters,
                                           context=None):
        """
        This function returns a list of finance document IDs of the
        credit letters's children (terms)
        @param self: The object pointer
        @param cr: the current row, from the database cursor
        @param uid: the current user’s ID for security checks
        @param credit_letters: List of credit letters
        @param context: A standard dictionary for contextual values
        @return: List of finance document's IDs.
        """
        children_doc_ids = []
        # For each credit letter in list
        for credit_letter in credit_letters:
            # For each child of the credit letter
            for child in credit_letter.child_ids:
                # Insert ID of child in children_doc_ids
                children_doc_ids.append(child.id)
        return children_doc_ids

    def _get_shipments_ids(self, cr, uid, credit_letters, context=None):
        """
        This function returns a list of shipments IDs of the
        credit letters
        @param self: The object pointer
        @param cr: the current row, from the database cursor
        @param uid: the current user’s ID for security checks
        @param credit_letters: List of credit letters
        @param context: A standard dictionary for contextual values
        @return: List of shipments IDs.
        """
        shipments_ids = []
        # For each credit letter in list
        for credit_letter in credit_letters:
            # For each shipment of the credit letter
            for shipment in credit_letter.shipments_ids:
                # Insert ID of shipment in shipments_ids
                shipments_ids.append(shipment.id)
        return shipments_ids

    def _get_line_ids(self, cr, uid, credit_letters, context=None):
        """
        This function returns a list of lines IDs of the
        credit letters
        @param self: The object pointer
        @param cr: the current row, from the database cursor
        @param uid: the current user’s ID for security checks
        @param credit_letters: List of credit letters
        @param context: A standard dictionary for contextual values
        @return: List of lines IDs.
        """
        line_ids = []
        # For each credit letter in list
        for credit_letter in credit_letters:
            # For each line of the credit letter
            for line in credit_letter.line_ids:
                # Insert ID of line in line_ids
                line_ids.append(line.id)
        return line_ids

    def _get_last_state_hist_id(self, cr, uid, doc_id, state, context=None):
        """
        This function returns the last record's ID of the given state in the
        status historic for the credit letter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param doc_id: Finance document ID of the credit letter
        @param state: State of the credit letter
        @param context: A standard dictionary for contextual values
        @return: Status historic ID
        """
        if context is None:
            context = {}
        state_hist_pool = self.pool.get('df.finance.state.historic')
        # Get id of the last record of the given state in the status historic
        state_hist_id = state_hist_pool.search(cr, uid,
                                      [('finance_document_id.id', '=', doc_id),
                                       ('state_key', '=', state)],
                                        order='id DESC', limit=1)
        return state_hist_id

    def _get_state_hist_obj(self, cr, uid, state_hist_id, context=None):
        """
        This function return the status historic object given his ID
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param state_hist_id: Status historic ID
        @param context: A standard dictionary for contextual values
        @return: Status historic object
        """
        if context is None:
            context = {}
        state_hist_pool = self.pool.get('df.finance.state.historic')
        # Get status historic object
        state_hist_obj = state_hist_pool.browse(cr, uid, state_hist_id)
        return state_hist_obj

    def revert(self, cr, uid, doc_id, state_from, date, context=None):
        """
        This function reverts the accounting entry that he created in the given
        state
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param doc_id: Finance document ID of the credit letter
        @param state_from: Current state of the credit letter
        @param date: Date in which the accounting entry is reverted
        @param context: A standard dictionary for contextual values
        @return: Accounting entry ID
        """
        account_pool = self.pool.get('account.move')
        # Get the last record's ID of the current state in the
        # status historic for the credit letter
        last_state_hist_id = self._get_last_state_hist_id(cr, uid, doc_id,
                                                          state_from)
        # Get the status historic object
        last_state_hist_obj = self._get_state_hist_obj(cr, uid,
                                                       last_state_hist_id[0])
        # Get the accounting entry ID
        move_id = last_state_hist_obj.move_id.id
        # Revert the accounting entry (Create a new accounting entry
        # but of contrary nature)
        move_revert_id = account_pool.revert_move(cr, uid, [move_id], None,
                                                 None, date, False, context={})
        return move_revert_id

    def _get_lines_to_move_credit_letter(self, cr, uid, document, state_from,
                                     state_to, date_revert_move, context=None):
        """
        This function prepare the accounting entry lines
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param document: Finance document object of the credit letter
        @param state_from: Current state of the credit letter
        @param state_to: New state of the credit letter
        @param date_revert_move: Date in which the accounting entry is reverted
        @param context: A standard dictionary for contextual values
        @return: List of dictionary
        """
        move_data_lines = []
        doc_id = document.id
        name = document.code or '/'
        partner = document.partner_id
        journal = document.company_bank_account_id.journal_id
        date_maturity = document.due_date
        short_term = False

        # Pending - Processed
        pend_to_proc = (state_from == 'pending' and state_to == 'processed')

        # Bank Statement - Processed
        bank_to_proc = (state_from == 'bank_statement' and  \
                                                       state_to == 'processed')

        # Processed - Returned
        proc_to_ret = (state_from == 'processed' and state_to == 'returned')

        # Bank Statement Returned - Returned
        bank_r_to_ret = (state_from == 'bank_statement_r' and  \
                                                        state_to == 'returned')

        # Returned - Bank Statement Returned
        ret_to_bank_r = (state_from == 'returned' and \
                                                state_to == 'bank_statement_r')

        # Returned - Processed
        ret_to_proc = (state_from == 'returned' and state_to == 'processed')

        # Processed - Bank Statement
        proc_to_bank = (state_from == 'processed' and \
                                                  state_to == 'bank_statement')

        # Processed - Pending
        proc_to_pend = (state_from == 'processed' and state_to == 'pending')
        
        temp_date = datetime.strptime(document.emission_date, '%Y-%m-%d') + \
                                                        relativedelta(days=360)
        # If the due date of the document is inferior or equal to a year
        # it is about short term, in another case is long term
        if document.due_date <= temp_date.strftime('%Y-%m-%d'):
            short_term = True

        move_line_dict = dict([('name', name),
                               ('partner_id', partner.id),
                               ('date_maturity', date_maturity),
                               ('analytic_account_id', False)])
        # Line of accounting entry for the cash in bank
        # Processed - Returned :: Bank Statement Returned - Returned
        # Processed - Bank Statement :: Processed - Pending
        if proc_to_ret or bank_r_to_ret or proc_to_bank or proc_to_pend:
            # Revert the accounting entry of Pending - Processed :: 
            # Bank Statement - Processed
            state_revert = 'processed'
            move_revert_id = self.revert(cr, uid, doc_id, state_revert,
                                         date_revert_move, context)
            # Add accounting entry ID
            move_data_lines.append({'move_id': move_revert_id})
        # Returned - Bank Statement Returned :: Returned - Processed
        elif (ret_to_bank_r or ret_to_proc):
            # Revert the accounting entry of Processed - Returned
            # Bank Statement Returned - Returned
            state_revert = 'returned'
            move_revert_id = self.revert(cr, uid, doc_id, state_revert,
                                         date_revert_move, context)
            # Add accounting entry ID
            move_data_lines.append({'move_id': move_revert_id})
        # Pending - Processed :: Bank Statement - Processed
        elif pend_to_proc or bank_to_proc:
            # Copy the keys and values of the dictionary move_line_dict
            move_line_credit = move_line_dict.copy()
            move_line_credit['debit'] = 0.0
            # For credit
            move_line_credit['credit'] = document.amount
            # Account of cash in bank
            if journal.default_credit_account_id:
                move_line_credit['account_id'] = journal.\
                                                   default_credit_account_id.id
            # If is not define the default credit account of the journal
            else:
                raise osv.except_osv(_("Error!"), _("You must define the "
                                     "default credit account of the journal."))
            # Add line of accounting entry of credit
            move_data_lines.append(move_line_credit)

        # For each line of the document
        for line in document.line_ids:
            # Pending - Processed :: Bank Statement - Processed
            if pend_to_proc or bank_to_proc:
                # Copy the keys and values of the dictionary move_line_dict
                move_line_debit = move_line_dict.copy()
                # For debit
                move_line_debit['debit'] = line.amount
                move_line_debit['credit'] = 0.0
                move_line_debit['indicator_id'] = line.indicator_id.id
                # If the document is short term
                if short_term:
                    # Short term payable account
                    if partner.property_account_payable:
                        move_line_debit['account_id'] = partner.\
                                                    property_account_payable.id
                    # If is not define the short term payable account
                    else:
                        raise osv.except_osv(_("Error!"), _("You must define "
                                                       "the payable account."))
                # If the document is long term
                else:
                    # Long term payable account
                    if partner.property_account_long_term_payable:
                        move_line_debit['account_id'] = partner.\
                                          property_account_long_term_payable.id
                    # If is not define the long term payable account
                    else:
                        raise osv.except_osv(_("Error!"), _("You must define "
                                             "the long term payable account."))
                # Add line of accounting entry of debit
                move_data_lines.append(move_line_debit)

        return move_data_lines

    def df_create_account_move(self, cr, uid, ids, document, state_from,
                               state_to, doc_id, date, state_hist_id,
                               context=None):
        """
        This function creates the accounting entry and updates it in the
        corresponding record of the status historic of the credit letter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letters IDs
        @param document: Finance document object of the credit letter
        @param state_from: Current state of the credit letter
        @param state_to: New state of the credit letter
        @param doc_id: Finance document ID
        @param date: Date in which the accounting entry is reverted
        @param state_hist_id: Status historic ID of the credit letter's state 
        @param context: A standard dictionary for contextual values
        """
        # Prepare the accounting entry lines
        move_lines_data = self._get_lines_to_move_credit_letter(cr, uid,
                                 document, state_from, state_to, date, context)
        move_id = 0
        if len(move_lines_data) == 1:
            if 'move_id' in move_lines_data[0]:
                move_id = move_lines_data[0]['move_id']
        else:
            move_id = self.pool.get('df.finance.document').\
                        finance_document_create_account_move(cr, uid, [doc_id],
                                   date, state_from, state_to, move_lines_data,
                                   context=context)
        # Update the accounting entry ID in the corresponding record
        # of the status historic
        self.pool.get('df.finance.state.historic').write(cr, uid,
                                         [state_hist_id], {'move_id': move_id})

df_treasury_credit_letter()


class df_treasury_credit_letter_extension(osv.osv):
    _inherit = "df.finance.document"

    def _status_bar(self, cr, user, context=None):
        """
        This function define the states for credit letter extension that will
        be visible in the status bar
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param user: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        if context.get('type') == 'credit_letter':
            credit_let_pool = self.pool.get('df.treasury.credit.letter')
            # Calling the method _status_bar of the
            # (df.treasury.credit.letter model)
            res = credit_let_pool._status_bar(cr, user, context=context)
        else:
            # Calling the method _status_bar of the super 
            # (df.finance.document model)
            res = super(df_treasury_credit_letter_extension, self).\
                                                 _status_bar(cr, user, context)
        return res

    def _amount_compute(self, cr, uid, ids, field_name, args, context=None):
        """ 
        This function returns the total amount and the letter amount of the
        credit letter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of finance documents IDs
        @param field_name: Names of fields
        @param arg: User defined arguments
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        # Calling the method _amount_compute of the super
        # (df.finance.document model)
        res = super(df_treasury_credit_letter_extension, self).\
                       _amount_compute(cr, uid, ids, field_name, args, context)
        if context.get('type') == 'credit_letter':
            res = dict.fromkeys(ids, {'amount': 0.00, 'letter_amount': ''})
            # Get language of the authenticated user
            lang = ((self.pool.get('res.users').browse(cr, uid, uid,
                          context=context).context_lang).split('_')[0]).strip()
            cl_pool = self.pool.get('df.treasury.credit.letter')
            # For each document
            for doc in self.browse(cr, uid, ids):
                # Get the credit letter ID by document ID
                cl_id = cl_pool.search(cr, uid, [('document_id', '=', doc.id)])
                # Get the total amount of the credit letter
                cl_amount = cl_pool.read(cr, uid, cl_id[0],
                                                         ['total_show_amount'])
                res[ids[0]]['amount'] += cl_amount['total_show_amount']
                # Get the default currency of the company
                currency = doc.company_id.currency_id
                # If the document has company bank account
                if doc.company_bank_account_id and \
                                          doc.company_bank_account_id.currency:
                    # Get the currency of the company bank account
                    currency = doc.company_bank_account_id.currency
                # Compute the letter amount of the document
                res[doc.id]['letter_amount'] = \
                   amount_to_text(res[doc.id]['amount'], lang, currency.symbol)
        return res

    def _credit_letter2doc(self, cr, uid, ids, context=None):
        """ 
        This function returns the finance document IDs of the credit letters
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        result = {}
        for cl in self.pool.get('df.treasury.credit.letter').browse(cr, uid,
                                                         ids, context=context):
            result[cl.document_id.id] = True
        return result.keys()

    _columns = {
        # Redefining status bar attribute of the credit letter
        'status_bar':
            fields.selection(_status_bar, 'Status Bar'),
        # Redefining amount attribute of the credit letter
        'amount':
            fields.function(_amount_compute,
                            string='Amount',
                            digits_compute=dp.get_precision('Account'),
                            type='float',
                            multi='amount_compute',
                            store={'df.treasury.credit.letter':
                                   (_credit_letter2doc,
                            ['validate', 'amount_without_interest'], 10)},
                            method=True,
                       help="Sum of the amounts of all detail lines "
                            "of financial document."),
        # Redefining letter amount attribute of the credit letter
        'letter_amount':
            fields.function(_amount_compute, string='Letter Amount',
                            type='text', size=255,
                            multi='amount_compute',
                            store={'df.treasury.credit.letter':
                                   (_credit_letter2doc,
                           ['validate', 'amount_without_interest'], 10)},
                            method=True,
               help='Total amount of document written in characters.'),
            }

df_treasury_credit_letter_extension()
