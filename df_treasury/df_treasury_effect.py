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
from openerp.addons.df_finance.df_finance_document import df_finance_document
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_TYPES
from osv import fields, osv, orm
from threading import Semaphore
from tools.translate import _

sync_lines_mutex = Semaphore()


class df_treasury_effect(osv.osv):
    _name = 'df.treasury.effect'
    _description = 'Effect'
    _inherits = {'df.finance.document': "document_id"}

    def name_get(self, cr, uid, ids, context=None):
        """
        Returns the preferred display value (text representation) for the
        records with the given `ids`. By default this will be the value of
        the `name` column, unless the model implements a custom behavior.
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: List of pairs (id,text_repr) for all records with the
        given `ids`
        """
        var = []
        if isinstance(ids, (int, long)):
            ids = [ids]
        if ids:
            # For all effect object
            for effect_obj in self.browse(cr, uid, ids, context=context):
                # Get the category of the effect
                cat = self.pool.get('df.finance.document.category').browse(cr,
                                           uid, effect_obj.type_id.id, context)
                # If the effect has code
                if effect_obj.code:
                    # If exist the category of the effect
                    if cat:
                        # Add the tuple (id, code - type's category - nature)
                        var.append((effect_obj.id, (effect_obj.code and \
                          (effect_obj.code + ' - ' + cat.type_id.type) or '') +
                           ' - ' + cat.nature))
                # If the effect does not have code
                else:
                    # If exist the category of the effect
                    if cat:
                        # Add the tuple (id, name's category - type's category
                        # - nature)
                        var.append((effect_obj.id, (cat.name and \
                                (cat.name + ' - ' + cat.type_id.type) or '') +
                                ' - ' + cat.nature))
        return var

    def _status_bar(self, cr, user, context=None):
        """
        This function define the states for effect that will be visible in the
        status bar
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param user: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values.
        """
        nature = ''
        if context is None:
            context = {}
        else:
            if context.get('nature'):
                nature = context.get('nature')
        res = [('draft', _('Draft')), ('processed', _('Processed'))]
        pool_module = self.pool.get('ir.module.module')
        module = 'df_bank'
        module_ids = pool_module.search(cr, user, [('name', '=', module),
                                               ('state', 'in', ['installed'])])
        # If the df_bank module is installed
        if module_ids:
            # Add the Bank Statement state
            res.insert(1, ('bank_statement', _('From Bank')))
        # If the nature of the effect is credit
        if nature == 'credit':
            res.insert(1, ('confirmed', _('Confirmed')))
            res.append(('cancelled', _('Cancelled')))
        # If the nature of the effect is debit
        if nature == 'debit':
            res.insert(1, ('pend_signature', _('Pending of Signature')))
            res.insert(2, ('pending', _('Pending')))
            res.append(('annulled', _('Annulled')))
            res.append(('cancelled', _('Cancelled')))
            res.append(('expired', _('Expired')))
        res.append(('returned', _('Returned')))

        return res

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
        res = super(df_treasury_effect, self).fields_get(cr, uid, fields,
                                                         context)
        if context:
            if 'nature' in context:
                # For the states
                art_child_ids = {
                                 # Not editing
                                 'draft': [('readonly', True)],
                                 'bank_statement': [('readonly', True)],
                                 'processed': [('readonly', True)],
                                 'returned': [('readonly', True)],
                                 'pending': [('readonly', True)],
                                 'pend_signature': [('readonly', True)],
                                 'confirmed': [('readonly', True)],
                                 # Editing
                                 'annulled': [('readonly', False)],
                                 'cancelled': [('readonly', False)],
                                 'expired': [('readonly', False)],
                                 }
                article = {
                            # Not editing
                            'cancelled': [('readonly', True)],
                            'processed': [('readonly', True)],
                            'bank_statement': [('readonly', True)],
                            'returned': [('readonly', True)],
                            }
                if context['nature'] == 'credit':
                    # Not editing
                    article['confirmed'] = [('readonly', True)]
                elif context['nature'] == 'debit':
                    # Not editing
                    article['pending'] = [('readonly', True)]
                    article['expired'] = [('readonly', True)]
                    article['pend_signature'] = [('readonly', True)]
                    article['annulled'] = [('readonly', True)]
                # The following attributes
                states = {
                           'code': article,
                           'emission_date': article,
                           'delivery_date': article,
                           'date_of_receipt': article,
                           'lot': article,
                           'type_id': article,
                           'partner_id': article,
                           'partner_bank_account_id': article,
                           'company_bank_account_id': article,
                           'payment_term': article,
                           'received_by': article,
                           'delivered_by': article,
                           'financing': article,
                           'child_ids': art_child_ids,
                           }
                for field in res:
                        if field in states.keys():
                            for key, value in states[field].items():
                                res[field].setdefault('states', {})
                                res[field]['states'][key] = value
        return res

    def _hidden_button_form(self, cr, uid, ids, field, arg, context=None):
        """
        This function showing or hiding the buttons to change
        the effect's state
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effect’s IDs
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
        states = {'hidden_btn_processed': True, 'hidden_btn_returned': True,
                  'hidden_btn_confirmed': True, 'hidden_btn_pending': True,
                  'hidden_btn_cancelled': True, 'hidden_btn_expired': True,
                  'hidden_btn_pend_signature': True,
                  'hidden_btn_annulled': True}
        # Get effect objects
        effects_obj = self.browse(cr, uid, ids)
        # For each effect object
        for effect_obj in effects_obj:
            state_from = effect_obj.state
            nature = effect_obj.nature
            result = states.copy()
            # If the effect is a term or an effect without terms
            if not effect_obj.term_ids:
                # If the df_bank module is not installed
                if not module_ids:
                    if state_from == 'processed':
                        # Show the Returned button
                        result['hidden_btn_returned'] = False
                    elif state_from == 'returned':
                        # Show the Processed button
                        result['hidden_btn_processed'] = False
                if state_from == 'confirmed':
                    # Show the Cancelled button
                    result['hidden_btn_cancelled'] = False
                    # If the df_bank module is not installed
                    if not module_ids:
                        # Show the Processed button
                        result['hidden_btn_processed'] = False
                elif state_from == 'pending':
                    # Show the Cancelled button and the Expired button
                    result['hidden_btn_cancelled'] = False
                    result['hidden_btn_expired'] = False
                    # If the df_bank module is not installed
                    if not module_ids:
                        # Show the Processed button
                        result['hidden_btn_processed'] = False
            if state_from == 'pend_signature':
                # If the effect has terms or an effect without terms
                if not effect_obj.parent_effect_id:
                    # Show the Pending button and the Annulled button
                    result['hidden_btn_pending'] = False
                    result['hidden_btn_annulled'] = False
            elif state_from in ['draft']:
                if nature == 'credit':
                    # Show the Confirmed button
                    result['hidden_btn_confirmed'] = False
                else:
                    # Show the Pending of Signature button
                    result['hidden_btn_pend_signature'] = False
            res[effect_obj.id] = result

        return res

    def _currency_endorsement_compute(self, cr, uid, ids, field, arg,
                                      context=None):
        """
        This function calculates the currency of the endorsement of the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param field: Names of fields.
        @param arg: User defined arguments
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values.
        """
        res = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids):
            # Get the currency of the company's bank account
            currency_id = effect_obj.company_bank_account_id.currency.id
            # If the nature of the effect is credit
            if effect_obj.nature == 'credit':
                # Get the currency of the partner's bank account
                currency_id = effect_obj.partner_bank_account_id.currency.id
            res[effect_obj.id] = currency_id
        return res

    def _get_document_life(self, cr, uid, type_name, context=None):
        """
        This function return the number of days that the effect is valid
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param type_name: Name of the type of the effect
        @param context: A standard dictionary for contextual values
        @return: Life of the effect (integer)
        """
        if context is None:
            context = {}
        life_effect = 0
        type_pool = self.pool.get('df.finance.document.type')
        # Get the type ID of the effect
        type_eff_id = type_pool.search(cr, uid, [('type', '=', type_name)],
                                       context=context)
        # Get life of the type of the effect
        life_type = type_pool.read(cr, uid, type_eff_id, ['life'])
        # If the life is bigger than 0 
        if life_type[0]['life'] > 0:
            # Get the life of the effect
            life_effect = life_type['life'] - 1
        return life_effect

    def _check_lines(self, cr, uid, payment_term, line_ids, context=None):
        """
        This function verifies that there is at least one detail line
        in the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param payment_term: Indicate if the payment or collection of
        the effect executes by terms
        @param line_ids: List of detail lines IDs of the effect
        @param context: A standard dictionary for contextual values
        """
        if context is None:
            context = {}
        # If the effect is a term or an effect without terms
        if payment_term == False:
            # If the effect does not have detail lines 
            if len(line_ids) == 0:
                # Raise Exception
                raise osv.except_osv(_("Error!"),
                                     _("Must be at least one detail line item "
                                       "in the effect."))

    def _check_create_or_unlik_term(self, cr, uid, term_ids, parent_id,
                                    context=None):
        """
        This function verifies that they cannot create or eliminating terms
        from the effect in determined states
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param term_ids: List of terms IDs of the effect
        @param parent_id: Effect parent ID
        @param context: A standard dictionary for contextual values
        """
        for i in range(len(term_ids)):
            # If the term is updating
            if term_ids[i][0] == 2:
                # Get the term object
                term_obj = self.browse(cr, uid, term_ids[i][1])
                # If the state of term is different to Draft
                if term_obj.state != 'draft':
                    # Raise Exception
                    raise osv.except_osv(_("Error!"),
                               _("You can not delete the term in this state."))
            # If the term is creating
            elif term_ids[i][0] == 0:
                # Get the term's parent object
                term_parent_obj = self.browse(cr, uid, parent_id)
                # If the state of term's parent is equal to following states
                if term_parent_obj.state == 'expired' or \
                    term_parent_obj.state == 'cancelled' or \
                    term_parent_obj.state == 'annulled' or \
                    term_parent_obj.state == 'processed' or \
                    term_parent_obj.state == 'returned':
                    # Raise Exception
                    raise osv.except_osv(_("Error!"), _("You can not create "
                                        "terms for the effect in this state."))

    def _check_terms(self, cr, uid, payment_term, term_ids, context=None):
        """
        This function verifies that there is at least two term items
        in the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param payment_term: Indicate if the payment or collection of
        the effect executes by terms
        @param term_ids: List of terms IDs of the effect
        @param context: A standard dictionary for contextual values
        """
        if context is None:
            context = {}
        # If the effect has terms
        if payment_term == True:
            # If the effect does not have at least two terms
            if len(term_ids) < 2:
                # Raise Exception
                raise osv.except_osv(_("Error!"),
                           _("Must be at least two term items in the effect."))

    def onchange_emission_date(self, cr, uid, ids, emission_date, payment_term,
                               context=None):
        """
        This function executes when the value of the field
        emission_date changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param emission_date: Emission date of the effect
        @param payment_term: Indicate if the payment or collection of
        the effect executes by terms
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values or raise Exception
        """
        res = {}
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        update_due_date = False
        if emission_date:
            # Set the value of the emission date in the date_of_receipt
            # and delivery_date fields
            res['date_of_receipt'] = emission_date
            res['delivery_date'] = emission_date
            # Clear the value of the due_date field
            res['due_date'] = False
            # For each effect object
            for effect_obj in self.browse(cr, uid, ids, context=context):
                if payment_term == '':
                    payment_term = effect_obj.payment_term
                today = datetime.strftime(datetime.today(), '%Y-%m-%d')
                messag = _("The emission date cannot be after the actual day.")
                # If the effect has terms
                if effect_obj.term_ids:
                    if len(effect_obj.term_ids) > 0:
                        # If the emission date is bigger than the current day
                        if emission_date > today:
                            # Raise Exception
                            raise osv.except_osv(_("Error!"), messag)
                # If the effect does not have parent
                elif effect_obj.parent_id == False:
                    # If the emission date is bigger than the current day
                    if emission_date > today:
                        # Raise Exception
                        raise osv.except_osv(_("Error!"), messag)
                    # If the emission date is not bigger than the current day
                    else:
                        update_due_date = True
            if update_due_date:
                if 'type' in context:
                    if context['type']:
                        # Get life of the effect 
                        life = self._get_document_life(cr, uid,
                                              context['type'], context=context)
                        if life:
                            # Add the life of the effect to the due date
                            due_date = datetime.strptime(emission_date,
                                        '%Y-%m-%d') + relativedelta(days=+life)
                            # Update the value of the due date
                            res['due_date'] = due_date.strftime('%Y-%m-%d')
        return {'value': res}

    def onchange_due_date(self, cr, uid, ids, emission_date, due_date,
                          payment_term, context=None):
        """
        This function executes when the value of the field due_date changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of credit letter’s IDs
        @param emission_date: Emission date of the effect
        @param due_date: Due date of the effect
        @param payment_term: Indicate if the payment or collection of
        the effect executes by terms
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values or raise Exception
        """
        if context is None:
            context = {}
        # If the effect is a term or an effect without terms
        if payment_term == False:
            if emission_date and due_date:
                # If the emission date is bigger than the due date
                if due_date < emission_date:
                    # Raise Exception
                    raise osv.except_osv(_("Error!"), _("The liquidity date "
                                       "can not be before the emission date."))
        return False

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
            company_obj = self._get_company(cr, uid, company_id, context)
            # If the company has country
            if company_obj.country_id:
                # Get the country ID and the country's name
                dic_country = {'country_company_id': company_obj.country_id.id,
                           'country_company_name': company_obj.country_id.name}
        return dic_country

    def _get_company(self, cr, uid, company_id, context=None):
        """
        This function returns company object belonging to company ID
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param company_id: Company ID
        @param context: A standard dictionary for contextual values
        @return: Company object
        """
        if context is None:
            context = {}
        # Get the company object
        company_obj = self.pool.get('res.company').browse(cr, uid, company_id,
                                                          context)
        return company_obj

    def onchange_company(self, cr, uid, ids, company_id, endorsement_id,
                         context=None):
        """
        This function executes when the value of the field company_id changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param company_id: Company ID
        @param endorsement_id: Endorsement ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        dic_nat = {}
        term = False
        nature = ''
        if 'nature' in context:
            nature = context['nature']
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
            # If the effect is not a term
            if term == False:
                # Get the bank accounts of the company
                comp_bank_account_ids = \
                         self._get_bank_account_ids_by_filter(cr, uid, cfilter,
                                                              context)
                if len(comp_bank_account_ids) > 0:
                    # Get the first bank account
                    dic_nat['company_bank_account_id'] = \
                                                       comp_bank_account_ids[0]
                    # If the nature of the effect is debit
                    # the endorsement corresponds to the company, therefore,
                    # currency is taken of its bank account
                    bank_account_obj = self._get_bank_account(cr, uid,
                                             comp_bank_account_ids[0], context)
                    if nature == 'debit' and bank_account_obj.currency:
                        # Update the currency of the endorsement
                        dic_nat['currency_endorsement'] = \
                                                   bank_account_obj.currency.id
                        if 'currency_endorsement' in dic_nat and \
                                                                endorsement_id:
                            # Prepare the filter to obtain bank accounts of
                            # the endorsement
                            efilter = [('partner_id', '=', endorsement_id),
                                       ('close_account', '=', False),
                                       ('currency', '=',
                                              dic_nat['currency_endorsement'])]
                            # Get the bank accounts of the endorsement
                            end_bank_account_ids = self.\
                              _get_bank_account_ids_by_filter(cr, uid, efilter,
                                                              context)
                            if len(end_bank_account_ids) > 0:
                                # Get the first bank account
                                dic_nat['endorsement_bank_account_id'] =\
                                                        end_bank_account_ids[0]
                            else:
                                # Clear the field
                                dic_nat['endorsement_bank_account_id'] = None
                else:
                    # Clear the field
                    dic_nat['company_bank_account_id'] = None
        return {'value': dic_nat}

    def onchange_company_bank_account(self, cr, uid, ids, bank_account_id,
                                      partner_company_id, endorsement_id,
                                      context=None):
        """
        This function executes when the value of the field
        company_bank_account_id changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param bank_account_id: Company’s bank account ID
        @param partner_company_id: Company’s partner ID
        @param endorsement_id: Endorsement ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        dic_nat = {}
        term = False
        nature = ''
        if 'nature' in context:
            nature = context['nature']
        # If the effect is a term
        if 'payment' in context:
            term = True
        # If the effect is not a term
        if term == False:
            if bank_account_id:
                # Get the bank account object
                bank_account_obj = self._get_bank_account(cr, uid,
                                                      bank_account_id, context)
                escape = False
                if bank_account_obj.partner_id.id != partner_company_id:
                    escape = True
                    # Clear the field
                    dic_nat['company_bank_account_id'] = None
                if escape == False:
                    # If the nature of the effect is debit
                    # the endorsement corresponds to the company, therefore,
                    # currency is taken of its bank account
                    if nature == 'debit' and bank_account_obj.currency:
                        # Update the currency of the endorsement
                        dic_nat['currency_endorsement'] = \
                                                   bank_account_obj.currency.id
                    if 'currency_endorsement' in dic_nat and endorsement_id:
                        # Prepare the filter to obtain bank accounts of
                        # the endorsement
                        efilter = [('partner_id', '=', endorsement_id),
                                   ('close_account', '=', False),
                                   ('currency', '=',
                                              dic_nat['currency_endorsement'])]
                        # Get the bank accounts of the endorsement
                        ebank_account_ids = self.\
                              _get_bank_account_ids_by_filter(cr, uid, efilter,
                                                              context)
                        if len(ebank_account_ids) > 0:
                            # Get the first bank account
                            dic_nat['endorsement_bank_account_id'] =\
                                                           ebank_account_ids[0]
                        else:
                            # Clear the field
                            dic_nat['endorsement_bank_account_id'] = None
        return {'value': dic_nat}

    def onchange_partner(self, cr, uid, ids, company_id, bank_account_id,
                         partner_id, endorsement_id, context=None):
        """
        This function executes when the value of the field partner_id changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param company_id: Company ID
        @param bank_account_id: Company’s bank account ID
        @param partner_id: Partner ID
        @param endorsement_id: Endorsement ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        dic_p = {}
        if context is None:
            context = {}
        term = False
        # If the effect is a term
        if 'payment' in context:
            term = True
        # If the effect is not a term
        if term == False:
            if partner_id:
                # Prepare the filter to obtain bank accounts of partner
                pfilter = [('partner_id', '=', partner_id),
                           ('close_account', '=', False)]
                # Get the partner object
                partner_obj = self._get_partner_by_id(cr, uid, partner_id,
                                                      context)
                if 'nature' in context:
                    nature = context['nature']
                    # If the nature of the effect is debit and
                    # the partner is not a supplier
                    if nature == 'debit' and partner_obj.supplier == False:
                        # Clear the field
                        dic_p['partner_id'] = None
                    # If the nature of the effect is credit and
                    # the partner is not a customer
                    elif nature == 'credit' and partner_obj.customer == False:
                        # Clear the field
                        dic_p['partner_id'] = None
                # If the partner has country
                if partner_obj.country:
                    # Get the country of partner
                    dic_p['partner_country'] = partner_obj.country.name
                if endorsement_id:
                    # If the partner is equal to endorsement
                    if partner_id == endorsement_id:
                        # Clear the following fields
                        dic_p['endorsement_id'] = None
                        dic_p['endorsement_bank_account_id'] = None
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
                                      partner_bank_account_id, endorsement_id,
                                      context=None):
        """
        This function executes when the value of the field
        partner_bank_account_id changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param partner_id: Partner ID
        @param partner_bank_account_id: Partner’s bank account ID
        @param endorsement_id: Endorsement ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        dic_p = {}
        term = False
        # If the effect is a term
        if 'payment' in context:
            term = True
        # If the effect is not a term
        if term == False:
            if partner_bank_account_id:
                # Get the bank accounts of partner
                bank_account_obj = self._get_bank_account(cr, uid,
                                              partner_bank_account_id, context)
                # If the nature of the effect is credit the endorsement
                # corresponds to the customer, therefore,
                # currency is taken of its bank account
                if context['nature'] == 'credit' and bank_account_obj.currency:
                    
                    dic_p['currency_endorsement'] = \
                                                   bank_account_obj.currency.id
                if partner_id:
                    if bank_account_obj.partner_id.id != partner_id:
                        # Clear the field
                        dic_p['partner_bank_account_id'] = None
                    else:
                        if endorsement_id and 'currency_endorsement' in dic_p:
                            # Prepare the filter to obtain bank accounts
                            # of endorsement
                            efilter = [('partner_id', '=', endorsement_id),
                                       ('close_account', '=', False),
                                       ('currency', '=',
                                                dic_p['currency_endorsement'])]
                            # Get the bank accounts of endorsement
                            bank_account_ids = self.\
                              _get_bank_account_ids_by_filter(cr, uid, efilter,
                                                              context)
                            if len(bank_account_ids) > 0:
                                # Get the first bank account
                                dic_p['endorsement_bank_account_id'] =\
                                                            bank_account_ids[0]
                            else:
                                # Clear the field
                                dic_p['endorsement_bank_account_id'] = None
                else:
                    # Clear the field
                    dic_p['partner_bank_account_id'] = None
        return {'value': dic_p}

    def onchange_endorsement(self, cr, uid, ids, company_bank_account_id,
                             partner_bank_account_id, endorsement_id,
                             context=None):
        """
        This function executes when the value of the field
        endorsement_id changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param company_bank_account_id: Company’s bank account ID
        @param partner_bank_account_id: Partner’s bank account ID
        @param endorsement_id: Endorsement ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        dic_p = {}
        if context is None:
            context = {}
        currency = ''
        if endorsement_id:
            # Prepare the filter to obtain bank accounts of endorsement
            efilter = [('partner_id', '=', endorsement_id),
                       ('close_account', '=', False)]
            if context['nature'] == 'credit' and partner_bank_account_id:
                # Get the bank accounts of partner
                bank_acc_p_obj = self._get_bank_account(cr, uid,
                                              partner_bank_account_id, context)
                # If the nature of the effect is credit the endorsement
                # corresponds to the customer, therefore,
                # currency is taken of its bank account
                if bank_acc_p_obj.currency:
                    currency = bank_acc_p_obj.currency.id
            elif context['nature'] == 'debit' and company_bank_account_id:
                # Get the bank accounts of company
                bank_acc_com_obj = self._get_bank_account(cr, uid,
                                              company_bank_account_id, context)
                # If the nature of the effect is debit
                # the endorsement corresponds to the company, therefore,
                # currency is taken of its bank account
                if bank_acc_com_obj.currency:
                    currency = bank_acc_com_obj.currency.id
            # Including the currency in the filter 
            efilter.append(('currency', '=', currency))
            # Get the bank accounts of endorsement
            bank_account_ids = self._get_bank_account_ids_by_filter(cr, uid,
                                                              efilter, context)
            if len(bank_account_ids) > 0:
                # Get the first bank account
                dic_p['endorsement_bank_account_id'] = bank_account_ids[0]
            else:
                # Clear the field
                dic_p['endorsement_bank_account_id'] = None
        return {'value': dic_p}

    def onchange_endorsement_bank_account(self, cr, uid, ids,
                                          endorsement_bank_account_id,
                                          endorsement_id, context=None):
        """
        This function executes when the value of the field
        endorsement_bank_account_id changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param endorsement_bank_account_id: Endorsement’s bank account ID
        @param endorsement_id: Endorsement ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        dic_pba = {}
        if context is None:
            context = {}
        if endorsement_bank_account_id:
            # Get the bank account of endorsement
            bank_account_obj = self._get_bank_account(cr, uid,
                                          endorsement_bank_account_id, context)
            if endorsement_id:
                if bank_account_obj.partner_id.id != endorsement_id:
                    # Clear the field
                    dic_pba['endorsement_bank_account_id'] = None
            else:
                # Clear the field
                dic_pba['endorsement_bank_account_id'] = None
        return {'value': dic_pba}

    def _get_list_ids(self, cr, uid, list_obj, context=None):
        """
        This function returns an IDs list of the objects that pass in the list
        for parameter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param list_obj: List of objects
        @param context: A standard dictionary for contextual values
        @return: List of objects IDs
        """
        if context is None:
            context = {}
        list_ids = []
        # For each object in list
        for obj in list_obj:
            # Get object ID
            list_ids.append(obj.id)
        return list_ids

    def _get_list_df_ids(self, cr, uid, list_obj, context=None):
        """
        This function returns an IDs list in the model df.finance.document
        of the objects that pass in the list for parameter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param list_obj: List of objects
        @param context: A standard dictionary for contextual values
        @return: List of objects IDs
        """
        list_ids = []
        # For each object in list
        for obj in list_obj:
            # Get finance document ID of the object
            list_ids.append(obj.document_id.id)
        return list_ids

    def _delete_items(self, cr, uid, ids, context=None):
        """
        This function returns the list of terms and the list of detail lines
        of the effect that will be eliminated
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: List of terms and the list of detail lines
        """
        list_terms = []
        list_lines = []
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            # If the effect has terms
            if effect_obj.term_ids:
                # For each term object
                for term_obj in effect_obj.term_ids:
                    term = [2, term_obj.id, False]
                    # The term adds to the list of the eliminated
                    list_terms.append(term)
            # If the effect has detail lines
            if effect_obj.line_ids:
                # For each line object
                for line_obj in effect_obj.line_ids:
                    line = [2, line_obj.id, False]
                    # The line adds to the list of the eliminated
                    list_lines.append(line)
        dic_p = {'term_ids': list_terms, 'line_ids': list_lines}
        return dic_p

    def onchange_payment_term(self, cr, uid, ids, payment_term, context=None):
        """
        This function executes when the value of the field payment_term changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param payment_term: Indicate if the payment or collection of
        the effect executes by terms
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        dic_p = {}
        if context is None:
            context = {}
        # If the effect has terms
        if payment_term == True:
            # Delete the terms and the detail lines of the effect
            dic_p = self._delete_items(cr, uid, ids, context=context)
        # If the effect not have terms
        else:
            # Delete the detail lines of the effect
            dic_p = self._delete_items(cr, uid, ids, context=context)
            dic_p['child_ids'] = []
        return {'value': dic_p}

    def onchange_line_ids(self, cr, uid, ids, line_ids, context=None):
        """
        This function executes when the value of the field line_ids changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param line_ids: List of detail lines IDs of the effect
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        fd = self.pool.get('df.finance.document')
        #if type(ids) in [int, long]:
        # Get the effect objects
        effect_objs = self.browse(cr, uid, ids, context=context)
        # Get the list of finance document IDs of the effect
        list_fd_ids = self._get_list_df_ids(cr, uid, effect_objs, context)
        # Calling the method onchange_test_amount from the super
        # (df.finance.document model)
        return fd.onchange_test_amount(cr, uid, list_fd_ids, line_ids,
                                       context=context)

    def revert(self, cr, uid, doc_id, state_from, date, context=None):
        """
        This function reverts the accounting entry that he created in the given
        state
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param doc_id: Finance document ID of the effect
        @param state_from: Current state of the effect
        @param date: Date in which the accounting entry is reverted
        @param context: A standard dictionary for contextual values
        @return: Accounting entry ID
        """
        account_pool = self.pool.get('account.move')
        # Get the last record's ID of the current state in the
        # status historic for the effect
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

    def _get_lines_to_move_effect(self, cr, uid, document, state_from,
                                  state_to, date_revert_move, context=None):
        """
        This function prepare the accounting entry lines
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param document: Finance document object of the effect
        @param state_from: Current state of the effect
        @param state_to: New state of the effect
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
        credit = (document.nature == 'credit')
        debit = (document.nature == 'debit')
        
        # Bank Statement - Processed
        bank_to_proc = (state_from == 'bank_statement' and  \
                                                   state_to == 'processed')
        # Confirmed - Processed
        conf_to_proc = (state_from == 'confirmed' and  \
                                                   state_to == 'processed')
        # Pending - Processed
        pend_to_proc = (state_from == 'pending' and  \
                                                   state_to == 'processed')
        # Returned - Processed
        ret_to_proc = (state_from == 'returned' and \
                                                   state_to == 'processed')
        # Processed - Pending
        proc_to_pend = (state_from == 'processed' and  \
                                                     state_to == 'pending')
        # Processed - Returned
        proc_to_ret = (state_from == 'processed' and  \
                                                    state_to == 'returned')
        # Processed - Confirmed
        proc_to_conf = (state_from == 'processed' and  \
                                                    state_to == 'confirmed')
        # Processed - Bank Statement
        proc_to_bank = (state_from == 'processed' and  \
                                                  state_to == 'bank_statement')
        # Bank Statement Returned - Returned
        bank_r_to_ret = (state_from == 'bank_statement_r' and  \
                                                    state_to == 'returned')
        # Returned - Bank Statement Returned
        ret_to_bank_r = (state_from == 'returned' and \
                                                state_to == 'bank_statement_r')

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
        if (credit and (bank_to_proc or conf_to_proc)):
            # Copy the keys and values of the dictionary move_line_dict
            move_line_debit = move_line_dict.copy()
            # For debit
            move_line_debit['debit'] = document.amount
            move_line_debit['credit'] = 0.0
            # Account of cash in bank
            if journal.default_debit_account_id:
                move_line_debit['account_id'] = journal.\
                                                    default_debit_account_id.id
            # If is not define the default debit account of the journal
            else:
                raise osv.except_osv(_("Error!"), _("You must define the "
                                  "default debit account of the journal."))
            # Add line of accounting entry of debit
            move_data_lines.append(move_line_debit)
        elif (debit and (bank_to_proc or pend_to_proc)):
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
            # Add line of accounting entry of debit
            move_data_lines.append(move_line_credit)
        elif (proc_to_bank or proc_to_ret or bank_r_to_ret or \
             (credit and proc_to_conf) or (debit and proc_to_pend)):
            # Revert the accounting entry of Bank Statement - Processed ::
            # Confirmed - Processed :: Pending - Processed
            state_revert = 'processed'
            move_revert_id = self.revert(cr, uid, doc_id, state_revert,
                                         date_revert_move, context)
            # Add accounting entry ID
            move_data_lines.append({'move_id': move_revert_id})
        elif (ret_to_bank_r or ret_to_proc):
            # Revert the accounting entry of Processed - Returned ::
            # Bank Statement Returned - Returned
            state_revert = 'returned'
            move_revert_id = self.revert(cr, uid, doc_id, state_revert,
                                         date_revert_move, context)
            # Add accounting entry ID
            move_data_lines.append({'move_id': move_revert_id})
        # For each line of the document
        for line in document.line_ids:
            move_line_dict['analytic_account_id'] = line.analytic_id.id
            # If the nature of the document is credit
            if document.nature == 'credit':
                # Draft - Confirmed
                if state_from == 'draft' and state_to == 'confirmed':
                    # Copy the keys and values of the dictionary move_line_dict
                    move_line_debit = move_line_dict.copy()
                    # For debit
                    move_line_debit['debit'] = line.amount
                    move_line_debit['credit'] = 0.0
                    move_line_debit['indicator_id'] = line.indicator_id.id
                    # If the document is short term
                    if short_term:
                        # Short term receivable effect account
                        if partner.property_account_receivable_effects:
                            move_line_debit['account_id'] = partner.\
                                         property_account_receivable_effects.id
                        # If is not define the short term
                        # receivable effect account
                        else:
                            raise osv.except_osv(_("Error!"), _("You must "
                                      "define the receivable effect account."))
                    # If the document is long term
                    else:
                        # Long term receivable effect account
                        if partner.\
                                 property_account_long_term_receivable_effects:
                            move_line_debit['account_id'] = partner.\
                               property_account_long_term_receivable_effects.id
                        # If is not define the long term
                        # receivable effect account
                        else:
                            raise osv.except_osv(_("Error!"), _("You must "
                            "define the long term receivable effect account."))
                    # Add line of accounting entry of debit
                    move_data_lines.append(move_line_debit)

                    # Copy the keys and values of the dictionary move_line_dict
                    move_line_credit = move_line_dict.copy()
                    move_line_credit['debit'] = 0.0
                    # For credit
                    move_line_credit['credit'] = line.amount
                    move_line_credit['indicator_id'] = line.indicator_id.id
                    # If the document is short term
                    if short_term:
                        # Short term receivable account
                        if partner.property_account_receivable:
                            move_line_credit['account_id'] = partner.\
                                                 property_account_receivable.id
                        # If is not define the short term receivable account
                        else:
                            raise osv.except_osv(_("Error!"), _("You must "
                                             "define the receivable account."))
                    # If the document is long term
                    else:
                        # Long term receivable account
                        if partner.property_account_long_term_receivable:
                            move_line_credit['account_id'] = partner.\
                                       property_account_long_term_receivable.id
                        # If is not define the long term receivable account
                        else:
                            raise osv.except_osv(_("Error!"), _("You must "
                                   "define the long term receivable account."))
                    # Add line of accounting entry of credit
                    move_data_lines.append(move_line_credit)
                # Confirmed - Cancelled
                elif state_from == 'confirmed' and state_to == 'cancelled':
                    # Revert the accounting entry of Draft - Confirmed
                    move_revert_id = self.revert(cr, uid, doc_id, state_from,
                                                 date_revert_move, context)
                    # Add accounting entry ID
                    move_data_lines.append({'move_id': move_revert_id})
                # Bank Statement - Processed :: Confirmed - Processed
                elif (state_from == 'bank_statement' and \
                                              state_to == 'processed') or \
                     (state_from == 'confirmed' and \
                                              state_to == 'processed'):
                    # Copy the keys and values of the dictionary move_line_dict
                    move_line_credit = move_line_dict.copy()
                    move_line_credit['debit'] = 0.0
                    # For credit
                    move_line_credit['credit'] = line.amount
                    move_line_credit['indicator_id'] = line.indicator_id.id
                    # If the document is short term
                    if short_term:
                        # Short term receivable effect account
                        if partner.property_account_receivable_effects:
                            move_line_credit['account_id'] = partner.\
                                         property_account_receivable_effects.id
                        # If is not define the short term
                        # receivable effect account
                        else:
                            raise osv.except_osv(_("Error!"), _("You must "
                                      "define the receivable effect account."))
                    # If the document is long term
                    else:
                        # Long term receivable effect account
                        if partner.\
                                 property_account_long_term_receivable_effects:
                            move_line_credit['account_id'] = partner.\
                               property_account_long_term_receivable_effects.id
                        # If is not define the long term
                        # receivable effect account
                        else:
                            raise osv.except_osv(_("Error!"), _("You must "
                            "define the long term receivable effect account."))
                    # Add line of accounting entry of credit
                    move_data_lines.append(move_line_credit)
            # If the nature of the document is debit
            else:
                # Pending of Signature - Pending ::
                # If they are creating terms when the father
                # is in state Pending: Draft - Pending
                if state_from == 'pend_signature' and state_to == 'pending' or\
                   state_from == 'draft' and state_to == 'pending':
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
                            raise osv.except_osv(_("Error!"), _("You must "
                                                "define the payable account."))
                    # If the document is long term
                    else:
                        # Long term payable account
                        if partner.property_account_long_term_payable:
                            move_line_debit['account_id'] = partner.\
                                          property_account_long_term_payable.id
                        # If is not define the long term payable account
                        else:
                            raise osv.except_osv(_("Error!"), _("You must "
                                      "define the long term payable account."))
                    # Add line of accounting entry of debit
                    move_data_lines.append(move_line_debit)

                    # Copy the keys and values of the dictionary move_line_dict
                    move_line_credit = move_line_dict.copy()
                    move_line_credit['debit'] = 0.0
                    # For credit
                    move_line_credit['credit'] = line.amount
                    move_line_credit['indicator_id'] = line.indicator_id.id
                    # If the document is short term
                    if short_term:
                        # Short term payable effect account
                        if partner.property_account_payable_effects:
                            move_line_credit['account_id'] = partner.\
                                            property_account_payable_effects.id
                        # If is not define the short term
                        # payable effect account
                        else:
                            raise osv.except_osv(_("Error!"), _("You must "
                                         "define the payable effect account."))
                    # If the document is long term
                    else:
                        # Long term payable effect account
                        if partner.property_account_long_term_payable_effects:
                            move_line_credit['account_id'] = partner.\
                                  property_account_long_term_payable_effects.id
                        # If is not define the long term payable effect account
                        else:
                            raise osv.except_osv(_("Error!"), _("You must "
                               "define the long term payable effect account."))
                    # Add line of accounting entry of credit
                    move_data_lines.append(move_line_credit)
                # Pending - Cancelled :: Pending - Expired
                elif (state_from == 'pending' and \
                                                  state_to == 'cancelled') or \
                     (state_from == 'pending' and \
                                                  state_to == 'expired'):
                    # Revert the accounting entry of
                    # Pending of Signature - Pending :: Draft - Pending
                    move_revert_id = self.revert(cr, uid, doc_id, state_from,
                                                 date_revert_move, context)
                    # Add accounting entry ID
                    move_data_lines.append({'move_id': move_revert_id})

                # Pending - Processed :: Bank Statement - Processed
                elif (state_from == 'pending' and \
                                              state_to == 'processed') or \
                     (state_from == 'bank_statement' and \
                                              state_to == 'processed'):
                    # Copy the keys and values of the dictionary move_line_dict
                    move_line_debit = move_line_dict.copy()
                    # For debit
                    move_line_debit['debit'] = line.amount
                    move_line_debit['credit'] = 0.0
                    move_line_debit['indicator_id'] = line.indicator_id.id
                    # If the document is short term
                    if short_term:
                        # Short term payable effect account
                        if partner.property_account_payable_effects:
                            move_line_debit['account_id'] = partner.\
                                            property_account_payable_effects.id
                        # If is not define the short term
                        # payable effect account
                        else:
                            raise osv.except_osv(_("Error!"), _("You must "
                                         "define the payable effect account."))
                    # If the document is long term
                    else:
                        # Long term payable effect account
                        if partner.property_account_long_term_payable_effects:
                            move_line_debit['account_id'] = partner.\
                                  property_account_long_term_payable_effects.id
                        # If is not define the long term payable effect account
                        else:
                            raise osv.except_osv(_("Error!"), _("You must "
                               "define the long term payable effect account."))
                    # Add line of accounting entry of debit      
                    move_data_lines.append(move_line_debit)

        return move_data_lines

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

    def _get_last_term_id(self, cr, uid, ids, context=None):
        """
        This function returns the last term ID of the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effect’s IDs
        @param context: A standard dictionary for contextual values
        @return: Term ID
        """
        if context is None:
            context = {}
        list_ids = self.search(cr, uid, [('parent_effect_id', '=', ids)],
                               order='due_date DESC', context=context)
        return list_ids[0]

    def _get_terms_in_state(self, cr, uid, ids, state, context=None):
        """
        This function return the list of IDs of the effect's terms 
        given his current state
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effect’s IDs
        @param state: State of the effect's terms
        @param context: A standard dictionary for contextual values
        @return: List of effect's terms IDs
        """
        if context is None:
            context = {}
        list_ids = self.search(cr, uid, [('parent_effect_id', '=', ids),
                                         ('state', '=', state)],
                               order='id ASC', context=context)
        return list_ids

    def _get_last_state_hist_id(self, cr, uid, doc_id, state, context=None):
        """
        This function returns the last record's ID of the given state in the
        status historic for the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param doc_id: Finance document ID of the effect
        @param state: State of the effect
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

    _columns = {
            'document_id':
                fields.many2one('df.finance.document', required=False,
                                ondelete="cascade"),
            # Prognostic payment method
            'prognostic_payment_method_id':
                fields.many2one('df.finance.document.category',
                                'Prognostic payment method',
                                required=False, readonly=True,
                                help="Indicates the type of financial document"
                     " that will be used for the collection or payment if this"
                        " does not take place through the effect in question.",
                                states={'draft': [('readonly', False)]}),
            # Endorsed or not
            'endorsed':
                fields.boolean('Endorsed', readonly=True,
                         help="Defines whether the effect is endorsed or not.",
                               states={'draft': [('readonly', False)]}),
            # Endorsement
            'endorsement_id':
                fields.many2one('res.partner', 'Endorsement', readonly=True,
                                help="Refers to the partner which is the " +\
                                "endorsement of the effect.",
                                states={'draft': [('readonly', False)]}),
             # Endorsement bank account
            'endorsement_bank_account_id':
                fields.many2one('res.partner.bank', 'Endorsement bank account',
                                readonly=True, help="Endorsement bank account",
                                states={'draft': [('readonly', False)]}),
            # Indicate if the effect collects or pay by terms
            'payment_term':
                fields.boolean('Payment term', help="If you select this option"
                                " the collection or payment of the effect "
                                "will be made by terms."),
            # Parent of the effect
            'parent_effect_id':
                    fields.many2one('df.treasury.effect', 'Parent effect'),
            # List of terms of the effect
            'term_ids':
                    fields.one2many('df.treasury.effect', 'parent_effect_id',
                                    'Terms', ondelete='cascade'),
            # Indicate if the effect is financed
            'financing':
                    fields.boolean('Financing', readonly=True,
                                   states={'draft': [('readonly', False)]}),
            # Indicate the nature of the effect  
            'nature_effect':
                    fields.char(string='Nature effect', size=64,
                                store=False, invisible=True),
            # Indicate if the button Processed shows or hide
            'hidden_btn_processed':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hidden button processed', multi="show_btn_form"),
            # Indicate if the button Returned shows or hide
            'hidden_btn_returned':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button returned", multi="show_btn_form"),
            # Indicate if the button Confirmed shows or hide
            'hidden_btn_confirmed':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button confirmed", multi="show_btn_form"),
            # Indicate if the button Pending shows or hide
            'hidden_btn_pending':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button pending", multi="show_btn_form"),
            # Indicate if the button Expired shows or hide
            'hidden_btn_expired':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button expired", multi="show_btn_form"),
            # Indicate if the button Cancelled shows or hide
            'hidden_btn_cancelled':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button cancelled", multi="show_btn_form"),
            # Indicate if the button Annulled shows or hide
            'hidden_btn_annulled':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button annulled", multi="show_btn_form"),
            # Indicate if the button Pending of Signature shows or hide
            'hidden_btn_pend_signature':
                fields.function(_hidden_button_form, type='boolean',
                 string="Hidden button pend_signature", multi="show_btn_form"),
            # Indicate the currency of the endorsement
            'currency_endorsement':
                fields.function(_currency_endorsement_compute, type='integer',
                 string="Currency endorsement"),
    }

    def _sync_lines_effect(self, cr, uid, ids, context=None):
        """
        This function synchronizes the detail lines of detail of the terms
        with the detail lines of the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effect’s IDs
        @param context: A standard dictionary for contextual values
        @return: ----
        """
        if context is None:
            context = {}
        if sync_lines_mutex.acquire(False):
            try:
                if isinstance(ids, (int, long)):
                    ids = [ids]
                for effect_obj in self.browse(cr, uid, ids, context=context):
                    payment_term = effect_obj.payment_term
                    # If the effect has terms
                    if payment_term == True:
                        # Obtain currently lines of the effect
                        current_lines = []
                        if len(effect_obj.line_ids):
                            # For all detail lines of the effect
                            for line in effect_obj.line_ids:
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
                        # Compute term'lines from effect
                        term_lines = {}
                        # If the effect has terms
                        if len(effect_obj.term_ids):
                            # For all terms of the effect
                            for term in effect_obj.term_ids:
                                # If the term has detail lines
                                if len(term.line_ids):
                                    # For all detail lines of the term
                                    for line in term.line_ids:
                                        # If the detail line has 
                                        # analytical account
                                        if line.analytic_id:
                                            # If the combination of the line
                                            # indicator - analytical account
                                            # not exists in dict term_lines
                                            if not (line.indicator_id.id,
                                                    line.analytic_id.id) in \
                                                    term_lines.keys():
                                                # Add the combination + amount
                                                term_lines.setdefault((line.\
                                                              indicator_id.id,
                                                        line.analytic_id.id),
                                                                line.amount)
                                            # If the combination of the line
                                            # indicator - analytical account
                                            # exists in dict term_lines 
                                            else:
                                                # Compute the amount for
                                                # the combination
                                                term_lines[(line.\
                                                        indicator_id.id,
                                                        line.analytic_id.id)] \
                                                        += line.amount
                                        # If the detail line not has
                                        # analytical account
                                        else:
                                            # If the indicator of the line
                                            # not exists in dict term_lines
                                            if not (line.indicator_id.id,
                                                    False) in \
                                                    term_lines.keys():
                                                # Add the combination + amount
                                                term_lines.setdefault((line.\
                                                              indicator_id.id,
                                                              False),
                                                              line.amount)
                                            # If the indicator of the line
                                            # exists in dict term_lines
                                            else:
                                                # Compute the amount for
                                                # the indicator
                                                term_lines[(line.\
                                                        indicator_id.id,
                                                        False)] += line.amount
                        # Prepare for synchronization
                        lines = []
                        # Remove lines that are not in dict term_lines
                        lines.extend([(2, line[0]) for line in \
                                      filter(lambda l: not (l[1], l[2]) in \
                                        term_lines.keys(), current_lines)])
                        # Update lines that are in dict term_lines
                        lines.extend([(1, line[0],
                                       {'indicator_id': line[1],
                                        'analytic_id': line[2],
                                    'amount': term_lines[(line[1], line[2])]})
                                    for line in filter(lambda l: (l[1], l[2]) \
                                        in term_lines.keys(), current_lines)])
                        # Retrieve indicator of each line for compare again
                        line_indicators = \
                                 [(line[1], line[2]) for line in current_lines]
                        # Add term lines that has not been founded in lines
                        lines.extend([(0, 0, {'indicator_id': line[0][0],
                                              'analytic_id': line[0][1],
                                              'amount': line[1]})
                                    for line in filter(lambda l: not l[0] \
                                                        in line_indicators,
                                            term_lines.iteritems())])
                        # Update detail lines of the effect
                        self.write(cr, uid, effect_obj.id, {'line_ids': lines},
                                   context=context)
            finally:
                sync_lines_mutex.release()

    def _generate_term_code(self, cr, uid, context=None):
        """
        This function assign the code of the term automatically when
        the term creates
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Code of the term
        """
        if context is None:
            context = {}
        code = 0
        if 'cod' in context and 'nature' in context:
            # If the nature of the effect is credit
            if context['nature'] == 'credit':
                if context['cod'] != False:
                    # Code of the term = Code of the effect parent + '-' + inc 
                    code = context['cod'] + '-'
        return code

    def _get_type(self, cr, uid, context=None):
        """
        This function assign the category of the effect automatically when
        the effect creates
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Name of the category of the effect
        """
        if context is None:
            context = {}
        type_doc = 0
        if 'type_doc' in context:
            # Get the category of the effect from the context
            type_doc = context['type_doc']
        else:
            if 'type' in context and 'nature' in context:
                # Get the category of the effect by type and nature
                id_list = self._get_category(cr, uid, context['type'],
                                             context['nature'], context)
                if len(id_list) > 0:
                    type_doc = id_list[0]
        return type_doc

    def _update_emission_date(self, cr, uid, context=None):
        """
        This function assign the emission date of the effect automatically when
        the effect creates
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Emission date of the effect
        """
        if context is None:
            context = {}
        # Get the current day
        today = datetime.strftime(datetime.today(), '%Y-%m-%d')
        if 'emis_dt' in context:
            if context['emis_dt'] != False:
                # Get the emission date of the term from the context
                today = context['emis_dt']
        return today

    def _check_due_date(self, cr, uid, ids, context=None):
        """
        This function verifies that the liquidity date is not before
        the emission date
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True if the code is unique, False otherwise
        """
        if context is None:
            context = {}
        # Get the effect object
        effect_obj = self.browse(cr, uid, ids[0], context=context)
        # If the effect does not have terms
        if effect_obj.payment_term == False:
            # If the effect has due date
            if effect_obj.due_date:
                # If the due date of the effect is before the emission date
                if effect_obj.due_date < effect_obj.emission_date:
                    return False
                # If the due date of the effect is not before the emission date
                else:
                    return True
        return True

    def _check_due_date_in_list(self, cr, uid, term_objs, date, term_id,
                                context=None):
        """
        This function verifies if the date that goes by for parameter is all
        the same on the due date of any one of the terms of the list that
        passes for parameter 
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param term_objs: List of terms objects
        @param date: Date of the term to compare
        @param term_id: Term ID to compare
        @param context: A standard dictionary for contextual values
        @return: True or False
        """
        if context is None:
            context = {}
        check = True
        # For each term object
        for term_obj in term_objs:
            # If term is not the same
            if term_obj.id != term_id:
                if date != False:
                    # If the due date of the term is all the same on the date
                    # that passes for parameter
                    if date == term_obj.due_date:
                        return False
        return check

    def _check_due_date_in_terms(self, cr, uid, ids, context=None):
        """
        This function verifies that the liquidity dates of the terms of the
        effect are not equal
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or False
        """
        if context is None:
            context = {}
        check = True
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            # If the effect has terms
            if effect_obj.term_ids:
                # For each term object
                for term_obj in effect_obj.term_ids:
                    # Verify if the due date of the term is equal to the one
                    # to another term
                    check = self._check_due_date_in_list(cr, uid,
                             term_obj.term_ids, term_obj.due_date, term_obj.id,
                             context=context)
                    if check == False:
                        return check
        return check

    def _check_cross_reference_id(self, cr, uid, ids, context=None):
        """
        This function verifies that in the list of cross references of an
        effect it not find the own effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or False
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            # If the effect has cross references
            if effect_obj.cross_reference_ids:
                # For each cross reference object
                for cross_reference_id in effect_obj.cross_reference_ids:
                    # If the effect has parent
                    if effect_obj.parent_effect_id:
                        # If the effect ID is different than its
                        # cross reference ID and its parent ID
                        if effect_obj.document_id.id != cross_reference_id.id \
                           and effect_obj.document_id.id != \
                                                effect_obj.parent_effect_id.id:
                            return True
                        else:
                            return False
                    # If the cross reference ID is different to effect ID
                    elif effect_obj.document_id.id != cross_reference_id.id:
                        return True
                    else:
                        return False
        return True

    def _check_child_ids(self, cr, uid, ids, context=None):
        """
        This function verifies that in the list of children of an effect
        it not find the own effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or False
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            # If the effect has children
            if effect_obj.child_ids:
                # For each child object
                for child_obj in effect_obj.child_ids:
                    # If the effect has parent
                    if effect_obj.parent_effect_id:
                        # If the effect ID is different than its child ID and
                        # its parent ID
                        if effect_obj.document_id.id != child_obj.id and\
                           effect_obj.document_id.id != \
                                                effect_obj.parent_effect_id.id:
                            return True
                        else:
                            return False
                    # If the child ID is different to effect ID
                    elif effect_obj.document_id.id != child_obj.id:
                        return True
                    else:
                        return False
        return True

#    def _check_code_uniq(self, cr, uid, ids, context=None):
#        """
#        This function verifies that the code of the effect be unique
#        @param self: The object pointer
#        @param cr: The current row, from the database cursor
#        @param uid: The current user’s ID for security checks
#        @param ids: List of effects IDs
#        @param context: A standard dictionary for contextual values
#        @return: True if the code is unique, False otherwise
#        """
#        if context is None:
#            context = {}
#        # For each effect object
#        for effect_obj in self.browse(cr, uid, ids, context=context):
#            # If the effect has code
#            if effect_obj.code:
#                # Get the effects IDs with same code
#                effect_ids = self.search(cr, uid, [('id', '!=', effect_obj.id),
#                                               ('code', '=', effect_obj.code),
#                                               ('company_id', '=', effect_obj.company_id)],
#                                               context=context)
#                # If the code of the effect is not unique
#                if effect_ids:
#                    return False
#                # If the code of the effect is unique
#                else:
#                    return True
#        return True

    _constraints = [
                     (_check_due_date_in_terms,
                      "Error! Liquidity dates of terms can not be equal.",
                     ['due_date']),
                     (_check_due_date,
                      "Error! The liquidity date can not be before " +
                      "the emission date.",
                     ['due_date']),
                     (_check_cross_reference_id,
                     "Error! A document cannot be referenced to the same or a"
                     " document with terms",
                     ['cross_reference_ids']),
                     (_check_child_ids,
                     "Error! A document cannot be referenced to the same or a"
                     " document with terms",
                     ['child_ids']),
#                     (_check_code_uniq,
#                     "Error! The code must be unique.",
#                     ['code']),

    ]
    _defaults = {
        'state': lambda *a: 'draft',
        'endorsed': lambda self, cr, uid, context=None: context['end'] if
                                                    context and 'end' in
                                                    context else 0,
        'endorsement_id': lambda self, cr, uid, context=None:
                                   context['end_id'] if context and 'end_id' in
                                                    context else 0,
        'endorsement_bank_account_id': lambda self, cr, uid, context=None:
                                   context['cb_end'] if context and 'cb_end' in
                                                    context else 0,
        'code': _generate_term_code,
        'type_id': _get_type,
        'partner_id': lambda self, cr, uid, context=None: context['pr'] if
                                            context and 'pr' in context else 0,
        'partner_bank_account_id': lambda self, cr, uid, context=None:
                                    context['cb_pr'] if context and 'cb_pr' in
                                                    context else 0,
        'lot': lambda self, cr, uid, context=None:
                                    context['lot'] if context and 'lot' in
                                                    context else '',
        'financing': lambda self, cr, uid, context=None:
                                    context['finan'] if context and 'finan' in
                                                    context else False,
        'emission_date': _update_emission_date,
        'date_of_receipt': _update_emission_date,
        'delivery_date': _update_emission_date,
        'nature_effect': lambda self, cr, uid, context=None:
                                   context['nature'] if context and 'nature' in
                                                    context else '',
        'partner_country': lambda self, cr, uid, context=None:
                                   context['cp'] if context and 'cp' in
                                                    context else '',
    }

    def _update_vals(self, cr, uid, ids, vals, context=None):
        """
        This function updates the field values of the dictionary 'vals' with
        field values of the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param vals: A dictionary of field values
        @param context: A standard dictionary for contextual values
        @return: ----
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            # Get the following fields values of the effect
            lot = effect_obj.lot
            comp_bc_id = effect_obj.company_bank_account_id.id
            type_id = effect_obj.type_id.id
            partner_id = effect_obj.partner_id.id
            partner_bc_id = effect_obj.partner_bank_account_id.id
            endorsed = effect_obj.endorsed
            endorsement_id = effect_obj.endorsement_id.id
            end_bc_id = effect_obj.endorsement_bank_account_id.id
            # Update fields values in the dictionary vals
            vals['lot'] = lot
            vals['company_bank_account_id'] = comp_bc_id
            vals['type_id'] = type_id
            vals['partner_id'] = partner_id
            vals['partner_bank_account_id'] = partner_bc_id
            vals['endorsed'] = endorsed
            vals['endorsement_id'] = endorsement_id
            vals['endorsement_bank_account_id'] = end_bc_id
        return vals

    def _update_terms(self, cr, uid, ids, context=None):
        """
        This function updates the terms's state of the effect and creates the
        the corresponding record in the status historic
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param vals: A dictionary of field values
        @param context: A standard dictionary for contextual values
        @return: ----
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            # If the effect has terms
            if effect_obj.term_ids:
                # Updates the field values of the dictionary 'vals' with
                # field values of the effect
                vals = self._update_vals(cr, uid, ids, {}, context=context)
                # For each term object
                for term_obj in effect_obj.term_ids:
                    update = False
                    # If the effect's state is Pending of Signature and
                    # the state of his term is Draft
                    if effect_obj.state == 'pend_signature' and \
                                                     term_obj.state == 'draft':
                        update = True
                        # The state of the term updates to Pending of Signature
                        vals['state'] = 'pend_signature'
                        vals['status_bar'] = 'pend_signature'
                    # If the effect's state is Confirmed and
                    # the state of his term is Draft
                    if effect_obj.state == 'confirmed' and \
                                                     term_obj.state == 'draft':
                        update = True
                        # The state of the term updates to Confirmed
                        vals['state'] = 'confirmed'
                        vals['status_bar'] = 'confirmed'
                    # If the effect's state is Pending and
                    # the state of his term is Draft
                    elif effect_obj.state == 'pending' and \
                                                     term_obj.state == 'draft':
                        update = True
                        # The state of the term updates to Pending
                        vals['state'] = 'pending'
                        vals['status_bar'] = 'pending'
                    # If some state was updated
                    if update:
                        # Prepare data of the status historic
                        date = effect_obj.emission_date
                        observations = effect_obj.description
                        doc_id = term_obj.document_id.id
                        # Creates record in the status historic
                        state_hist_id = self._create_status_history(cr, uid,
                                                   doc_id, vals['state'], date,
                                                 observations, context=context)
                        # Updates state of the term
                        self.write(cr, uid, [term_obj.id], vals,
                                   context=context)
                        # If the effect's state is Confirmed or Pending
                        if effect_obj.state in ['confirmed', 'pending']:
                            # Creates the accounting entry
                            self.df_create_account_move(cr, uid, ids,
                                          term_obj.document_id, term_obj.state,
                                                effect_obj.state, doc_id, date,
                                                        state_hist_id, context)

    def _update_due_date(self, cr, uid, ids, vals, context=None):
        """
        This function updates the due date of the effect with terms
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param vals: A dictionary of field values
        @param context: A standard dictionary for contextual values
        @return: ----
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            # If the effect has terms
            if effect_obj.term_ids:
                # Get the the last term ID of the effect
                term_id = self._get_last_term_id(cr, uid, effect_obj.id,
                                                 context=context)
                # Get the term object
                term_obj = self.browse(cr, uid, term_id, context=context)
                # Update the due date of the effect with the due date of the
                # last term
                vals['due_date'] = term_obj.due_date
        return vals

    def _update_code_terms(self, cr, uid, ids, context=None):
        """
        This function updates the code of the terms of the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: ----
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            # If the effect has terms
            if effect_obj.term_ids:
                inc = 0
                # Get the last term with assigned code of the effect
                last_term_id = self.search(cr, uid,
                                     [('parent_effect_id', '=', effect_obj.id),
                                      ('code', '!=', False)],
                               order='due_date DESC', limit=1, context=context)
                # If the term with assigned code does not exist
                if not last_term_id:
                    # Get the list of the terms IDs of the effect
                    new_term_ids = self.search(cr, uid,
                                    [('parent_effect_id', '=', effect_obj.id)],
                                      order='due_date ASC')
                    # For each term object
                    for new_term in self.browse(cr, uid, new_term_ids):
                        # If the effect parent has code
                        if effect_obj.code != False:
                            parent_code = effect_obj.code + '-'
                            # Update the increment
                            inc += 1
                            # Term's code = Effect parent code + '-' + inc
                            code = parent_code + str(inc)
                            # Update code of the term
                            self.write(cr, uid, [new_term.id],
                                       {'code': code}, context=context)
                # If a term with assigned code exists
                else:
                    # Get the last term object
                    last_term = self.browse(cr, uid, last_term_id[0],
                                            context=context)
                    # Dividing the code of the last term for the '-'
                    list_cad = last_term.code.split('-')
                    # Get the increment of the code
                    var_inc = list_cad[len(list_cad) - 1]
                    inc = eval(var_inc)
                    # Get the list of terms IDs of the effect that do not have
                    # assigned code, organised upwardly by the date due
                    new_term_ids = self.search(cr, uid,
                                     [('parent_effect_id', '=', effect_obj.id),
                                      ('code', '=', False)],
                                      order='due_date ASC')
                    # For each term object
                    for term_obj in self.browse(cr, uid, new_term_ids,
                                                context=context):
                        # If the due date of the term is lower or equal on
                        # the due date of the last term
                        if term_obj.due_date <= last_term.due_date:
                            # Raise Exception
                            raise osv.except_osv(_("Error!"),
                                  _("The liquidity date of new term must "
                                    "be greater than the liquidity date of"
                                    " the last term."))
                        # If the due date of the term is not lower or equal on
                        # the due date of the last term
                        else:
                            # Update the increment
                            inc += 1
                            code = effect_obj.code + '-' + str(inc)
                            # Update code of the term
                            self.write(cr, uid, [term_obj.id], {'code': code},
                                       context=context)

    def create(self, cr, uid, vals, context=None):
        """
        Create a new record for the model df.treasury.effect
        The values for the new record are initialized using the `vals`
        argument, and if necessary the result of `default_get()`.
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param vals: A dictionary of field values for new record
        @param context: A standard dictionary for contextual values
        @return: Id of new effect created
        """
        if context is None:
            context = {}
        no_function = ''
        if vals.get('due_date', False) == False:
            if vals.get('emission_date', False):
                if 'payment_term' in vals:
                    # Update the due date of the effect
                    due_date = self.onchange_emission_date(cr, uid, [],
                                                       vals['emission_date'],
                                                       vals['payment_term'],
                                          context=context)['value']['due_date']
                    vals['due_date'] = due_date
        if 'parent_effect_id' in vals:
            # Update the parent ID of the effect
            vals['parent_id'] = vals['parent_effect_id'] and \
                                self.browse(cr, uid, vals['parent_effect_id'],
                                    context=context).document_id.id or False
            # Getting out key 'no_store_function' of the context so they
            # execute functions
            no_function = context.pop('no_store_function', False)
        # Calling the method create of the super (df.finance.document model)
        id_new = super(df_treasury_effect, self).create(cr, uid, vals,
                                                        context=context)
        # Get the effect object
        effect = self.browse(cr, uid, id_new, context=context)
        payment_term = effect.payment_term
        # Verifies that there is at least one detail line in the effect
        self._check_lines(cr, uid, payment_term, effect.line_ids,
                          context=context)
        # Get the list of terms IDs of the effect
        list_term_ids = self._get_list_ids(cr, uid, effect.term_ids,
                                           context=context)
        # Verifies that there is at least two term items in the effect
        self._check_terms(cr, uid, payment_term, list_term_ids,
                          context=context)
        # Synchronize detail lines of terms with detail lines of the effect
        self._sync_lines_effect(cr, uid, id_new, context=context)
        # Updates the code of the terms of the effect
        self._update_code_terms(cr, uid, [id_new], context=context)
        if no_function != '':
            # Update the key 'no_store_function' of the context
            context.setdefault('no_store_function', no_function)
        return id_new

    def write(self, cr, uid, ids, vals, context=None):
        """
        Update records with given ids with the given field values
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param vals: A dictionary of field values to update
        @param context: A standard dictionary for contextual values
        @return: True or raise Exception
        """
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        payment_term = ''
        list_term = False
        if vals.get('due_date', False) == False:
            if vals.get('emission_date', False):
                payment = ''
                if 'payment_term' in vals:
                    payment = vals['payment_term']
                # Update the due date of the effect
                due_date = self.onchange_emission_date(cr, uid, ids,
                                                       vals['emission_date'],
                                                       payment,
                                          context=context)['value']['due_date']
                vals['due_date'] = due_date
        # If the effect has terms
        if 'term_ids' in vals:
            list_term = True
            # Verifies that they cannot create or eliminating terms
            # from the effect in determined states
            self._check_create_or_unlik_term(cr, uid, vals['term_ids'], ids[0],
                                             context=context)
        # If the effect has terms, updates the due date of the effect with the
        # due date of his last term
        vals = self._update_due_date(cr, uid, ids, vals, context=context)
        # Calling the method write of the super (df.finance.document model)
        result = super(df_treasury_effect, self).write(cr, uid, ids, vals,
                                                       context=context)
        # If the effect has terms, updates the code of the terms of the effect
        self._update_code_terms(cr, uid, ids, context=context)
        # Updates the terms's state of the effect and creates the
        # the corresponding record in the status historic
        self._update_terms(cr, uid, ids, context=context)
        # If terms have been modifier in the effect
        if list_term == True:
            # For each effect object
            for effect_obj in self.browse(cr, uid, ids, context=context):
                payment_term = effect_obj.payment_term
                # Verifies that there is at least one detail line in the effect
                self._check_lines(cr, uid, payment_term, effect_obj.line_ids,
                                  context=context)
                # Verifies that there is at least two term items in the effect
                self._check_terms(cr, uid, payment_term, effect_obj.term_ids,
                                  context=context)
                # Synchronize detail lines of terms with detail lines
                #of the effect
                self._sync_lines_effect(cr, uid, ids, context=context)
        elif 'line_ids' in vals:
            # For each effect object
            for effect_obj in self.browse(cr, uid, ids, context=context):
                payment_term = effect_obj.payment_term
                # Verifies that there is at least one detail line in the effect
                self._check_lines(cr, uid, payment_term, effect_obj.line_ids,
                                  context=context)

        return result

    def unlink(self, cr, uid, ids, context=None):
        """
        This function deletes effects and theirs children (terms)
        in finance document and effect model
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        """
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            # Get the finance document IDs of effect
            document_ids = [effect_obj.document_id.id]
            # If the effect has terms
            if effect_obj.term_ids:
                # Get the IDs list in the model df.finance.document
                # of the terms
                document_ids.extend(self._get_list_df_ids(cr, uid,
                                         effect_obj.term_ids, context=context))
            # Removing effects and their children in df.finance.document model 
            self.pool.get('df.finance.document').unlink(cr, uid, document_ids,
                                                        context=context)
        # Calling the method unlink of the super (df.finance.document model)
        return super(df_treasury_effect, self).unlink(cr, uid, ids,
                                                      context=context)

    def _get_description_partner(self, cr, uid, view_type, context=None):
        """
        If the view is form this function returns the description of the
        separator of the the data of the partner; if the view is tree or search
        returns the description of the field partner
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param view_type: Type of the view (tree, form, search)
        @param context: A standard dictionary for contextual values
        @return: Description of the separator or description of the field
        partner
        """
        partner_string = ''
        if 'nature' in context:
            nature = context['nature']
            # If the view is form
            if view_type == 'form':
                # If the nature of the effect is debit
                if nature == 'debit':
                    partner_string = _('Supplier information')
                # If the nature of the effect is credit
                elif nature == 'credit':
                    partner_string = _('Customer information')
            # If the view is tree or search
            else:
                # If the nature of the effect is debit
                if nature == 'debit':
                    partner_string = _('Supplier')
                # If the nature of the effect is credit
                elif nature == 'credit':
                    partner_string = _('Customer')
        return partner_string
    
    def _get_description_type_effect(self, cr, uid, view_type, context=None):
        """
        This function returns the title of the view in dependence of his type
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param view_type: Type of the view (tree, form, search)
        @param context: A standard dictionary for contextual values
        @return: Title of the view
        """
        type_effect = ''
        type_doc = context.get('type', ' ')
        # If the view is form
        if view_type == 'form':
            # If the type of the effect is change letter
            if type_doc == 'change_letter':
                type_effect = _("Change letter")
            # If the type of the effect is be payment
            elif type_doc == 'be_payment':
                type_effect = _("Be payment")
        # If the view is tree or search
        else:
            # If the type of the effect is change letter
            if type_doc == 'change_letter':
                type_effect = _("Change letters")
            # If the type of the effect is be payment
            elif type_doc == 'be_payment':
                type_effect = _("Be payments")
                
        return type_effect

    def _get_domain_partner(self, cr, uid, domain_partner, context=None):
        """
        This function update the domain of the field partner_id
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param domain_partner: Domain of the field partner_id
        @param context: A standard dictionary for contextual values
        @return: Domain of the field partner_id
        partner
        """
        if 'nature' in context:
            nature = context['nature']
            # If the nature of the effect is debit
            if nature == 'debit':
                # Update the domain of the field partner_id
                domain_partner.append(('supplier', '=', True))
            # If the nature of the effect is credit
            elif nature == 'credit':
                # Update the domain of the field partner_id
                domain_partner.append(('customer', '=', True))
        return domain_partner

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
        # Prepare the domain for the category of the effect
        domain_type = [('type', '=', context.get('type', ' ')),
                       ('nature', '=', context.get('nature', ' '))]
        # Prepare the domain for the partner of the effect
        domain_partner = [('id', '<>', user_obj.company_id.partner_id.id)]
        # Prepare the domain for the company bank account of the effect
        domain_company_bank_account = [('partner_id', '=',
                                           user_obj.company_id.partner_id.id),
                                       ('close_account', '=', False)]
        # Update the domain of the field partner_id
        domain_partner = self._get_domain_partner(cr, uid, domain_partner,
                                                  context)
        res = {'domain_type': domain_type, 'domain_partner': domain_partner,
               'domain_company_bank_account': domain_company_bank_account}
        return res

    def _get_obj_filters(self, cr, uid, model, domain, context=None):
        """
        This function returns the list of tuples for the model applying the
        domain that pass for parameter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param model: Model of the document
        @param domain: Domain of the document
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        obj_ids = []
        obj_pool = self.pool.get(model)
        # Get the list of IDs of the document
        list_ids = obj_pool.search(cr, uid, domain)
        # For each object
        for obj in obj_pool.browse(cr, uid, list_ids):
            # Calling the method 'name_get' of the object and adding the
            # resulting tuples to the list
            obj_ids.extend(obj.name_get(context=context))
        return obj_ids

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
        nature = ''
        if 'nature' in context:
            nature = context['nature']
        # If the effect is a term
        if 'payment' in context:
            # Not editing the following attributes
            fields_list = ["//field[@name='company_id']",
                           "//field[@name='company_bank_account_id']",
                           "//field[@name='type_id']",
                           "//field[@name='emission_date']",
                           "//field[@name='partner_id']",
                           "//field[@name='partner_bank_account_id']",
                           "//field[@name='endorsed']",
                           "//field[@name='endorsement_id']",
                           "//field[@name='endorsement_bank_account_id']",
                           "//field[@name='financing']",
                           "//field[@name='lot']"]
            # Update the title of the view of the term
            doc.attrib['string'] = _("Term - ") + doc.attrib['string']
            # If the nature of the effect is credit
            if nature == 'credit':
                # Not editing the field code
                fields_list.append("//field[@name='code']")
            for field in fields_list:
                nodes = doc.xpath(field)
                for node in nodes:
                    node.set('readonly', "True")
                    orm.setup_modifiers(node, None, context=context,
                                        in_tree_view=False)
        return doc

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
        res = super(df_treasury_effect, self).fields_view_get(cr, user,
                 view_id, view_type, context, toolbar=toolbar, submenu=submenu)
        if view_type == 'tree':
            doc = etree.XML(res['arch'])
            # Get the description of the field partner_id
            partner_string = self._get_description_partner(cr, user, view_type,
                                                           context)
            # Get the title of the view
            type_effect = self._get_description_type_effect(cr, user,
                                                            view_type, context)
            # Update the title of the view
            doc.attrib['string'] = type_effect
            # Update the string of the field partner_id
            nodes = doc.xpath("//field[@name='partner_id']")
            for node in nodes:
                node.set('string', partner_string)
                orm.setup_modifiers(node, None, context=context,
                                            in_tree_view=False)
            res['arch'] = etree.tostring(doc)
        if view_type == 'form':
            doc = etree.XML(res['arch'])
            # Get the description of the separator of the data of the partner
            partner_string = self._get_description_partner(cr, user, view_type,
                                                           context)
            # Get the title of the view
            type_effect = self._get_description_type_effect(cr, user,
                                                            view_type, context)
            # Update the title of the view
            doc.attrib['string'] = type_effect
            # Update the string of the separator of the data of the partner
            seps = doc.xpath("//separator[@string='Partner information']")
            for sep in seps:
                sep.set('string', partner_string)

            prognostic_method = ''
            nature_doc = context.get('nature', ' ')
            # If the nature of the effect is credit
            if nature_doc == 'credit':
                # Get the descripcion of the field prognostic_payment_method_id
                prognostic_method = _('Prognostic collection method')
            # If the nature of the effect is debit
            else:
                # Get the descripcion of the field prognostic_payment_method_id
                prognostic_method = _('Prognostic payment method')
            # Set readonly fields
            doc = self._set_readonly_fields(cr, user, doc, context)
            # Get the lists of resulting elements right after
            # applying the domain to the field partner_id
            result = self._get_filters(cr, user, context)

            res['fields']['partner_id']['domain'] = result['domain_partner']
            # Update the string of the field prognostic_payment_method_id
            res['fields']['prognostic_payment_method_id']['string'] = \
                                                              prognostic_method
            res['arch'] = etree.tostring(doc)
        if view_type == 'search':
            # Define the states of the effect
            res['fields']['state']['selection'] = self._status_bar(cr, user,
                                                            context=context)
            doc = etree.XML(res['arch'])
            # Get the title of the view
            type_effect = self._get_description_type_effect(cr, user,
                                                    view_type, context=context)
            # Update the title of the view
            doc.attrib['string'] = type_effect
            # Get the description of the field partner_id
            partner_string = self._get_description_partner(cr, user, view_type,
                                                           context)
            # Update the string of the field partner_id
            nodes = doc.xpath("//field[@name='partner_id']")
            for node in nodes:
                node.set('string', partner_string)
                orm.setup_modifiers(node, None, context=context,
                                    in_tree_view=False)
            # Get the lists of resulting elements right after
            # applying the domain to the fields: type_id, partner_id,
            # company_bank_account_id
            result = self._get_filters_list(cr, user, context)

            res['fields']['type_id']['selection'] = result['type_list']
            res['fields']['partner_id']['selection'] = result['partner_list']
            res['fields']['company_bank_account_id']['selection'] = \
                                            result['company_bank_account_list']
            
            res['arch'] = etree.tostring(doc)
        return res

    def _create_status_history(self, cr, uid, ids, state, date,
                               observations, context=None):
        """
        This function create a record in the model 'df.finance.state.historic'
        that indicates that the effect has changed its state
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param state: New state of the effect
        @param date: Date in which the effect takes the state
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
        This function show the wizard to change state of the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param state_to: New state of the effect
        @param type_doc: Type of document
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        wiz = self.pool.get('df.treasury.statement').browse(cr, uid, ids[0])
        # Open wizard to change state of the effect
        wiz_view = wiz.open_wizard_statement(state_to, ids[0],
                                       'df.treasury.effect', type_doc, context)

        return wiz_view

    def change_state(self, cr, uid, ids, doc_id, state_to, date, observations,
                     context=None):
        """
        This function update the state of the effect and create the new record
        of the status history
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param doc_id: Effect ID
        @param state_to: New state of the effect
        @param date: Date in which the effect takes the state
        @param observations: Observations of the change of state
        @param context: A standard dictionary for contextual values
        @return: Id of the new record of the status history
        """
        if context is None:
            context = {}
        status_bar = state_to
        if state_to == 'bank_statement_r':
            status_bar = 'bank_statement'
        # Update the new state of the effect
        self.write(cr, uid, ids, {'state': state_to, 'status_bar': status_bar},
                   context=context)
        # Create the new record of the status history
        return self._create_status_history(cr, uid, doc_id, state_to, date,
                                           observations, context=context)

    def _change_state_parent(self, cr, uid, parent_effect, context=None):
        """
        This function changes the state of the effect in dependence of the
        state of its terms
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param parent_effect: Effect object
        @param context: A standard dictionary for contextual values
        @return: ----
        """
        if context is None:
            context = {}
        # Get the list of IDs of the effect's terms in state Confirmed
        list_conf = self._get_terms_in_state(cr, uid, parent_effect.id,
                                            'confirmed', context)
        # Get the list of IDs of the effect's terms in state Pending
        list_pend = self._get_terms_in_state(cr, uid, parent_effect.id,
                                            'pending', context)
        # Get the list of IDs of the effect's terms in state Cancelled
        list_can = self._get_terms_in_state(cr, uid, parent_effect.id,
                                            'cancelled', context)
        # Get the list of IDs of the effect's terms in state Processed
        list_proc = self._get_terms_in_state(cr, uid, parent_effect.id,
                                             'processed', context)
        # Get the list of IDs of the effect's terms in state Expired
        list_exp = self._get_terms_in_state(cr, uid, parent_effect.id,
                                             'expired', context)
        # Get the list of IDs of the effect's terms in state Returned
        list_ret = self._get_terms_in_state(cr, uid, parent_effect.id,
                                            'returned', context)
        # Add the terms excluding the ones of states Confirmed and Pending
        count = len(list_can) + len(list_proc) + len(list_exp) + len(list_ret)
        # Add the terms in the states Cancelled and Expired
        count_can = len(list_can) + len(list_exp)
        # Add the terms in the states Cancelled, Expired and Returned
        count_ret = len(list_can) + len(list_exp) + len(list_ret)

        # If all terms of the effect are in Expired state
        if len(list_exp) == len(parent_effect.term_ids):
            # Then the effect takes this state
            self.effect_expired(cr, uid, [parent_effect.id], context)
        # If all terms of the effect are in Canceled state including the ones
        # that are in Expired state
        elif list_can and count_can == len(parent_effect.term_ids):
            # Then the effect takes the Canceled state
            self.effect_cancelled(cr, uid, [parent_effect.id], context)
        # If the terms of the effect are in the states Cancelled, Expired and
        # Returned
        elif list_ret and count_ret == len(parent_effect.term_ids):
            # Then the effect takes the Returned state
            self.effect_returned(cr, uid, [parent_effect.id], context)
        # If there is at least one term of the effect in Processed state
        # and there is not term in Confirmed or Pending state
        elif list_proc  and count == len(parent_effect.term_ids):
            # Then the effect takes the Processed state
            self.effect_processed(cr, uid, [parent_effect.id], context)
        # If there is one term of the effect in Confirmed state and
        # the current state of the effect is Processed
        elif len(list_conf) == 1  and parent_effect.state == 'processed':
            # Then the effect takes the Confirmed state
            self.effect_confirmed(cr, uid, [parent_effect.id], context)
        # If there is one term of the effect in Pending state and
        # the current state of the effect is Processed
        elif len(list_pend) == 1  and parent_effect.state == 'processed':
            # Then the effect takes the Pending state
            self.effect_pending(cr, uid, [parent_effect.id], context)

        return True

    def _check_can_change_state(self, cr, uid, effect, due_date, context=None):
        """
        This function verifies if an effect that is a term can change
        the Expired state
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param effect: Effect object
        @param due_date: Due date of the effect
        @param context: A standard dictionary for contextual values
        @return: False or Exception
        """
        # If the effect is a term
        if effect.parent_effect_id:
            check = False
            # Get effect parent ID
            effect_parent_id = effect.parent_effect_id.id
            # Get the list of children's IDs of the effect parent ID ordered
            # upwardly by due date
            list_ids = self.search(cr, uid, [('parent_effect_id', '=',
                                   effect_parent_id)], order='due_date ASC')
            # Index of the previous effect in the list
            ind_effect_p = 0
            # Index of the next effect in the list
            ind_effect_n = 0
            # Get the index of the effect
            ind_effect = list_ids.index(effect.id)
            # If the effect is not the first or the last element of the list
            if ind_effect > 0 and ind_effect < len(list_ids) - 1:
                # Get index of the previous effect in the list
                ind_effect_p = ind_effect - 1
                # Get index of the next effect in the list
                ind_effect_n = ind_effect + 1
            # If the effect is the first element of the list of children
            elif ind_effect == 0:
                ind_effect_p = 0
                # Get index of the next effect in the list
                ind_effect_n = ind_effect + 1
            # If the effect is the last element of the list of children
            elif ind_effect == len(list_ids) - 1:
                # Get index of the previous effect in the list
                ind_effect_p = ind_effect - 1
                ind_effect_n = len(list_ids) - 1
            
            # Reading the due date of the previous effect in the list
            due_date_p = self.read(cr, uid, list_ids[ind_effect_p],
                                   ['due_date'])
            # Reading the due date of the next effect in the list
            due_date_n = self.read(cr, uid, list_ids[ind_effect_n],
                                   ['due_date'])
            # If the effect is the first element of the list of children
            if ind_effect == 0:
                # If the due date of the effect is not bigger or the same as
                # the due date of the previous effect and lesser than
                # the due date of the next effect
                if not (due_date >= due_date_p['due_date'] and \
                    due_date < due_date_n['due_date']):
                    # The effect can not pass the Expired state
                    check = True
            # If the effect is the last element of the list of children
            elif ind_effect == len(list_ids) - 1:
                # If the due date of the effect is bigger than
                # the due date of the previous effect and lesser or the same as
                # the due date of the next effect
                if not (due_date > due_date_p['due_date'] and \
                    due_date <= due_date_n['due_date']):
                    # The effect can not pass the Expired state
                    check = True
            # If the due date of the effect is bigger than the due date of the
            # previous effect and lesser than the due date of the next effect
            elif not (due_date > due_date_p['due_date'] and \
                    due_date < due_date_n['due_date']):
                # The effect can not pass the Expired state
                check = True
            if check:
                # Raise Exception
                raise osv.except_osv(_("Error!"), _("The effect can not pass "
                          "the Expired state because has not reached its"
                          " liquidity date."))

    def effect_pend_signature(self, cr, uid, ids, context=None):
        """
        This function assigns the Pending of Signature state to the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids):
            state_from = effect_obj.state
            state_to = 'pend_signature'
            # If the current state of the effect is not equal to the new state
            if state_from != state_to:
                date = effect_obj.emission_date
                observations = effect_obj.description
                doc_id = effect_obj.document_id.id
                # If the period is not closed
                if self.pool.get('df.finance.document')._check_period(cr, uid,
                                                    [], date, context=context):
                    # Change state of the effect
                    self.change_state(cr, uid, effect_obj.id, doc_id, state_to,
                                      date, observations, context=context)
                    # If the effect has terms or it is not a term
                    if len(effect_obj.term_ids) or \
                                               not effect_obj.parent_effect_id:
                        # Setting talonary sequence
                        talonary_data = self.pool.get('df.finance.document').\
                                  _setting_talonary_sequence(cr, uid, [doc_id],
                                                               context=context)
                        # Get code and talonary ID
                        code = talonary_data['next_val']
                        talonary_id = talonary_data['talonary_id']
                        # Update the code and talonary ID of the effect
                        self.write(cr, uid, effect_obj.id, {'code': code,
                                  'talonary_id': talonary_id}, context=context)
                    # If the effect has terms
                    if len(effect_obj.term_ids):
                        # Get the IDs list of the terms
                        list_ids = self._get_list_ids(cr, uid,
                                          effect_obj.term_ids, context=context)
                        # Change the terms's state
                        self.effect_pend_signature(cr, uid, list_ids,
                                                   context=context)
                # If the period is closed
                else:
                    # Raise Exception
                    raise osv.except_osv(_("Error"), _("This period is close"))
        return True

    def effect_annulled(self, cr, uid, ids, context=None):
        """
        This function assigns the Annulled state to the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            wiz_view = True
            state_from = effect_obj.state
            state_to = 'annulled'
            # If the current state of the effect is not equal to the new state
            if state_from != state_to:
                doc_id = effect_obj.document_id.id
                date = effect_obj.emission_date
                observations = effect_obj.description
                # If the effect not have parent
                # (the effect has terms or it is not a term)
                if not effect_obj.parent_effect_id:
                    # Show the wizard to change state of the effect
                    wiz_view = self._show_wizard_statement(cr, uid,
                                  [effect_obj.id], state_to, 'effect', context)
                    # If the effect has terms
                    if len(effect_obj.term_ids):
                        # Get the IDs list of the terms
                        list_ids = self._get_list_ids(cr, uid,
                                          effect_obj.term_ids, context=context)
                        # Change the terms's state
                        self.effect_annulled(cr, uid, list_ids,
                                             context=context)
                # If the effect is a term
                else:
                    # Change state of the term
                    self.change_state(cr, uid, effect_obj.id, doc_id, state_to,
                                      date, observations, context=context)
        return wiz_view

    def effect_expired(self, cr, uid, ids, context=None):
        """
        This function assigns the Expired state to the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            wiz_view = True
            state_from = effect_obj.state
            state_to = 'expired'
            # If the current state of the effect is not equal to the new state
            if state_from != state_to:
                today = datetime.strftime(datetime.today(), '%Y-%m-%d')
                # Get the due date of the effect
                if effect_obj.due_date:
                    # If the due date is bigger than the current day
                    if effect_obj.due_date > today:
                        # Raise Exception
                        raise osv.except_osv(_("Error!"),
                                 _("The effect can not pass the Expired state "
                               "because has not reached its liquidity date."))
                    # If the due date is not bigger than the current day
                    else:
                        doc_id = effect_obj.document_id.id
                        date = effect_obj.emission_date
                        observations = effect_obj.description
                        # If the effect not have children
                        # (the effect not have terms or it is a term)
                        if not effect_obj.term_ids:
                            # Show the wizard to change state of the effect
                            wiz_view = self._show_wizard_statement(cr, uid,
                                  [effect_obj.id], state_to, 'effect', context)
                        # If the effect has terms
                        else:
                            # Change state of the effect
                            self.change_state(cr, uid, effect_obj.id, doc_id,
                                 state_to, date, observations, context=context)
        return wiz_view

    def effect_cancelled(self, cr, uid, ids, context=None):
        """
        This function assigns the Cancelled state to the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            wiz_view = True
            state_from = effect_obj.state
            state_to = 'cancelled'
            # If the current state of the effect is not equal to the new state
            if state_from != state_to:
                doc_id = effect_obj.document_id.id
                date = effect_obj.emission_date
                observations = effect_obj.description
                # If the effect not have children
                # (the effect not have terms or it is a term)
                if not effect_obj.term_ids:
                    # Show the wizard to change state of the effect
                    wiz_view = self._show_wizard_statement(cr, uid,
                                  [effect_obj.id], state_to, 'effect', context)
                # If the effect has terms
                else:
                    # Change state of the effect
                    self.change_state(cr, uid, effect_obj.id, doc_id, state_to,
                                      date, observations, context=context)
            return wiz_view

    def effect_confirmed(self, cr, uid, ids, context=None):
        """
        This function assigns the Confirmed state to the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            state_from = effect_obj.state
            state_to = 'confirmed'
            # If the current state of the effect is not equal to the new state
            if state_from != state_to:
                date = effect_obj.emission_date
                observations = effect_obj.description
                # If the period is not closed
                if self.pool.get('df.finance.document')._check_period(cr, uid,
                                                    [], date, context=context):
                    # If the effect has terms and his state is Processed
                    if len(effect_obj.term_ids) and \
                                               effect_obj.state != 'processed':
                        # Get the IDs list of the terms
                        list_ids = self._get_list_ids(cr, uid,
                                          effect_obj.term_ids, context=context)
                        # Change state of the terms
                        self.effect_confirmed(cr, uid, list_ids,
                                              context=context)
                    # Change state of the effect
                    self.effect_change_state(cr, uid, [effect_obj.id],
                                         state_to, date, observations, context)
                # If the period is closed
                else:
                    # Raise Exception
                    raise osv.except_osv(_("Error"), _("This period is close"))
            return True

    def effect_pending(self, cr, uid, ids, context=None):
        """
        This function assigns the Pending state to the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            state_from = effect_obj.state
            state_to = 'pending'
            # If the current state of the effect is not equal to the new state
            if state_from != state_to:
                date = effect_obj.emission_date
                observations = effect_obj.description
                # If the period is not closed
                if self.pool.get('df.finance.document')._check_period(cr, uid,
                                                    [], date, context=context):
                    # If the effect has terms and his state is Processed
                    if len(effect_obj.term_ids) and \
                                               effect_obj.state != 'processed':
                        # Get the IDs list of the terms
                        list_ids = self._get_list_ids(cr, uid,
                                          effect_obj.term_ids, context=context)
                        # Change state of the terms
                        self.effect_pending(cr, uid, list_ids, context=context)
                    # Change state of the effect
                    self.effect_change_state(cr, uid, [effect_obj.id],
                                         state_to, date, observations, context)
                # If the period is closed
                else:
                    # Raise Exception
                    raise osv.except_osv(_("Error"), _("This period is close"))
        return True

    def effect_bank_statement(self, cr, uid, ids, context=None):
        """
        This function assigns the Bank Statement state to the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            date = effect_obj.emission_date
            observations = effect_obj.description
            state_to = 'bank_statement'
            # If the period is not closed
            if self.pool.get('df.finance.document')._check_period(cr, uid,
                                                    [], date, context=context):
                # Change state of the effect
                self.effect_change_state(cr, uid, [effect_obj.id], state_to,
                                         date, observations, context)
            # If the period is closed
            else:
                # Raise Exception
                raise osv.except_osv(_("Error"), _("This period is close"))
        return True

    def effect_bank_statement_r(self, cr, uid, ids, context=None):
        """
        This function assigns the Bank Statement state to the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            date = effect_obj.emission_date
            observations = effect_obj.description
            state_to = 'bank_statement_r'
            # If the period is not closed
            if self.pool.get('df.finance.document')._check_period(cr, uid,
                                                    [], date, context=context):
                # Change state of the effect
                self.effect_change_state(cr, uid, [effect_obj.id], state_to,
                                         date, observations, context)
            # If the period is closed
            else:
                # Raise Exception
                raise osv.except_osv(_("Error"), _("This period is close"))
        return True

    def effect_processed(self, cr, uid, ids, context=None):
        """
        This function assigns the Processed state to the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        wiz_view = True
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            wiz_view = True
            state_from = effect_obj.state
            state_to = 'processed'
            # If the current state of the effect is not equal to the new state
            if state_from != state_to:
                date = effect_obj.emission_date
                observations = effect_obj.description
                # If the period is not closed
                if self.pool.get('df.finance.document')._check_period(cr, uid,
                                                    [], date, context=context):
                    # If the effect has terms
                    if len(effect_obj.term_ids):
                        wiz_view = False
                        # Change state of the effect
                        self.effect_change_state(cr, uid, [effect_obj.id],
                                         state_to, date, observations, context)
                    if wiz_view == True:
                        # Show the wizard to change state of the effect
                        wiz_view = self._show_wizard_statement(cr, uid,
                                  [effect_obj.id], state_to, 'effect', context)
                # If the period is closed
                else:
                    # Raise Exception
                    raise osv.except_osv(_("Error"), _("This period is close"))
        return wiz_view

    def effect_returned(self, cr, uid, ids, context=None):
        """
        This function assigns the Returned state to the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        wiz_view = True
        if context is None:
            context = {}
        # For each effect object
        for effect_obj in self.browse(cr, uid, ids, context=context):
            wiz_view = True
            state_from = effect_obj.state
            state_to = 'returned'
            # If the current state of the effect is not equal to the new state
            if state_from != state_to:
                date = effect_obj.emission_date
                observations = effect_obj.description
                # If the period is not closed
                if self.pool.get('df.finance.document')._check_period(cr, uid,
                                                    [], date, context=context):
                    # If the effect has terms
                    if len(effect_obj.term_ids):
                        wiz_view = False
                        # Change state of the effect
                        self.effect_change_state(cr, uid, [effect_obj.id],
                                         state_to, date, observations, context)
                    if wiz_view == True:
                        # Show the wizard to change state of the effect
                        wiz_view = self._show_wizard_statement(cr, uid, ids,
                                                   state_to, 'effect', context)
                # If the period is closed
                else:
                    # Raise Exception
                    raise osv.except_osv(_("Error"), _("This period is close"))
        return wiz_view

    def effect_change_state(self, cr, uid, ids, state_to, date,
                            observations, context=None):
        """
        This function update the state of the effect and creates
        the accounting entry in the event that requires it
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param state_to: New state of the effect
        @param date: Date in which the effect takes the state
        @param observations: Observations of the change of state
        @param context: A standard dictionary for contextual values
        @return: True or Exception
        """
        #Este es el método que se debe llamar desde banco para cambiar a estado
        #Tramitado y Devuelto
        if context is None:
            context = {}
        # Get the effect object
        effect_obj = self.browse(cr, uid, ids[0])
        doc_id = effect_obj.document_id.id
        state_from = effect_obj.state
        # If the effect's state is Expired
        if state_to == 'expired':
            # Verifies if an effect that is a term can change the Expired state
            self._check_can_change_state(cr, uid, effect_obj, date,
                                         context=context)
        # Change the state of the effect and creates his record of the
        # status history
        state_hist_id = self.change_state(cr, uid, ids, doc_id, state_to,
                                          date, observations, context=context)
        # If the effect is a term
        if effect_obj.parent_effect_id:
            # Change state of the parent of the term
            self._change_state_parent(cr, uid, effect_obj.parent_effect_id,
                                      context)

        # Verifies if the transition should register in the accounts
        check = self._check_transitions(cr, uid, state_from, state_to, context)
        # and the effect not have terms
        if not effect_obj.term_ids and not check:
            # Creates the accounting entry
            self.df_create_account_move(cr, uid, ids, effect_obj.document_id,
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
        @param state_from: Current state of the effect
        @param state_to: New state of the effect
        @param context: A standard dictionary for contextual values
        @return: True or False
        """
        check = False
        # Transitions that they do not register in the accounts
        # Confirmed - Bank Statement
        conf_to_bank = (state_from == 'confirmed' and  \
                                                  state_to == 'bank_statement')
        # Bank Statement - Confirmed
        bank_to_conf = (state_from == 'bank_statement' and  \
                                                  state_to == 'confirmed')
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
        if conf_to_bank or bank_to_conf or pend_to_bank or bank_to_pend or \
           proc_to_bank_r or ret_to_bank:
            check = True
        return check

    def df_create_account_move(self, cr, uid, ids, document, state_from,
                               state_to, doc_id, date, state_hist_id,
                               context=None):
        """
        This function creates the accounting entry and updates it in the
        corresponding record of the status historic of the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of effects IDs
        @param document: Finance document object of the effect
        @param state_from: Current state of the effect
        @param state_to: New state of the effect
        @param doc_id: Finance document ID
        @param date: Date in which the accounting entry is reverted
        @param state_hist_id: Status historic ID of the effect's state 
        @param context: A standard dictionary for contextual values
        """
        # Prepare the accounting entry lines
        move_lines_data = self._get_lines_to_move_effect(cr, uid, document,
                                           state_from, state_to, date, context)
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


df_treasury_effect()


class df_treasury_document_extension(osv.osv):
    _inherit = "df.finance.document"

    def _status_bar(self, cr, user, context=None):
        """
        This function define the states for effect extension that will
        be visible in the status bar
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param user: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        if context.get('type') == 'change_letter' or \
                                           context.get('type') == 'be_payment':
            effect_doc = self.pool.get('df.treasury.effect')
            # Calling the method _status_bar of the
            # (df.treasury.effect model)
            res = effect_doc._status_bar(cr, user, context=context)
        else:
            # Calling the method _status_bar of the super 
            # (df.finance.document model)
            res = super(df_treasury_document_extension, self).\
                                    _status_bar(cr, user, context)
        return res

    def _get_currency(self, cr, uid, ids, field_name, arg, context=None):
        """
        This function return the effect currency."""
        result = {}
        if context is None:
            context = {}
        if context.get('type') == 'change_letter' or \
                                           context.get('type') == 'be_payment':
        # For each effect object
            for effect_obj in self.browse(cr, uid, ids, context=context):
                # Get the currency of the company's bank account
                currency_id = effect_obj.company_bank_account_id.currency.id
                # If the nature of the effect is credit
                if effect_obj.nature == 'debit':
                    # Get the currency of the partner's bank account
                    currency_id = effect_obj.partner_bank_account_id.\
                                                                    currency.id
                result[effect_obj.id] = currency_id
        return result
        

    _columns = {
        # Redefining status bar attribute of the effect
        'status_bar':
            fields.selection(_status_bar, 'Status Bar'),
        'currency_id':
                    fields.function(_get_currency, type='many2one',
                                               relation='res.currency',
                                               string='Currency', store=True),
            }

df_treasury_document_extension()


class res_partner(osv.osv):

    _inherit = 'res.partner'
    _description = 'Partner'

    def unlink(self, cr, uid, ids, context):
        """
        This function deletes the partner of the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of partners IDs
        @param context: A standard dictionary for contextual values
        """
        pool_effect = self.pool.get('df.treasury.effect')
        # Get the effects IDs that they have like endorsement the partners
        # of the list 'ids'
        effect_ids = pool_effect.search(cr, uid,
                                      [('endorsement_id', 'in', ids)], limit=1)
        # If the partner is associated with the effect like its endorsement
        if effect_ids:
            effect_obj = pool_effect.browse(cr, uid, effect_ids[0])
            for i in range(len(DOCUMENT_TYPES)):
                if DOCUMENT_TYPES[i][0] == effect_obj.type:
                    # Get the type of effect
                    type_doc = _(DOCUMENT_TYPES[i][1])
                    break
            # Raise Exception
            raise osv.except_osv(_("Invalid action !"), _("You can not delete "
                       "a partner that is associated to ") + _(type_doc) + ".")
        return super(res_partner, self).unlink(cr, uid, ids, context)

res_partner()


class res_partner_bank(osv.osv):

    _inherit = 'res.partner.bank'
    _description = 'Bank account'

    def unlink(self, cr, uid, ids, context):
        """
        This function deletes the bank account of the effect
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of partners IDs
        @param context: A standard dictionary for contextual values
        """
        pool_effect = self.pool.get('df.treasury.effect')
        # Get the effects IDs that they have like endorsement bank account
        # the bank accounts of the list 'ids'
        effect_ids = pool_effect.search(cr, uid,
                         [('endorsement_bank_account_id', 'in', ids)], limit=1)
        # If the bank account is associated with the effect like its
        # endorsement bank account
        if effect_ids:
            effect_obj = pool_effect.browse(cr, uid, effect_ids[0])
            for i in range(len(DOCUMENT_TYPES)):
                if DOCUMENT_TYPES[i][0] == effect_obj.type:
                    type_doc = _(DOCUMENT_TYPES[i][1])
                    break
            # Raise Exception
            raise osv.except_osv(_("Invalid action !"), _("You can not delete "
                  "a bank account that is associated to ") + _(type_doc) + ".")
        return super(res_partner_bank, self).unlink(cr, uid, ids, context)

res_partner_bank()
