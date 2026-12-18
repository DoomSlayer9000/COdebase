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
from osv import fields, osv
from tools.translate import _


class df_treasury_reschedule_step0(osv.osv_memory):

    _name = "df.treasury.reschedule.step0"
    _description = "Re-Schedule."

    _columns = {
                # Shipment of the credit letter
                'df_treasury_shipment_id':
                    fields.many2one('df.treasury.shipment',
                                     'Shipments'),
                # New date of the shipment
                'shipment_date': fields.date('Date to Re-schedule'),
               }

    def do_re_schedule(self, cr, uid, ids, context=None):
        """
        This function assigns the new date defined by the user for the shipment
        of the credit letter and recalculates the dates of the terms and the
        due date of the credit letter
        @param self: The object pointer
        @param cr: The current row, from the database cursor
        @param uid: The current user’s ID for security checks
        @param ids: List of wizard IDs
        @param context: A standard dictionary for contextual values
        @return: {}
        """
        if context is None:
            context = {}
        shipment_pool = self.pool.get('df.treasury.shipment')
        term_pool = self.pool.get('df.treasury.term')
        document_pool = self.pool.get('df.finance.document')
        credit_letter_pool = self.pool.get('df.treasury.credit.letter')
        
        # Get the wizard object
        step0_obj = self.browse(cr, uid, ids, context=context)[0]
        # Get the new date of the shipment
        selected_date = datetime.strptime(step0_obj.shipment_date, '%Y-%m-%d')
        # Get the credit letter object
        cl_obj = credit_letter_pool.browse(cr, uid,
                                          context['selected_credit_letter_id'])
        # Get the emission date of the credit letter
        emission_date_cl = datetime.strptime(cl_obj.emission_date, '%Y-%m-%d')
        # If the new date of the shipment is lower or the same as the
        # emission date of the credit letter
        if selected_date <= emission_date_cl:
            # Raise Exception
            raise osv.except_osv(_("Error!"), _("The date selected can not"
                              " be earlier than or equal the emission date of "
                              "the credit letter."))
        # Get the shipment of the credit letter
        shipments_objs = cl_obj.shipments_ids
        # Get the current date of the shipment
        current_ship_date = datetime.strptime(shipments_objs[0].bl_date,
                                              '%Y-%m-%d')
        # Getting the difference between the new date of the shipment and
        # the current date of the shipment
        date_dif = selected_date - current_ship_date
        # Adding the difference to the current date of the shipment and
        # update this date
        shipment_pool.write(cr, uid, shipments_objs[0].id,
                                     {'bl_date': current_ship_date + date_dif})
        # For each term object of the shipment
        for term_obj in shipments_objs[0].terms_ids:
            # Get the new date of the term adding the difference
            new_date = datetime.strptime(term_obj.term_date, '%Y-%m-%d') \
                        + date_dif
            # Update the date of the term
            term_pool.write(cr, uid, term_obj.id, {'term_date': new_date})
            # Update the due date of the credit letter
            document_pool.write(cr, uid,
                                term_obj.credit_letter_id.document_id.id,
                                   {'due_date': new_date.strftime('%Y-%m-%d')},
                                   {'write_term': True})
        return {}

df_treasury_reschedule_step0()
