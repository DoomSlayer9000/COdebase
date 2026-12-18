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

from datetime import datetime
from dateutil.relativedelta import relativedelta
from osv import fields, osv
from tools.translate import _
from tools.amount_to_text import *
from tools import amount_to_text_en
from openerp.addons.df_finance.df_amount_to_text_es import *
from openerp.addons.df_finance.df_amount_to_text_en import *
from openerp.osv.fields import float
import decimal_precision as dp

add_amount_to_text_function('es', amount_to_text_es)
amount_to_text_en._translate_funcs.update({'es': amount_to_text_es})
add_amount_to_text_function('en', amount_to_text_enx)
amount_to_text_en._translate_funcs.update({'en': amount_to_text_enx})


class df_treasury_schedule_step1(osv.osv_memory):

    _name = "df.treasury.schedule.step1"
    _description = "Define shipment\'s and term\'s parameters"

    _columns = {
                # Date of the shipment
                'first_shipment_date': fields.date("Shipment date",
                        help="The date must be greater than the emission date "
                             "of credit letter."),
                # Terms's quantity of the credit letter
                'terms_quantity': fields.integer("Terms's quantity",
                                 help="Terms's quantity to be used for payment"
                                      " of credit letter."),
                # Number of days in the first term from the date of shipment
                'first_term_days': fields.integer('First term days',
                       help="Number of days in the first term from the date "
                            "of shipment."),
                # Terms's duration
                'terms_duration': fields.integer("Terms's duration (days)",
                                         help="Number of days between terms."),
               }

    def define_term_percent_to_pay(self, cr, uid, ids, context=None):
        """
        This function executes when the first step of the wizard to generate
        the credit letter calendar shows up
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of wizard IDs
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        # Get the first step of the wizard object
        step1_obj = self.browse(cr, uid, ids, context=context)[0]
        # Get the data of the wizard
        terms_quantity = step1_obj.terms_quantity
        shipments_quantity = 1
        first_term_days = step1_obj.first_term_days
        terms_duration = step1_obj.terms_duration
        first_shipment_date = step1_obj.first_shipment_date

        if 'cc_emis_date' in context:
            # If the date of the shipment is lower or similar on the emission
            # date of the credit letter
            if first_shipment_date <= context.get('cc_emis_date'):
                # Raise Exception
                raise osv.except_osv(_("Error!"), _("The shipment date can not"
                              " be earlier than or equal the emission date of "
                              "the credit letter."))
        return {
                'name': _('Terms'),
                'view_mode': 'form',
                'view_type': 'form',
                'res_model': 'df.treasury.schedule.step2',
                'type': 'ir.actions.act_window',
                'target': 'new',
                'domain': '[]',
                'context': {'terms_quantity': terms_quantity,
                            'shipments_quantity': shipments_quantity,
                            'first_term_days': first_term_days,
                            'terms_duration': terms_duration,
                            'first_shipment_date': first_shipment_date,
                            'df_treasury_credit_letter_id': \
                                    context.get('active_id')
                            }
                }

    def _check_valid_numeric_fields(self, cr, uid, ids, context=None):
        """
        This function verifies that the entire parameters of the first step of
        the wizard to generate the credit letter calendar are bigger than zero
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of wizard IDs
        @param context: A standard dictionary for contextual values
        @return: True or False
        """
        # For each wizard object
        for wizard_obj in self.browse(cr, uid, ids, context):
            # If the number of days in the first term from the date of
            # shipment, the terms's quantity or the number of days between
            # terms are lesser or equal than zero
            if wizard_obj.first_term_days <= 0 or \
              wizard_obj.terms_quantity <= 0 or wizard_obj.terms_duration <= 0:
                return False
        return True

    _constraints = [
                    (_check_valid_numeric_fields,
                    "All numeric fields must be greater than zero.",
                    ['first_term_days', 'terms_duration', 'terms_quantity']),
                    ]

df_treasury_schedule_step1()


class df_treasury_schedule_step2(osv.osv_memory):

    _name = "df.treasury.schedule.step2"
    _description = "Step2."

    _columns = {
                'df_treasury_schedule_term_ids':
                    fields.one2many('df.treasury.schedule.term',
                                    'df_treasury_schedule_step2_id',
                                     'Terms'),
               }

    def default_get(self, cr, uid, fields, context=None):
        """
        This function returns default values for the fields
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param fields: List of fields to get the default values
        @param context: A standard dictionary for contextual values
        @return: Dictionary of the default values
        """
        res = super(df_treasury_schedule_step2, self).\
                                default_get(cr, uid, fields, context=context)

        if context is None:
            context = {}
        if context.get('terms_quantity', False):
            # Get the terms's quantity from context
            terms_quantity = context['terms_quantity']

        term_pool = self.pool.get('df.treasury.schedule.term')
        # Calculating percent for terms of the credit letter
        percent = round(100.0 / terms_quantity, 2)
        terms = []
        total_percent = 0
        # For each term
        for i in range(terms_quantity):
            # Prepare data of the list of the terms
            schedule_term = {
                             'name': _('Term') + ' ' + str(i + 1),
                             'percent': percent,
                             'df_treasury_schedule_step2_id': None}
            # Calculating the total percent
            total_percent += schedule_term['percent']
            # If it is the last term
            if i == terms_quantity - 1:
                # Calculating the percent of the term
                schedule_term['percent'] = percent + 100.0 - total_percent
            # Create the term of the credit letter
            id_term = term_pool.create(cr, uid, schedule_term)
            # Add the term ID to the list
            terms.append(id_term)

        if 'df_treasury_schedule_term_ids' in fields:
            # Update the list of terms IDs
            res.update({'df_treasury_schedule_term_ids': terms})

        return res

    def create(self, cr, uid, vals, context=None):
        """
        Create a new record for the model df.treasury.schedule.step2
        The values for the new record are initialized using the `vals`
        argument, and if necessary the result of `default_get()`.
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param vals: A dictionary of field values for new record
        @param context: A standard dictionary for contextual values
        @return: Id of new record created
        """
        # Create the step 2 of the wizard to recover step id
        step2_id = super(df_treasury_schedule_step2, self).\
                                        create(cr, uid, vals, context=context)
        term_pool = self.pool.get('df.treasury.schedule.term')
        # For each term associated to the step
        for term in vals['df_treasury_schedule_term_ids']:
            # Update term's step_id
            term_pool.write(cr, uid, [term[1]],
                            {'df_treasury_schedule_step2_id': step2_id})
        return step2_id

    def do_schedule(self, cr, uid, ids, context=None):
        """
        This function executes when they save the data of the wizard
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of wizard IDs
        @param context: A standard dictionary for contextual values
        @return: {}
        """
        if context is None:
            context = {}
        
        # Get the data from context
        df_treasury_credit_letter_id = \
                                    context.get('df_treasury_credit_letter_id')
        terms_quantity = context.get('terms_quantity')
        shipments_quantity = context.get('shipments_quantity')
        first_term_days = context.get('first_term_days')
        terms_duration = context.get('terms_duration')
        first_shipment_date = context.get('first_shipment_date')

        credit_letter_pool = self.pool.get('df.treasury.credit.letter')
        finance_document_pool = self.pool.get('df.finance.document')
        shipment_pool = self.pool.get('df.treasury.shipment')
        term_pool = self.pool.get('df.treasury.term')

        # Get the credit letter object
        cl_obj = credit_letter_pool.browse(cr, uid,
                                 df_treasury_credit_letter_id, context=context)
        # Get the principal amount of the credit letter
        principal = debt = cl_obj.amount_without_interest
        # Get the interest percent of the credit letter
        interest = cl_obj.interest_percent
        
        # Get the step 2 of the wizard object
        step2 = self.browse(cr, uid, ids, context=context)[0]

        total_percent = 0
        # For each term of the credit letter
        for a in range(terms_quantity):
            # Get the percent of the term 
            percent = step2.df_treasury_schedule_term_ids[a].percent
            # If the percent of the term is lower than zero
            if percent < 0:
                # Raise Exception
                raise osv.except_osv(_("Error!"), _("The percent values must "
                                                    "be greater than zero."))
            # Update the total percent
            total_percent += percent
        # If the sum of all the percent is different of 100
        if total_percent != 100.00:
            # Raise Exception
            raise osv.except_osv(_("Error!"), _("The sum of all percent values"
                                                " must be 100%."))
        # Get the date of the shipment (It is used like base to calculate the
        # date of the terms)
        next_date = datetime.strptime(first_shipment_date, '%Y-%m-%d')
        k = 0
        # For each shipment
        for i in range(shipments_quantity):
            shipment = {}
            # Prepare data of the shipment
            shipment['bl'] = _('bl') + "-" + str(i)
            # Principal amount of the shipment
            shipment['amount'] = debt
            # Date of the shipment
            shipment['bl_date'] = next_date
            shipment['credit_letter_id'] = df_treasury_credit_letter_id
            # Creates the shipment
            shipment_id = shipment_pool.create(cr, uid, shipment)
            # Get the shipment object
            shipment_obj = shipment_pool.browse(cr, uid, shipment_id,
                                                context=context)
            # The quantity of days for the first term defined in the wizard is
            # stored in the variable days
            days = first_term_days
            terms = []
            # For each term
            for j in range(terms_quantity):
                term = {}
                # Shipment ID that associates the term
                term['shipment_id'] = shipment_obj.id
                # Percent of the term
                term['payment_percent'] = step2.\
                        df_treasury_schedule_term_ids[j].percent
                # Principal amount of the term = amount of the shipment *
                # percent of the shipment / 100
                term['amount'] = shipment_obj.amount *\
                                           term.get('payment_percent', 0) / 100
                # If it is the first term
                if j == 0:
                    # The quantity of days of the term coincides with the
                    # defined in the wizard
                    term['number_days'] = days
                    # Date of the term
                    next_date = next_date + relativedelta(days=days)
                    term['term_date'] = next_date
                    # The debt of the term corresponds with the one
                    # of the shipment
                    term['debt'] = shipment_obj.amount
                    # Interest amount of the term = The debt of the term *
                    # the quantity of days of the term * the interest percent
                    # of the credit letter / (360 * 100)
                    term['interest_amount'] = term['debt'] * days *\
                                                         interest / (360 * 100)
                else:
                    # If it is not the first period
                    # The quantity of days of the term = The quantity of days
                    # of the previous term + the terms 's duration
                    days += terms_duration
                    term['number_days'] = days
                    # Date of the term
                    next_date = next_date +\
                                             relativedelta(days=terms_duration)
                    term['term_date'] = next_date
                    # The debt of the term
                    term['debt'] = debt
                    # Interest amount of the term = The debt of the term *
                    # the terms's duration * the interest percent
                    # of the credit letter / (360 * 100)
                    term['interest_amount'] = term['debt'] *\
                                        terms_duration * interest / (360 * 100)

                # This variable is used to calculate the debt
                principal = term['amount']

                # Total amount of the term = principal amount + interest amount
                term['total_amount'] = term['amount'] + term['interest_amount']
                # If it is not the last term
                if j != terms_quantity - 1:
                    # Recalculating the debt
                    # New debt = debt of the term - principal
                    debt -= principal
                else:
                    # Debt of the next shipment
                    debt = term['total_amount']

                # Creating credit Letters from terms
                cc_obj = {}

                k += 1
                cc_obj['code'] = cl_obj.code + " - " + str(k)
                cc_obj['company_bank_account_id'] = \
                                           cl_obj['company_bank_account_id'].id
                cc_obj['company_country'] = cl_obj['company_country']
                cc_obj['company_id'] = cl_obj['company_id'].id
                cc_obj['date_of_receipt'] = cl_obj['date_of_receipt']
                cc_obj['delivered_by'] = cl_obj['delivered_by']
                cc_obj['delivery_date'] = cl_obj['delivery_date']
                cc_obj['description'] = cl_obj['description']
                
                # Language in what the current user has the ui (user interface)
                # can be extracted from the context but we always not have
                # context
                lang = ((self.pool.get('res.users').browse(cr, uid, uid,
                        context=context).context_lang).split('_')[0]).strip()
                # Obtain the company currency
                currency = cl_obj.company_id.currency_id
                # If present the bank account currency 
                if cl_obj.company_bank_account_id and \
                                       cl_obj.company_bank_account_id.currency:
                    # Obtain the company currency from bank account
                    currency = cl_obj.company_bank_account_id.currency
                # Computing letter amount
                cc_obj['letter_amount'] = amount_to_text(term['total_amount'],
                                                         lang, currency.symbol)

                cc_obj['lot'] = cl_obj['lot']
                cc_obj['nature'] = cl_obj['nature']
                cc_obj['partner_bank_account_id'] = \
                                           cl_obj['partner_bank_account_id'].id
                cc_obj['partner_country'] = cl_obj['partner_country']
                cc_obj['partner_id'] = cl_obj['partner_id'].id
                cc_obj['received_by'] = cl_obj['received_by']
                cc_obj['reconcile'] = cl_obj['reconcile']
                child_credit_letter_state = cl_obj['state']
                cc_obj['type_id'] = cl_obj['type_id'].id

                cc_obj['amount'] = term['total_amount']
                cc_obj['due_date'] = term['term_date'].strftime('%Y-%m-%d')
                cc_obj['emission_date'] = cl_obj.emission_date
                cc_obj['parent_id'] = cl_obj.document_id.id
                # Creates finance document for term
                id_document = finance_document_pool.create(cr, uid, cc_obj,
                                                           context=context)
                cc_obj['interest_amount'] = term['interest_amount']
                cc_obj['amount_without_interest'] = term['amount']
                cc_obj['interest_percent'] = cl_obj['interest_percent']
                cc_obj['document_id'] = id_document
                cc_obj['parent_credit_letter_id'] = \
                        df_treasury_credit_letter_id
                # Creates credit letter for term
                id_credit_letter = credit_letter_pool.create(cr, uid, cc_obj,
                                                             context=context)

                
                state_hist_pool = self.pool.get('df.finance.state.historic')
                state_historic_list = state_hist_pool.search(cr, uid,
                  [('finance_document_id', '=', id_document)], context=context)
                # Deleting first historic state setted by default value
                state_hist_pool.unlink(cr, uid, state_historic_list,
                                       context=context)
                # Change state of the credit letter
                credit_letter_pool.change_state(cr, uid, [id_credit_letter],
                                        id_document, child_credit_letter_state,
                                cc_obj['emission_date'], cc_obj['description'],
                                context=context)
                term['credit_letter_id'] = id_credit_letter
                term_id = term_pool.create(cr, uid, term)
                # Adding terms to the list
                terms.append(term_id)
            # End to the for of the terms

            # Associating the terms to the shipment
            shipment_pool.write(cr, uid, shipment_id, {})
        # End to the for of the shipments
        # Update the field 'validate' to execute fields function: amount and
        # amount_letter
        credit_letter_pool.write(cr, uid, cl_obj.id, {'validate': True},
                                 context=context)
        return {}


df_treasury_schedule_step2()


class df_treasury_schedule_term(osv.osv_memory):

    _name = "df.treasury.schedule.term"
    _description = "Terms"

    _columns = {
                # Name of the term
                'name':
                    fields.char('Name', size=64, readonly=True),
                # Percent of the term
                'percent':
                    fields.float('Term Percent', required=True,
                                 digits_compute=dp.get_precision('Account')),
                'df_treasury_schedule_step2_id':
                    fields.many2one('df.treasury.schedule.step2', 'Step2',
                                    required=False),
               }

df_treasury_schedule_term()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
