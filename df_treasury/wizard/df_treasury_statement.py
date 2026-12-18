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

from osv import osv, fields
from tools.translate import _


class df_treasury_statement(osv.osv_memory):

    _name = "df.treasury.statement"

    _columns = {
                # Code of the document
                'code': fields.char('Code', size=64),
                # Supplier or customer of the document according to the nature
                'partner_id': fields.many2one('res.partner', 'Partner'),
                # Emission date of the document
                'emission_date': fields.date('Emission'),
                # Date in which the document takes the state
                'state_date': fields.date('State Date'),
                # Observations of the change of state
                'observations': fields.text('Observations'),
                }

    def _get_data(self, cr, uid, doc_id, context=None):
        """
        This function get the data (code, partner_id, emission_date) of the
        document
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param doc_id: Document ID
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        # Reading the data of the document
        data_doc = self.pool.get(context['model']).read(cr, uid, doc_id,
                              ['code', 'partner_id', 'emission_date'], context)
        return data_doc

    def _set_code(self, cr, uid, context=None):
        """
        This function assign the code of the document automatically when
        the wizard creates
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Code of the document
        """
        if context is None:
            context = {}
        code = 0
        if 'active_id' in context:
            # Get the data of the document
            data_doc = self._get_data(cr, uid, context['active_id'], context)
            # Setting the code of the document
            code = data_doc['code']
        return code

    def _set_partner(self, cr, uid, context=None):
        """
        This function assign the partner of the document automatically when
        the wizard creates
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Partner of the document
        """
        if context is None:
            context = {}
        partner = 0
        if 'active_id' in context:
            # Get the data of the document
            data_doc = self._get_data(cr, uid, context['active_id'], context)
            # Setting the partner of the document
            partner = data_doc['partner_id'][0]
        return partner

    def _set_emission_date(self, cr, uid, context=None):
        """
        This function assign the emission date of the document automatically
        when the wizard creates
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param context: A standard dictionary for contextual values
        @return: Emission date of the document
        """
        if context is None:
            context = {}
        emission_date = False
        if 'active_id' in context:
            # Get the data of the document
            data_doc = self._get_data(cr, uid, context['active_id'], context)
            # Setting the emission date of the document
            emission_date = data_doc['emission_date']
        return emission_date

    _defaults = {
                 'state_date': fields.date.context_today,
                 'code': _set_code,
                 'partner_id': _set_partner,
                 'emission_date': _set_emission_date,
        }

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """
        Get the detailed composition of the requested view like fields, model,
        view architecture
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param user: The current user’s ID for security checks
        @param view_id: ID of the view or None
        @param view_type: form
        @param context: A standard dictionary for contextual values
        @param toolbar: True to include contextual actions
        @param submenu: Deprecated
        @return: Dictionary describing the composition of the requested view
        (including inherited views and extensions)
        """
        # Calling the method fields_view_get of the super
        res = super(df_treasury_statement, self).fields_view_get(cr, user,
                 view_id, view_type, context, toolbar=toolbar, submenu=submenu)
        if view_type == 'form':
            partner_string = ''
            if 'nature' in context:
                # If the nature of the document is debit
                if context['nature'] == 'debit':
                    partner_string = _('Supplier')
                # If the nature of the document is credit
                elif context['nature'] == 'credit':
                    partner_string = _('Customer')
            # Update the string of the field partner_id
            res['fields']['partner_id']['string'] = partner_string

        return res

    def set_title_wizard(self, cr, uid, ids, state, context):
        """
        This function returns the title of the wizard in dependence of the
        state
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of wizard IDs
        @param state: New state of the document
        @param context: A standard dictionary for contextual values
        @return: Title of the wizard
        """
        title = _('Change state document')
        res = {
               'cancelled': _('Canceling a document'),
               'expired': _('Overcoming a document'),
               'annulled': _('Aborting a document'),
               'returned': _('Returning a document'),
               'processed': _('Processing a document')
               }
        # If the new state of the document is in dictionary res
        if state in res:
            # Set the title for this state
            title = res[state]
        return title

    def open_wizard_statement(self, cr, uid, ids, state_to, doc_id, model,
                              type_doc, context=None):
        """
        This function executes when the wizard to change the state of the
        document shows up
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of wizard IDs
        @param state_to: New state of the document
        @param doc_id: Document ID
        @param model: Model of the document
        @param type_doc: Type of the document
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        required_obsv = False
        # If the new state of the document is Cancelled or Expired
        if state_to in ['cancelled', 'expired']:
            # The field Observations is obligatory
            required_obsv = True
        value = {
                 # Update the title of the wizard in dependence of the state
                 'name': self.set_title_wizard(cr, uid, ids, state_to,
                                               context),
                 'view_mode': 'form',
                 'view_type': 'form',
                 'res_model': 'df.treasury.statement',
                 'type': 'ir.actions.act_window',
                 'target': 'new',
                 # Update data of the context
                 'context': {'state_to': state_to,
                            'doc_id': doc_id,
                            'model': model,
                            'type_doc': type_doc,
                            'required_obsv': required_obsv,
                            }
           }

        return value

    def save_statement_data(self, cr, uid, ids, context=None):
        """
        This function executes when they save the data of the wizard
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of wizard IDs
        @param state_to: New state of the document
        @param doc_id: Document ID
        @param model: Model of the document
        @param type_doc: Type of the document
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        if context is None:
            context = {}
        # Get data from context
        state_to = context['state_to']
        doc_id = context['doc_id']
        model = context['model']
        type_doc = context['type_doc']

        # Get the wizard object
        wizard_obj = self.browse(cr, uid, ids[0])
        # Get the data of the wizard
        state_date = wizard_obj.state_date
        observations = wizard_obj.observations

        pool_model = self.pool.get(model)
        pool_state_hist = self.pool.get('df.finance.state.historic')

        # Get ID of the document in model df.finance.document
        document_id = pool_model.browse(cr, uid, doc_id).document_id.id
        # Get the records of the document in status historic
        hist_doc_ids = pool_state_hist.search(cr, uid,
                                   [('finance_document_id', '=', document_id)])
        # Get the date of the last state of the document
        last_state_date = pool_state_hist.browse(cr, uid,
                                hist_doc_ids[len(hist_doc_ids) - 1]).state_date
        # If the date of the new state is lower that the date of the last state
        if state_date < last_state_date:
            # Raise Exception
            raise osv.except_osv(_("Error"), _("The state date must be greater"
                                   " than or equal than the last state date."))
        # If the period is not closed
        if self.pool.get('df.finance.document')._check_period(cr, uid, [],
                                                  state_date, context=context):
            # If the document is an effect
            if type_doc == 'effect':
                # Calling the method to change the state to effect
                pool_model.effect_change_state(cr, uid, [doc_id], state_to,
                                             state_date, observations, context)
            # If the document is a credit letter
            elif type_doc == 'credit_letter':
                # Calling the method to change the state to credit letter
                pool_model.credit_letter_change_state(cr, uid, [doc_id],
                                   state_to, state_date, observations, context)
        # If the period is closed
        else:
            # Raise Exception
            raise osv.except_osv(_("Error"), _("This period is close"))
        return {'type': 'ir.actions.act_window_close'}

    def action_cancel(self, cr, uid, ids, context=None):
        """
        This function allows getting out of the wizard without keeping changes
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of wizard IDs
        @param context: A standard dictionary for contextual values
        @return: Dictionary of values
        """
        return {'type': 'ir.actions.act_window_close'}

df_treasury_statement()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
