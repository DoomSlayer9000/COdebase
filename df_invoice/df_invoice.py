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
import string

import time
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta
from lxml import etree
import decimal_precision as dp

import netsvc
import pooler
from osv import fields, osv, orm
from tools.translate import _


class df_account_invoice(osv.osv):
    """
    Solution invoicing class of the Company 'Desoft', by extension \
    class that inherits from the class of original bills 'OpenERP'.

    state: type selection
    emission_date_invoice: type date, Invoice creation date
    valid_date_invoice: type date, Valid Date
    emission_date_invoice: type date, Invoice Date
    payment_instrument: type str, Payment instrument, Specifies the instrument from which it agreed to pay.
    reference_number: type str, Reference Number, Serial number pre-printed model if it is a bill of sale, and in the
                                                   case of the purchase invoice is the number of the supplier's invoice.
    type: type str
    currency_id: type many2one Currency, Currency in which the bill is performed. Default is selected base currency of the
                                entity, if you want to work with the two currencies should leave this field as it
                                appears by default.
                                If you want to work with another currency other than the base and the alternative of
                                the company must select the desired currency.
    journal_id: type many2one Journal, Journal where collected daily accounting entries. This field is automatically
                                       loaded by the daily sales / purchase existing, giving the possibility to switch
                                       to another Journal.

    number: type str Number, Invoice number. This number is automatically generated from daily once the invoice has
                              been validated and is not editable. Example for diary of Sale, the number generated has
                              the following format: VENT / Current year / row.
    all_move_lines: type function, Entry Lines.
    projection_date: type date, Invoice Date, Projection date of payment of the invoice, leave empty if you want this
                                be equal to Due Date when the invoice is validated.
    payment_term_dates: type str Payment Term Dates,

    _check_date_due: Due date must be greater than emission date.

    _check_date_invoice: Emission date must be less than Invoice date.

    _check_period: Invoice date does not belong to selected period.
    _check_date_projection: Projection date must be greater than emission date and less than Due date.
    """

    _name = "account.invoice"
    _inherit = 'account.invoice'
    _description = 'Invoice'

    def _read_invoice(self, cr, uid, ids, context=None):
        """This function _read_invoice: Reading fields from original invoice \
        inherit this method and add the fields you need.
        @param object self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param int uid: the current users ID for security checks,
        @param list ids: document object ids,
        @param dict context: context arguments, like lang, time zone
        @return: Returns a dict with the updated invoice values.
                type: dict
        """
        invoices = self.read(cr, uid, ids, ['name', 'type', 'number', 'reference', 'comment', 'date_due', 'partner_id', 'address_contact_id', 'address_invoice_id', 'partner_contact', 'partner_insite', 'partner_ref', 'payment_term', 'account_id', 'currency_id', 'invoice_line', 'tax_line', 'journal_id'])
        return invoices

    def _invoice_type(self, cr, uid, ids, context=None):
        """This function _invoice_type: Return a dict with the values
        of invoice type.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict with the invoice type values.
                type: dict
        """
        type_dict = {
                'out_invoice': 'out_refund',  # Customer Invoice
                'in_invoice': 'in_refund',   # Supplier Invoice
                'out_refund': 'out_invoice',  # Customer Refund
                'in_refund': 'in_invoice',   # Supplier Refund
            }
        return type_dict

    def _refund_journal(self, cr, uid, invoice, context=None):
        """This function _refund_journal: Return a list with the ids of
        the of the journals with type 'purchase_refund' or 'sale_refund',
        depending on invoice type value.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param invoice: a dict with the invoice values,
        @param context: context arguments, like lang, time zone
        @return: Returns a list with the journal ids.
                type: list
        """
        obj_journal = self.pool.get('account.journal')
        if invoice['type'] == 'in_invoice':
            refund_journal_ids = obj_journal.search(cr, uid,
                                            [('type', '=', 'purchase_refund')])
        else:
            refund_journal_ids = obj_journal.search(cr, uid,
                                            [('type', '=', 'sale_refund')])
        return refund_journal_ids

    def _invoice_lines_vals(self, cr, uid, invoice, context=None):
        """
        This function _invoice_vals: Return a list of tuples resulting of
        call _refund_cleanup_lines method of the account_invoice over the
        invoice_lines of the invoice.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param invoice: a dict with the invoice values,
        @param context: context arguments, like lang, time zone
        @return: Return a list of tuples.
                type: list
        """
        obj_invoice_line = self.pool.get('account.invoice.line')
        invoice_lines = obj_invoice_line.read(cr, uid, invoice['invoice_line'])
        invoice_lines = self._refund_cleanup_lines(cr, uid, invoice_lines)
        return invoice_lines

    def _invoice_vals(self, cr, uid, invoice, context=None):
        """
        This function _invoice_vals: Return a dict with updated invoice
        values.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param invoice: a dict with the invoice values,
        @param context: context arguments, like lang, time zone
        @return: Return a dict with updated invoice values.
                type: dict
        """
        obj_invoice_tax = self.pool.get('account.invoice.tax')

        tax_lines = obj_invoice_tax.read(cr, uid, invoice['tax_line'])
        tax_lines = filter(lambda l: l['manual'], tax_lines)
        tax_lines = self._refund_cleanup_lines(cr, uid, tax_lines)

        invoice_lines = self._invoice_lines_vals(cr, uid, invoice,
                                                 context=context)

        invoice.update({
            'state': 'draft',
            'invoice_line': invoice_lines,
            'tax_line': tax_lines,
            'origin': invoice['number'],
            'comment': \
                    _("Invoice  created from invoice %s.") % invoice['number'],
            'number': False,
        })

        return invoice

    def _refund_cleanup_fields(self, cr, uid, invoice, context=None):
        """
        This function _refund_cleanup_fields: Return a dict with the invoice
        values after cleanup the tuples returned for many2one fields.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param invoice: a dict with the invoice values,
        @param context: context arguments, like lang, time zone
        @return: Return a dict with updated invoice values.
                type: dict
        """
        # take the id part of the tuple returned for many2one fields
        for field in ('address_contact_id', 'address_invoice_id', 'partner_id',
                'account_id', 'currency_id', 'payment_term', 'journal_id'):
            invoice[field] = invoice[field] and invoice[field][0]
        return invoice

    def refund(self, cr, uid, ids, date=None, period_id=None,
               description=None, journal_id=None, context=None):
        """
        This function refund: Return a list with the ids of the
        new created invoices.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param date: a date value for the new created invoices,
        @param period_id: a period_id value for the new created invoices,
        @param description: a description value for the new created invoices,
        @param journal_id: a journal_id value for the new created invoices,
        @param context: context arguments, like lang, time zone
        @return: Return a dict with updated invoice values.
                type: dict
        """
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        invoices = self._read_invoice(cr, uid, ids, context=None)

        new_ids = []
        for invoice in invoices:
            del invoice['id']
            type_dict = self._invoice_type(cr, uid, ids, context=context)

            if journal_id:
                refund_journal_ids = [journal_id]
            else:
                refund_journal_ids = self._refund_journal(cr, uid, invoice,
                                                          context=context)

            if not date:
                date = time.strftime('%Y-%m-%d')

            invoice.update({
                'type': type_dict[invoice['type']],
                'date_invoice': date,
                'journal_id': refund_journal_ids
            })
            if period_id:
                invoice.update({
                    'period_id': period_id,
                })
            if description:
                invoice.update({
                    'name': description,
                })

            invoice.update(self._invoice_vals(cr, uid, invoice,
                                              context=context))
            invoice = self._refund_cleanup_fields(cr, uid, invoice,
                                                  context=context)
            # create the new invoice
            new_ids.append(self.create(cr, uid, invoice))

        return new_ids

    def _check_date_due(self, cr, uid, ids, context=None):
        """
        This function _check_date_due: Return True or False depending on
        invoice date_due field is greater or less than date_emission field.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone
        @return: Return True or False.
                type: boolean
        """
        for inv in self.browse(cr, uid, ids, context):
            if inv.emission_date_invoice and inv.date_due:
                date_emission = \
                    isinstance(inv.emission_date_invoice, str) and \
                    datetime.strptime(inv.emission_date_invoice, '%Y-%m-%d')
                date_due = isinstance(inv.date_due, str) and \
                                    datetime.strptime(inv.date_due, '%Y-%m-%d')
                if date_emission > date_due:
                    return False
        return True

    def _check_date_projection(self, cr, uid, ids, context=None):
        """
        This function _check_date_projection: Return False if invoice
        date_emission field is greater than date_projection field or date_due
        field is less than date_projection, otherwise return True.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone
        @return: Return True or False.
                type: boolean
        """
        for inv in self.browse(cr, uid, ids, context):
            if inv.emission_date_invoice and inv.date_due and \
                                                    inv.projection_date:
                date_emission = isinstance(inv.emission_date_invoice,
                       str) and datetime.strptime(inv.emission_date_invoice,
                                                  '%Y-%m-%d')
                date_due = isinstance(inv.date_due,
                      str) and datetime.strptime(inv.date_due, '%Y-%m-%d')
                date_projection = isinstance(inv.projection_date,
                     str) and datetime.strptime(inv.projection_date,
                                                '%Y-%m-%d')
                if date_emission > date_projection or \
                                                date_due < date_projection:
                    return False
        return True

    def _check_date_invoice(self, cr, uid, ids, context=None):
        """
        This function _check_date_invoice: Return True or False depending on
        invoice date_invoice field is greater or less than invoice
        date_emission.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone
        @return: Return True or False.
                type: boolean
        """
        for inv in self.browse(cr, uid, ids, context):
            if inv.emission_date_invoice and inv.date_invoice:
                date_emission = isinstance(inv.emission_date_invoice,
                       str) and datetime.strptime(inv.emission_date_invoice,
                                                  '%Y-%m-%d')
                date_invoice = isinstance(inv.date_invoice, str) and \
                                datetime.strptime(inv.date_invoice, '%Y-%m-%d')
                if date_invoice < date_emission:
                    return False
        return True

    def _check_period(self, cr, uid, ids, context=None):
        """
        This function _check_period: Return True or False depending on
        invoice date_invoice field is not between the initial and ending date
        of the invoice account period.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone
        @return: Return True or False.
                type: boolean
        """
        for inv in self.browse(cr, uid, ids, context):
            if inv.period_id:
                date_invoice = isinstance(inv.date_invoice, str) and \
                                datetime.strptime(inv.date_invoice, '%Y-%m-%d')
#                date_emission = isinstance(inv.emission_date_invoice,
#                       str) and datetime.strptime(inv.emission_date_invoice,
#                                                  '%Y-%m-%d')
                period_start_date = isinstance(inv.period_id.date_start,
                       str) and datetime.strptime(inv.period_id.date_start,
                                                  '%Y-%m-%d')
                period_sop_date = isinstance(inv.period_id.date_stop,
                     str) and datetime.strptime(inv.period_id.date_stop,
                                                '%Y-%m-%d')

                if period_start_date > date_invoice or \
                                                period_sop_date < date_invoice:
                    return False
#     if period_start_date > date_emission or period_sop_date < date_emission:
#                    return False
        return True

    def _get_move_lines(self, cr, uid, ids, name, arg, context=None):
        """
        This function _get_move_lines: Return a dict mapping the id of the
        invoice with the correspondent account move lines.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param name: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone
        @return: Return a dict mapping the invoice id with the
        account move lines.
        """
        res = {}
        for invoice in self.browse(cr, uid, ids, context=context):
            res[invoice.id] = []
            if not invoice.move_id:
                continue
            data_lines = [x.id for x in invoice.move_id.line_id]
            res[invoice.id] = data_lines
        return res

    def _get_dates(self, cr, uid, ids, field, arg, context=None):
        """
        This function _get_dates: Return a dict mapping the id of the
        invoice with the payment term dates.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param field: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone
        @return: Return a dict mapping the invoice id with the
        payment term dates related.
        """
        res = {}
        pt_obj = self.pool.get('account.payment.term')
        invoice_obj_list = self.browse(cr, uid, ids, context=context)
        for inv in invoice_obj_list:
            payment_term_id = inv.payment_term and inv.payment_term.id or False
            if payment_term_id:
                date_invoice = inv.date_invoice
                payment_term_list = pt_obj.compute(cr, uid, payment_term_id,
                                               value=1, date_ref=date_invoice)
                if payment_term_list:
                    dates = ''
                    payment_term_dates = \
                                        [line[0] for line in payment_term_list]
                    payment_term_dates.sort()
                    for p in payment_term_dates:
                        dates += " %s\n" % string.ljust(p, 80)
                    res[inv.id] = dates.encode('utf-8')
        return res

    def action_proform2_draft(self, cr, uid, ids, *args):
        """
        This function action_proform2_draft: A workflow method that move the
        correspondent invoices from proform2 state back to draft state.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param *args: An optional dictionary,
        @return: Return True.
                type: boolean
        """
        self.write(cr, uid, ids, {'state': 'draft'})
        wf_service = netsvc.LocalService("workflow")
        for inv_id in ids:
            wf_service.trg_delete(uid, 'account.invoice', inv_id, cr)
            wf_service.trg_create(uid, 'account.invoice', inv_id, cr)
        return True


    _columns = {
        'state': fields.selection([
            ('draft', 'Draft'),
            ('proforma', 'Pro-forma'),
            ('proforma2', 'Pro-forma'),
            ('pending', 'Pending'),
            ('open', 'Open'),
            ('paid', 'Paid'),
            ('cancel', 'Cancelled')
            ], 'State', select=True, readonly=True,
            help=' * The \'Draft\' state is used when a user is encoding a new and unconfirmed Invoice. \
            \n* The \'Pro-forma\' when invoice is in Pro-forma state,invoice does not have an invoice number. \
            \n* The \'Open\' state is used when user create invoice,a invoice number is generated.Its in open state till user does not pay invoice. \
            \n* The \'Paid\' state is set automatically when the invoice is paid. Its related journal entries may or may not be reconciled. \
            \n* The \'Cancelled\' state is used when user cancel invoice.'),
       'emission_date_invoice':
            fields.date('Emission Date', readonly=True,
                        states={'draft': [('readonly', False)],
                                'pending': [('readonly', False)]}, select=True,
                        help="Invoice creation date \n Keep empty to use the current date after open the invoice"),
#       'valid_date_invoice': fields.date('Valid Date', readonly=True, select=True,help="Keep empty to use the current date"),
       'date_invoice':
            fields.date('Invoice Date', readonly=True,
                                states={'draft': [('readonly', False)],
                                        'pending': [('readonly', False)]},
                                   select=True,
                                   help="Keep empty to use the current date"),
       'payment_instrument':
            fields.char('Payment instrument', size=256, readonly=True,
                    states={'draft': [('readonly', False)]},
                help="Specifies the instrument from which it agreed to pay."),
       'reference_number':
            fields.char('Reference Number', size=20, readonly=True,
                        states={'draft': [('readonly', False)]},
                        help="Serial number pre-printed model if it is a bill of sale, and in the case of the purchase invoice is the number of the supplier's invoice."),
       'type': fields.selection([
            ('out_invoice', 'Customer Invoice'),
            ('in_invoice', 'Supplier Invoice'),
            ('out_refund', 'Customer Refund'),
            ('in_refund', 'Supplier Refund'),
            ], 'Type', select=True, change_default=True),
        'currency_id':
            fields.many2one('res.currency', 'Currency', required=True,
                        readonly=True, states={'draft': [('readonly', False)]},
                        help="Currency in which the bill is performed. Default is selected base currency of the entity, if you want to work with the two currencies should leave this field as it appears by default. If you want to work with another currency other than the base and the alternative of the company must select the desired currency."),
        'journal_id':
            fields.many2one('account.journal', 'Journal', required=True,
                        readonly=True, states={'draft': [('readonly', False)]},
                        help="Journal where collected daily accounting entries. This field is automatically loaded by the daily sales / purchase existing, giving the possibility to switch to another Journal."),
        'number':
            fields.related('move_id', 'name', type='char', readonly=True,
               size=64, relation='account.move', store=True, string='Number',
               help="Invoice number. This number is automatically generated from daily once the invoice has been validated and is not editable. Example for diary of Sale, the number generated has the following format: VENT / Current year / row."),
        'all_move_lines':
            fields.function(_get_move_lines, type='many2many',
                        relation='account.move.line', string='Entry Lines'),
        'projection_date':
            fields.date('Projection Date', readonly=True,
                        states={'draft': [('readonly', False)],
                                'open': [('readonly', False)],
                                'pending': [('readonly', False)]}, select=True,
                        help="Projection date of payment of the invoice, leave empty if you want this be equal to Due Date when the invoice is validated."),
        'payment_term_dates':
            fields.function(_get_dates, type='text',
                    string='Payment Term Dates', method=True, readonly=True),
    }

    # _defaults = {
    #     'client_recovery_date': _get_recovery_date,
    # }

    _constraints = [
        (_check_date_due, _("Due date must be greater than emission date."),
        ['date_due', 'emission_date_invoice']),
        (_check_date_invoice,
         _("Emission date must be less than Invoice date."),
        ['date_invoice', 'emission_date_invoice']),
        (_check_period, _("Invoice date does not belong to selected period!"),
        ['date_invoice', 'period_id']),
        (_check_date_projection,
         _("Projection date must be greater than emission date "
           "and less than Due date."),
        ['date_due', 'emission_date_invoice', 'projection_date']),

    ]

    def view_header_get(self, cr, uid, view_id, view_type, context=None):
        """This function action_proform2_draft: Change the window title
        depends on the context (Plural or Single).
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param view_id: the current view id,
        @param view_type: the current view type,
        @param context: context arguments, like lang, time zone
        @return: Return True.
                type: boolean
        """
        def get_header(invoice_type, plural):
            if invoice_type == 'in_refund':
                return 'Supplier Refund' if plural == False else \
                                                        'Supplier Refunds'
            elif invoice_type == 'out_refund':
                return 'Customer Refund' if plural == False else \
                                                        'Customer Refunds'
            elif invoice_type == 'in_invoice':
                return 'Supplier Invoice' if plural == False else \
                                                        'Supplier Invoices'
            elif invoice_type == 'out_invoice':
                return 'Customer Invoice' if plural == False else \
                                                        'Customer Invoices'
            return False

        if context == None:
            context = {}
        header = False
        if view_type == 'form':
            invoice_type = context.get('default_type')
            header = _(get_header(invoice_type, False))
        elif view_type in ['tree', 'search', 'graph', 'calendar']:
            invoice_type = context.get('default_type')
            header = _(get_header(invoice_type, True))
        return header

#    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
#                        context=None, toolbar=False, submenu=False):
#        res = super(df_account_invoice, self).fields_view_get(cr, uid,
#view_id, view_type, context, toolbar, submenu)
#        if view_type in ['form']:
#            if context == None:
#                context = {}
#            if context and 'type' in context:
#                type = context.get('type')
#                document = etree.XML(res['arch'])
#                domain = "[('income', '=', True)]"
#                if type == 'out_invoice':
#                    domain = "[('outcome', '=', True)]"
# #  indicator_node = document.xpath("//field[@name='indicator_id']")[0]
# #                indicator_node.set('domain', domain)
#                res['arch'] = etree.tostring(document)
#        return res

    def check_existence_product(self, cr, uid, ids, context=None):
        return True

    def action_move_create(self, cr, uid, ids, context=None):
        """
        This function action_move_create: Create the correspondent account move
        for each invoice in ids.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone
        @return: Return True.
                type: boolean
        """
        res_users_obj = self.pool.get('res.users')
        ait_obj = self.pool.get('account.invoice.tax')
        cur_obj = self.pool.get('res.currency')
        period_obj = self.pool.get('account.period')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        payment_term_obj = self.pool.get('account.payment.term')
        journal_obj = self.pool.get('account.journal')
        move_obj = self.pool.get('account.move')
        if not context:
            context = {}
            context.update({'lang': user.context_lang})

        last_validated_invoice_id = self.search(cr, uid,
                                        [('state', 'in', ['open'])], 0, 1,
                                        'number desc', context)
        if last_validated_invoice_id:
            last_validated_invoice = self.read(cr, uid,
                                  last_validated_invoice_id,
                                  ['date_invoice', 'emission_date_invoice'],
                                  context)
        for inv in self.browse(cr, uid, ids, context=context):
            if not inv.journal_id.sequence_id:
                raise osv.except_osv(_('Error !'),
                                     _("Please define sequence on the journal "
                                     "related to this invoice."))
            if not inv.invoice_line:
                raise osv.except_osv(_('No Invoice Lines !'),
                                     _('Please create some invoice lines.'))
            self.validate_amount(inv, context)
            if last_validated_invoice_id:
                last_invoice_date = datetime.strptime(last_validated_invoice[0]['date_invoice'], '%Y-%m-%d')
                last_invoice_emission_date = datetime.strptime(last_validated_invoice[0]['emission_date_invoice'], '%Y-%m-%d')
                if inv.date_invoice:
                    invoice_date = isinstance(inv.date_invoice, str) and \
                                datetime.strptime(inv.date_invoice, '%Y-%m-%d')
                else:
                    invoice_date = datetime.strptime(time.strftime('%Y-%m-%d'),
                                                     '%Y-%m-%d')
                if inv.emission_date_invoice:
                    invoice_emission_date = \
                            isinstance(inv.emission_date_invoice, str) and \
                            datetime.strptime(inv.emission_date_invoice,
                                              '%Y-%m-%d')
                else:
                    invoice_emission_date = \
                            datetime.strptime(time.strftime('%Y-%m-%d'),
                                              '%Y-%m-%d')
                if last_invoice_date > invoice_date:
                    raise osv.except_osv(_('Error !'),
                             _("Date invoice must be greater than "
                             "or equal to the last validated invoice."))
                if inv.emission_date_invoice and \
                            last_invoice_emission_date > invoice_emission_date:
                    raise osv.except_osv(_('Error !'),
                             _("Emission date invoice must be greater than "
                               "or equal to the last validated invoice."))
            self.check_existence_product(cr, uid, ids, context=context)

#            account.invoice original method
            if not inv.journal_id.sequence_id:
                raise osv.except_osv(_('Error !'),
                                     _("Please define sequence on the journal "
                                       "related to this invoice."))
            if not inv.invoice_line:
                raise osv.except_osv(_('No Invoice Lines !'),
                                     _('Please create some invoice lines.'))
            if inv.move_id:
                continue
            ctx = context.copy()
            ctx.update({'lang': inv.partner_id.lang})
            if not inv.date_invoice:
                self.write(cr, uid, [inv.id],
                           {'date_invoice': fields.date.context_today(self, cr,
                                                      uid, context=context)},
                           context=context)
            company_currency = inv.company_id.currency_id.id
# create the analytical lines
# one move line per invoice line
            iml = self._get_analytic_lines(cr, uid, inv.id, context=ctx)
# check if taxes are all computed
            compute_taxes = ait_obj.compute(cr, uid, inv.id, context=context)
            self.check_tax_lines(cr, uid, inv, compute_taxes, ait_obj)
            # I disabled the check_total feature
            # if inv.type in ('in_invoice', 'in_refund') and abs(inv.check_total - inv.amount_total) >= (inv.currency_id.rounding/2.0):
            #    raise osv.except_osv(_('Bad total !'), _('Please verify the price of the invoice !\nThe real total does not match the computed total.'))
            if inv.payment_term:
                total_fixed = total_percent = 0
                for line in inv.payment_term.line_ids:
                    if line.value == 'fixed':
                        total_fixed += line.value_amount
                    if line.value == 'procent':
                        total_percent += line.value_amount
                total_fixed = (total_fixed * 100) / (inv.amount_total or 1.0)
                if (total_fixed + total_percent) > 100:
                    raise osv.except_osv(_('Error !'), _("Can not create the invoice !\nThe related payment term is probably misconfigured as it gives a computed amount greater than the total invoiced amount. The latest line of your payment term must be of type 'balance' to avoid rounding issues."))
            # one move line per tax line
            iml += ait_obj.move_line_get(cr, uid, inv.id)
            entry_type = ''
            if inv.type in ('in_invoice', 'in_refund'):
                ref = inv.reference and inv.reference or inv.name
                entry_type = 'journal_pur_voucher'
                if inv.type == 'in_refund':
                    entry_type = 'cont_voucher'
            else:
                ref = self._convert_ref(cr, uid, inv.number)
                entry_type = 'journal_sale_vou'
                if inv.type == 'out_refund':
                    entry_type = 'cont_voucher'
            diff_currency_p = inv.currency_id.id <> company_currency
# create one move line for the total and possibly adjust the other lines amount
            total = 0
            total_currency = 0
            total, total_currency, iml = self.compute_invoice_totals(cr, uid,
                                             inv, company_currency, ref, iml)
            acc_id = inv.account_id.id
            name = inv['name'] or '/'
            totlines = False
            if inv.payment_term:
                totlines = payment_term_obj.compute(cr, uid,
                                                inv.payment_term.id, total,
                                                inv.date_invoice or False,
                                                context=ctx)
            if totlines:
                res_amount_currency = total_currency
                i = 0
                ctx.update({'date': inv.date_invoice})
                for t in totlines:
                    if inv.currency_id.id != company_currency:
                        amount_currency = cur_obj.compute(cr, uid,
                                          company_currency, inv.currency_id.id,
                                          t[1], context=ctx)
                    else:
                        amount_currency = False

                    # last line add the diff
                    res_amount_currency -= amount_currency or 0
                    i += 1
                    if i == len(totlines):
                        amount_currency += res_amount_currency
                    iml.append({
                      'type': 'dest',
                      'name': name,
                      'price': t[1],
                      'account_id': acc_id,
                      'date_maturity': t[0],
                      'amount_currency': diff_currency_p \
                                and amount_currency or False,
                      'currency_id': diff_currency_p \
                                and inv.currency_id.id or False,
                      'ref': ref,
                      })
            else:
                iml.append({
                   'type': 'dest',
                   'name': name,
                   'price': total,
                   'account_id': acc_id,
                   'date_maturity': inv.date_due or time.strftime('%Y-%m-%d'),
                   'amount_currency': diff_currency_p \
                           and total_currency or False,
                   'currency_id': diff_currency_p \
                           and inv.currency_id.id or False,
                   'ref': ref,
                   })

            date = inv.date_invoice or time.strftime('%Y-%m-%d')
            part = inv.partner_id.id
            line = map(lambda x: (0, 0, self.line_get_convert(cr, uid, x, part,
                                                      date, context=ctx)), iml)
            line = self.group_lines(cr, uid, iml, line, inv)
            journal_id = inv.journal_id.id
            journal = journal_obj.browse(cr, uid, journal_id, context=ctx)
            if journal.centralisation:
                raise osv.except_osv(_('UserError'),
                                     _('You cannot create an invoice on a centralised journal. Uncheck the centralised counterpart box in the related journal from the configuration menu.'))
            line = self.finalize_invoice_move_lines(cr, uid, inv, line)
            move = {
               'ref': inv.reference and inv.reference or inv.name,
               'line_id': line,
               'journal_id': journal_id,
               'date': date,
               'narration': inv.type,
               'module': 'invoice'
                    }
            period_id = inv.period_id and inv.period_id.id or False
            ctx.update({'company_id': inv.company_id.id})
            context.update({'company_id': inv.company_id.id})
            if not period_id:
                period_ids = period_obj.find(cr, uid, inv.date_invoice,
                                             context)
                period_id = period_ids and period_ids[0] or False
            if period_id:
                move['period_id'] = period_id
                for i in line:
                    i[2]['period_id'] = period_id
            move_id = move_obj.create(cr, uid, move, context=ctx)
            new_move_name = move_obj.browse(cr, uid, move_id, context=ctx).name
# make the invoice point to that move
            self.write(cr, uid, [inv.id], {'move_id': move_id,
                                           'period_id': period_id,
                                           'move_name': new_move_name},
                       context=ctx)
# Pass invoice in context in method post: used if you want to get the same
# account move reference when creating the same invoice after a cancelled one:
            ctx.update({'invoice': inv})
            ctx.update({'write': 'sale' if inv.type in ['out_invoice',
                                                       'out_refund'] else \
                        'purchase'})
            move_obj.post(cr, uid, [move_id], context=ctx)

            if inv.period_id:
                if inv.date_invoice < inv.period_id.date_start or \
                                inv.date_invoice > inv.period_id.date_stop:
                    raise osv.except_osv(_('ERROR'),
                                 _('Invoice date must be in selected period'))
            if not inv.emission_date_invoice:
                current_date = fields.date.context_today(self, cr, uid,
                                                         context=context)
                if inv.date_due and current_date > inv.date_due:
                    raise osv.except_osv(_('ERROR'),
                             _('Due date must be greater than emission date.'))
                self.write(cr, uid, [inv.id],
                           {'emission_date_invoice': current_date},
                           context=context)
            else:
                if inv.date_due and inv.emission_date_invoice > inv.date_due:
                    raise osv.except_osv(_('ERROR'),
                             _('Due date must be greater than emission date.'))
            if not inv.date_due:
                current_date = inv.emission_date_invoice or \
                    fields.date.context_today(self, cr, uid, context=context)
                if not inv.payment_term:
                    due_date = (datetime.strptime(current_date,
                                          '%Y-%m-%d') + relativedelta(days=30))
                else:
                    due_date = \
                        self.pool.get('account.payment.term').compute(cr, uid,
                                                  inv.payment_term, value=1,
                                                  date_ref=current_date)
#17 if inv.emission_date_invoice and inv.emission_date_invoice > due_date:
#raise osv.except_osv(_('ERROR'),
#_('Due date must be greater than emission date.'))
                self.write(cr, uid, [inv.id], {'date_due': due_date},
                           context=context)
            else:
                if inv.emission_date_invoice and \
                                    inv.emission_date_invoice > inv.date_due:
                    raise osv.except_osv(_('ERROR'),
                             _('Due date must be greater than emission date.'))
            if not inv.projection_date:
                if inv.date_due:
                    projection_date = inv.date_due
                else:
                    current_date = inv.emission_date_invoice or \
                            fields.date.context_today(self, cr, uid,
                                                      context=context)
                    if not inv.payment_term:
                        projection_date = (datetime.strptime(current_date,
                                         '%Y-%m-%d') + relativedelta(days=30))
                    else:
                        projection_date = \
                            self.pool.get('account.payment.term').compute(cr,
                                              uid, inv.payment_term,
                                              value=1, date_ref=current_date)
                self.write(cr, uid, [inv.id],
                       {'projection_date': projection_date}, context=context)
            else:
                if inv.emission_date_invoice and \
                            inv.emission_date_invoice > inv.projection_date:
                    raise osv.except_osv(_('ERROR'),
                             _('Due date must be greater than emission date.'))
        self._log_event(cr, uid, ids)
        return True

    def action_number(self, cr, uid, ids, context=None):
        """
        This function action_number: Create the correspondent account move
        for each invoice in ids.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone
        @return: Return True.
                type: boolean
        """
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        res = super(df_account_invoice, self).action_number(cr, uid, ids,
                                                            context)
        move_obj = self.pool.get('account.move')

        for invoice in self.browse(cr, uid, ids, context=context):
            if invoice['type'] in ('in_invoice', 'in_refund'):
                narration = (_('Generated from Purchase invoice number %s') % (invoice.number))
                context.update({'write': 'purchase'})
            else:
                narration = (_('Generated from Sale invoice number %s') % (invoice.number))
                context.update({'write': 'sale'})
            move_obj.write(cr, uid, [invoice.move_id.id],
                           {'narration': narration}, context=context)
            del(context['write'])
        return res

    def action_date_assign(self, cr, uid, ids, context=None, *args):
        return super(df_account_invoice, self).action_date_assign(cr, uid, ids,
                                                                  *args)

    # def action_cancel(self, cr, uid, ids, context=None, *args):
    # return super(df_account_invoice, self).action_cancel(cr, uid, ids, *args)

    def onchange_payment_term_date_invoice(self, cr, uid, ids, payment_term,
                                           date_invoice, context=None):
        """
        This function onchange_payment_term_date_invoice: This method call the
        original method on account_invoice class and update the dictionary
        values with the id of the property
        'property_account_long_term_receivable' or
        'property_account_long_term_payable'
        depending on invoice type.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param payment_term: payment term id of actual account_invoice object,
        @param date_invoice: reception date value of actual account_invoice
        object,
        @param context: context arguments, like lang, time zone
        @return: Return dictionary with updated values.
                type: dict
        """
        res = super(df_account_invoice,
                     self).onchange_payment_term_date_invoice(cr, uid, ids,
                                                  payment_term, date_invoice)
        if not date_invoice:
            date_invoice = datetime.strptime(time.strftime('%Y-%m-%d'),
                                             '%Y-%m-%d')
        inv = self.browse(cr, uid, ids, context=context)
        if 'value' in res and 'date_due' in res['value']:
            if isinstance(date_invoice, str):
                date_invoice = datetime.strptime(date_invoice, '%Y-%m-%d')
            if (datetime.strptime(res['value']['date_due'],
                              '%Y-%m-%d') - date_invoice) >= timedelta(360):
                if inv.type in ['out_invoice']:
                    if inv.partner_id.property_account_long_term_receivable:
                        res['value']['account_id'] = \
                        inv.partner_id.property_account_long_term_receivable.id
                elif inv.type in ['in_invoice']:
                    if inv.partner_id.property_account_long_term_payable:
                        res['value']['account_id'] = \
                        inv.partner_id.property_account_long_term_payable.id
        return res

    def onchange_company_id(self, cr, uid, ids, company_id, part_id, type,
                            invoice_line, currency_id, context=None):
        """
        This function onchange_company_id: controls the internal company
        change to create account invoice.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param company_id: company id of actual account_invoice object,
        @param part_id: partner id of actual account_invoice object,
        @param type: internal type entered by the user,
        @param invoice_line: invoice lines of actual account_invoice object,
        @param currency_id: currency id entered by the user,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that contains definition for domain and
        value field.
                 type: dict
        """
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        if context is None:
            context = {}
        context.update({'lang': user.context_lang})
        val = {}
        dom = {}
        obj_journal = self.pool.get('account.journal')
        account_obj = self.pool.get('account.account')
        inv_line_obj = self.pool.get('account.invoice.line')
        if company_id and part_id and type:
            acc_id = False
            partner_obj = self.pool.get('res.partner').browse(cr, uid, part_id)
            if partner_obj.property_account_payable and \
                                    partner_obj.property_account_receivable:
                if partner_obj.property_account_payable.company_id.id != company_id and partner_obj.property_account_receivable.company_id.id != company_id:
                    property_obj = self.pool.get('ir.property')
                    rec_pro_id = property_obj.search(cr, uid,
                                 [('name', '=', 'property_account_receivable'),
                                  ('res_id', '=',
                                        'res.partner,' + str(part_id) + ''),
                                  ('company_id', '=', company_id)])
                    pay_pro_id = property_obj.search(cr, uid,
                                 [('name', '=', 'property_account_payable'),
                                  ('res_id', '=',
                                        'res.partner,' + str(part_id) + ''),
                                  ('company_id', '=', company_id)])
                    if not rec_pro_id:
                        rec_pro_id = property_obj.search(cr, uid,
                                 [('name', '=', 'property_account_receivable'),
                                  ('company_id', '=', company_id)])
                    if not pay_pro_id:
                        pay_pro_id = property_obj.search(cr, uid,
                                 [('name', '=', 'property_account_payable'),
                                  ('company_id', '=', company_id)])
                    if rec_pro_id:
                        rec_line_data = property_obj.read(cr, uid, rec_pro_id,
                                  ['name', 'value_reference', 'res_id'])
                        rec_res_id = rec_line_data and rec_line_data[0].get('value_reference', False) and int(rec_line_data[0]['value_reference'].split(',')[1]) or False
                    else:
                        rec_res_id = partner_obj.property_account_receivable.id

                    if pay_pro_id:
                        pay_line_data = property_obj.read(cr, uid, pay_pro_id,
                                  ['name', 'value_reference', 'res_id'])
                        pay_res_id = pay_line_data and pay_line_data[0].get('value_reference', False) and int(pay_line_data[0]['value_reference'].split(',')[1]) or False
                    else:
                        partner_obj.property_account_payable.id

                    flag1 = False
                    if partner_obj.customer and not rec_res_id:
                        flag1 = True
                    if partner_obj.supplier and not pay_res_id:
                        flag1 = True
                    if flag1:
                        raise osv.except_osv(_('Configuration Error !'),
                            _('Can not find a chart of account, you should create one from the configuration of the accounting menu.'))
                    if type in ('out_invoice', 'out_refund'):
                        acc_id = rec_res_id
                    else:
                        acc_id = pay_res_id
                    val = {'account_id': acc_id}
        if ids:
            if company_id:
                inv_obj = self.browse(cr, uid, ids)
                for line in inv_obj[0].invoice_line:
                    if line.account_id:
                        if line.account_id.company_id.id != company_id:
                            result_id = account_obj.search(cr, uid,
                                       [('name', '=', line.account_id.name),
                                        ('company_id', '=', company_id)])
                            if not result_id:
                                raise osv.except_osv(_('Configuration Error !'),
                                    _('Can not find a chart of account, you should create one from the configuration of the accounting menu.'))
                            inv_line_obj.write(cr, uid, [line.id],
                                               {'account_id': result_id[-1]})
            else:
                if invoice_line:
                    for inv_line in invoice_line:
                        obj_l = account_obj.browse(cr, uid,
                                                   inv_line[2]['account_id'])
                        if obj_l.company_id.id != company_id:
                            raise osv.except_osv(_('Configuration Error !'),
                                _('Invoice line account company does not match with invoice company.'))
                        else:
                            continue

        if company_id and type:
            if type in ('out_invoice'):
                journal_type = 'sale'
                journal_type_message = _('Sale')
            elif type in ('out_refund'):
                journal_type = 'sale_refund'
                journal_type_message = _('Sale refund')
            elif type in ('in_refund'):
                journal_type = 'purchase_refund'
                journal_type_message = _('Purchase refund')
            else:
                journal_type = 'purchase'
                journal_type_message = _('Purchase')
            journal_ids = obj_journal.search(cr, uid,
                                 [('company_id', '=', company_id),
                                  ('type', '=', journal_type)])
            if journal_ids:
                val['journal_id'] = journal_ids[0]
            ir_values_obj = self.pool.get('ir.values')
            res_journal_default = ir_values_obj.get(cr, uid, 'default',
                                    'type=%s' % (type), ['account.invoice'])
            for r in res_journal_default:
                if r[1] == 'journal_id' and r[2] in journal_ids:
                    val['journal_id'] = r[2]
            if not val.get('journal_id', False):
                raise osv.except_osv(_('Configuration Error !'),
                             (_('Can\'t find any account journal of %s type for this company.\n\nYou can create one in the menu: \nConfiguration\Financial Accounting\Accounts\Journals.') % (journal_type_message)))
            dom = {'journal_id':  [('id', 'in', journal_ids)]}
        else:
            journal_ids = obj_journal.search(cr, uid, [])

        return {'value': val, 'domain': dom}

    def onchange_partner_id(self, cr, uid, ids, type, partner_id, \
            date_invoice=False, payment_term=False, partner_bank_id=False,
            company_id=False, context=None):
        """
        This function onchange_partner_id: controls the internal partner
        change to create account invoice.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param type: internal type entered by the user,
        @param partner_id: partner id of actual account_invoice object,
        @param date_invoice: reception date value of actual account_invoice
        object,
        @param payment_term: payment term id of actual account_invoice object,,
        @param partner_bank_id: partner bank account entered by the user,
        @param company_id: company id of actual account_invoice object,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that contains definition for domain and
        value field.
                 type: dict
        """
        if context is None:
            context = {}
        invoice_addr_id = False
        contact_addr_id = False
        partner_payment_term = False
        acc_id = False
        bank_id = False
        rec_pro_id = False
        pay_pro_id = False
        fiscal_position = False

        opt = [('uid', str(uid))]
        if partner_id:

            opt.insert(0, ('id', partner_id))
            res = self.pool.get('res.partner').address_get(cr, uid,
                                       [partner_id], ['contact', 'invoice'])
            contact_addr_id = res['contact']
            invoice_addr_id = res['invoice']
            p = self.pool.get('res.partner').browse(cr, uid, partner_id)
            if company_id:
                property_obj = self.pool.get('ir.property')
                if p.property_account_receivable and \
                    p.property_account_receivable.company_id.id != company_id:
                    rec_pro_id = property_obj.search(cr, uid,
                                 [('name', '=', 'property_account_receivable'),
                                  ('res_id', '=',
                                        'res.partner,' + str(partner_id) + ''),
                                  ('company_id', '=', company_id)])
                    if not rec_pro_id:
                        rec_pro_id = property_obj.search(cr, uid,
                                 [('name', '=', 'property_account_receivable'),
                                  ('company_id', '=', company_id)])
                if p.property_account_payable and \
                        p.property_account_payable.company_id.id != company_id:
                    pay_pro_id = property_obj.search(cr, uid,
                                 [('name', '=', 'property_account_payable'),
                                  ('res_id', '=',
                                        'res.partner,' + str(partner_id) + ''),
                                  ('company_id', '=', company_id)])
                    if not pay_pro_id:
                        pay_pro_id = property_obj.search(cr, uid,
                                 [('name', '=', 'property_account_payable'),
                                  ('company_id', '=', company_id)])

                if rec_pro_id:
                    rec_line_data = property_obj.read(cr, uid, rec_pro_id,
                                  ['name', 'value_reference', 'res_id'])
                    rec_res_id = rec_line_data and rec_line_data[0].get('value_reference', False) and int(rec_line_data[0]['value_reference'].split(',')[1]) or False
                else:
                    rec_res_id = p.property_account_receivable.id

                if pay_pro_id:
                    pay_line_data = property_obj.read(cr, uid, pay_pro_id,
                                  ['name', 'value_reference', 'res_id'])
                    pay_res_id = pay_line_data and pay_line_data[0].get('value_reference', False) and int(pay_line_data[0]['value_reference'].split(',')[1]) or False
                else:
                    pay_res_id = p.property_account_payable.id

                flag = False
                if p.customer and not rec_res_id:
                    flag = True
                if p.supplier and not pay_res_id:
                    flag = True

                if flag:
                    raise osv.except_osv(_('Configuration Error !'),
                                 _("Can not find a chart of accounts "
                                   "for this company, you should create one."))
                account_obj = self.pool.get('account.account')
                rec_obj_acc = account_obj.browse(cr, uid, [rec_res_id],
                                                 context=context)
                pay_obj_acc = account_obj.browse(cr, uid, [pay_res_id],
                                                 context=context)
                if rec_obj_acc:
                    p.property_account_receivable = rec_obj_acc[0]
                if pay_obj_acc:
                    p.property_account_payable = pay_obj_acc[0]

            if type in ('out_invoice', 'out_refund'):
                acc_id = p.property_account_receivable.id if \
                                    p.property_account_receivable else False
            else:
                acc_id = p.property_account_payable.id if \
                                    p.property_account_payable else False
            fiscal_position = p.property_account_position and \
                                    p.property_account_position.id or False
            partner_payment_term = p.property_payment_term and \
                                    p.property_payment_term.id or False
            if p.bank_ids:
                bank_id = p.bank_ids[0].id

        result = {'value': {
            'address_contact_id': contact_addr_id,
            'address_invoice_id': invoice_addr_id,
            'account_id': acc_id,
            'payment_term': partner_payment_term,
            'fiscal_position': fiscal_position
            }
        }

        if type in ('in_invoice', 'in_refund'):
            result['value']['partner_bank_id'] = bank_id

        if payment_term != partner_payment_term:
            if partner_payment_term:
                to_update = self.onchange_payment_term_date_invoice(
                    cr, uid, ids, partner_payment_term, date_invoice)
                result['value'].update(to_update['value'])
            else:
                result['value']['date_due'] = False

        if partner_bank_id != bank_id:
            to_update = self.onchange_partner_bank(cr, uid, ids, bank_id)
            result['value'].update(to_update['value'])
        return result

    def validate_amount(self, inv, context):
        """
        This function validate_amount: Check if the invoice lines import is
        less or equal to cero.
        @param self: the self object of class Python,
        @param inv: actual account invoice object,
        @return: None
        @exceptions: if invoice lines have an import <= than 0.
        """
        if inv.amount_untaxed <= 0.0:
            raise osv.except_osv(_('Invoice Lines with amount 0.0 !'),
                                 _('Please add import to invoice lines.'))

    def line_get_convert(self, cr, uid, x, part, date, context=None):
        """
        This function line_get_convert: Update the dictionary values returned
        by the parent
        function with the indicator id,
        @param inv: actual account invoice object,
        @return: Returns a dict with the updated values
        """
        convert_line = super(df_account_invoice, self).line_get_convert(cr,
                                                uid, x, part, date, context)
        convert_line.update({
                'indicator_id': x.get('indicator_id', False)
            })
        return convert_line

    def test_paid(self, cr, uid, ids, context=None, *args):
        return super(df_account_invoice, self).test_paid(cr, uid, ids, *args)

    def move_line_id_payment_get(self, cr, uid, ids, context=None, *args):
        return super(df_account_invoice, self).move_line_id_payment_get(cr,
                                                            uid, ids, *args)

    def invoice_proform(self, cr, uid, ids, context=None):
        """
        This function invoice_proform: Move account invoice instances to
        'proform2' state.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that contains definition for domain and
        value field.
                 type: dict
        @exceptions: if some if the invoice instances has not lines.
        """
        invoices = self.browse(cr, uid, ids, context)
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        for invoice in invoices:
            if not invoice.invoice_line:
                raise osv.except_osv(_('No Invoice Lines !'),
                                     _('Please create some invoice lines.'))
        self.write(cr, uid, ids, {'state': 'proforma2'}, context)

    def action_cancel(self, cr, uid, ids, context=None):
        """
        This function action_cancel: Move account invoice instances to
        'cencel' state.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that contains definition for domain and
        value field.
                 type: dict
        @exceptions: if some if the invoice instances has not lines.
        """
        context = {}  # TODO: Use context from arguments
        account_move_obj = self.pool.get('account.move')
        invoices = self.read(cr, uid, ids, ['move_id', 'payment_ids', 'type'])
        move_ids = []  # ones that we will need to remove
        for i in invoices:
            if i['move_id']:
                move_ids.append(i['move_id'][0])
            if i['payment_ids']:
                account_move_line_obj = self.pool.get('account.move.line')
                pay_ids = account_move_line_obj.browse(cr, uid,
                                                       i['payment_ids'])
                for move_line in pay_ids:
                    if move_line.reconcile_partial_id and \
                            move_line.reconcile_partial_id.line_partial_ids:
                        raise osv.except_osv(_('Error !'), _('You can not cancel an invoice which is partially paid! You need to unreconcile related payment entries first!'))
        context.update({'write': 'sale' if invoices[0]['type'] in \
                                ['out_invoice', 'out_refund'] else 'purchase'})
        # First, set the invoices as cancelled and detach the move ids
        self.write(cr, uid, ids, {'state': 'cancel'})
        date = time.strftime('%Y-%m-%d')
        if len(move_ids):
            account_move_obj.revert_move(cr, uid, move_ids, None, None, date,
                                         True, context)
        del(context['write'])
        self._log_event(cr, uid, ids, -1.0, 'Cancel Invoice')
        return True
df_account_invoice()


class df_account_invoice_line(osv.osv):
    _inherit = 'account.invoice.line'

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """
        This function fields_view_get: This function is responsible for
        creating the view for account.invoice.line model.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param view_id: Model View,
        @param view_type: Model Type View,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that contains the model view.
                type: dict
        """
        res = super(df_account_invoice_line, self).fields_view_get(cr, uid,
                                           view_id, view_type, context,
                                           toolbar=toolbar, submenu=submenu)
        if view_type in ['form']:
            doc = etree.XML(res['arch'])
            if 'type' in context and context.get('type', False) in \
                                                ['in_invoice', 'in_refund']:
                account_domain = "[('type', 'in', ['expense', 'other'])]"
            else:
                account_domain = "[('type', '=', 'income')]"
            account_node = doc.xpath("//field[@name='account_id']")[0]
            account_node.set('domain', account_domain)
            res['arch'] = etree.tostring(doc)
        # res['arch'] = res['arch'].encode('utf-8')
        return res

    def _amount_line(self, cr, uid, ids, field, arg, context=None):
        """
        This function _amount_line: This function return the
        total amount for each line in ids.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param context: context arguments, like lang, time zone
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that contains each line id with the
        amount value.
                type: dict
        """
        res = {}
        tax_obj = self.pool.get('account.tax')
        cur_obj = self.pool.get('res.currency')
        for line in self.browse(cr, uid, ids):
            price = line.price_unit * (1 + (line.discount or 0.0) / 100.0)
            taxes = tax_obj.compute_all(cr, uid, line.invoice_line_tax_id,
                                price, line.quantity, product=line.product_id,
                                address_id=line.invoice_id.address_invoice_id,
                                partner=line.invoice_id.partner_id)
            res[line.id] = taxes['total']
            if line.invoice_id:
                cur = line.invoice_id.currency_id
                res[line.id] = cur_obj.round(cr, uid, cur, res[line.id])
        return res

    def _price_unit_default(self, cr, uid, context=None):
        """
        This function _price_unit_default: This function return the
        default price unit for each line if check_total flag is in the
        context dict.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param context: context arguments, like lang, time zone
        @param context: context arguments, like lang, time zone
        @return: Returns the default price unit.
                type: float
        """
        if context is None:
            context = {}
        if context.get('check_total', False):
            t = context['check_total']
            for l in context.get('invoice_line', {}):
                if isinstance(l, (list, tuple)) and len(l) >= 3 and l[2]:
                    tax_obj = self.pool.get('account.tax')
                    p = l[2].get('price_unit', 0) * (1 + l[2].get('discount',
                                                                  0) / 100.0)
                    t = t - (p * l[2].get('quantity'))
                    taxes = l[2].get('invoice_line_tax_id')
                    if len(taxes[0]) >= 3 and taxes[0][2]:
                        taxes = tax_obj.browse(cr, uid, list(taxes[0][2]))
                        for tax in tax_obj.compute_all(cr, uid, taxes, p,
                                   l[2].get('quantity'),
                                   context.get('address_invoice_id', False),
                                   l[2].get('product_id', False),
                                   context.get('partner_id', False))['taxes']:
                            t = t - tax['amount']
            return t
        return 0

    def _check_price_unit(self, cr, uid, ids, context=None):
        """
        This function _check_price_unit: Check if the price unit in the product
        of invoice line is greater than zero.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param context: context arguments, like lang, time zone
        @param context: context arguments, like lang, time zone
        @return: Returns True if price unit is greater than zero, else False.
                type: boolean
        """
        # TODO : check condition and return boolean accordingly
        if context == None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        obj = self.browse(cr, uid, ids[0], context)
        return obj.price_unit > 0

    _columns = {
        'price_subtotal':
            fields.function(_amount_line, string='Subtotal', type="float",
                            digits_compute=dp.get_precision('Account'),
                            store=True),
        'discount':
            fields.float('Discount/Surcharge (%)',
                         digits_compute=dp.get_precision('Account'),
                         help="To discount still enter the number with (-) and to recharge still type the number with (+)."),
        'product_id':
            fields.many2one('product.product', 'Product',
                            ondelete='restrict', required=True),
    }

    _constraints = [
        (_check_price_unit,
            _("The unit price on detail lines must be greater than zero."),
            ['price_unit'])
    ]

    def move_line_get_item(self, cr, uid, line, context=None):
        """
        This function _check_price_unit: Update the invoice_line dictionary
        with indicator from the product depending on invoice type.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param line: invoice line object,
        @param context: context arguments, like lang, time zone
        @return: Returns True if price unit is greater than zero, else False.
                type: dict
        """
        invoice_line = super(df_account_invoice_line,
                             self).move_line_get_item(cr, uid, line, context)
        indicator = False
        if line.invoice_id.type in ('in_invoice', 'in_refund'):
            indicator = line.product_id.outcome_indicator_id and \
                                        line.product_id.outcome_indicator_id.id
        elif line.invoice_id.type in ('out_invoice', 'out_refund'):
            indicator = line.product_id.income_indicator_id and \
                                        line.product_id.income_indicator_id.id
        if indicator:
            invoice_line.update({
                    'indicator_id': indicator
                })
        return invoice_line

    def product_id_change(self, cr, uid, ids, product, uom, qty=0, name='',
                      type='out_invoice', partner_id=False, fposition_id=False,
                      price_unit=False, address_invoice_id=False,
                      currency_id=False, context=None, company_id=None):
        """
        This function product_id_change: Update the product price unit
        of the selected product and the unit of measure related with it.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param product: the selected product on the actual invoice line,
        @param uom: the selected unit of measure on the actual invoice line,
        @param qty: the quantity of products in actual invoice line,
        @param name: name,
        @param type: account invoice internal type,
        @param partner_id: the selected partner on the actual account invoice,
        @param fposition_id: the selected fiscal position id on
        the actual account invoice,
        @param price_unit: the price unit of the selected product on
        the actual account invoice line,
        @param address_invoice_id: the selected invoice address on
        the actual invoice,
        @param currency_id: the selected currency on the actual invoice,
        @param context: context arguments, like lang, time zone
        @param company_id: the company of the current user,
        @return: Returns a dictionary with the result of call the
        parent function, updated with warning key in case that the cost price
        of the product be greater than the selling price.
                type: dict
        """
        res = super(df_account_invoice_line, self).product_id_change(cr, uid,
                     ids, product, uom, qty, name, type, partner_id,
                     fposition_id, price_unit, address_invoice_id,
                     currency_id, context, company_id)
        if not product:
            if type in ('in_invoice', 'in_refund'):
                return {'value': {}, 'domain': {'product_uom': []}}
            else:
                return {'value': {'price_unit': 0.0},
                        'domain': {'product_uom': []}}

        product_obj = self.pool.get('product.product')
        product_obj = product_obj.browse(cr, uid, product, context=context)
        if (product_obj.standard_price) and \
                        (product_obj.list_price < product_obj.standard_price):
            warning = {
                   'title': _('Alert'),
                   'message': _("The selling price %s for product %s must be greater than the cost price %s.") % (product_obj.list_price,product_obj.name,product_obj.standard_price)
                }
            res['warning'] = warning

        return res

#    def onchange_price(self, cr, uid, ids, price_unit, product_id,
#                       context=None):
#        """
#       This function onchange_price: Check if the sell price of the product is
#        lower than the cost price on the selected product.
#        @param self: the self object of class Python,
#        @param cr: the current row, from the database cursor,
#        @param uid: the current users ID for security checks,
#        @param ids: document object ids,
#        @param price_unit: the price unit of the selected product on
#        the actual account invoice line,
#        @param product_id: the selected product on the actual invoice,
#        @param context: context arguments, like lang, time zone
#       @return: Returns a dictionary with the warning key updated in case that
#         the cost price of the product be greater than the selling price .
#                type: dict
#        """
#        res_users_obj = self.pool.get('res.users')
#        user = res_users_obj.browse(cr, uid, uid, context=context)
#
#        if not context:
#            context = {}
#            context.update({'lang': user.context_lang})
#
#        res = {}
#
#        if not product_id:
#            return res
#
#        product_product = self.pool.get('product.product')
#        product = product_product.browse(cr, uid, product_id, context)
#        if (product.standard_price) and (price_unit < product.standard_price):
#            warning = {
#                'title': _('Alert'),
#                'message': _("The selling price %s for product %s must be greater than the cost price %s.") % (price_unit,product.name,product.standard_price)
#                    }
#            res['warning'] = warning
#            res['value']['price_unit'] = product.standard_price
#
#        return res

df_account_invoice_line()


class df_account_invoice_tax(osv.osv):
    _name = "account.invoice.tax"
    _description = "Invoice Tax"
    _inherit = 'account.invoice.tax'

    _columns = {
        'indicator_id': fields.many2one('df.indicator', 'Indicator',
                                        required=True,)
    }
    
    def compute(self, cr, uid, invoice_id, context=None):
        """
        This function onchange_price: Check if the sell price of the product is
        lower than the cost price on the selected product.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param price_unit: the price unit of the selected product on
        the actual account invoice line,
        @param product_id: the selected product on the actual invoice,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary with the warning key updated in case that
         the cost price of the product be greater than the selling price .
                type: dict
        """
        tax_grouped = {}
        tax_obj = self.pool.get('account.tax')
        cur_obj = self.pool.get('res.currency')
        inv = self.pool.get('account.invoice').browse(cr, uid, invoice_id,
                                                      context=context)
        cur = inv.currency_id
        company_currency = inv.company_id.currency_id.id

        for line in inv.invoice_line:
            for tax in tax_obj.compute_all(cr, uid, line.invoice_line_tax_id,
                   (line.price_unit * (1 + (line.discount or 0.0) / 100.0)),
                   line.quantity, inv.address_invoice_id.id, line.product_id,
                   inv.partner_id)['taxes']:
#                # Read the indicator of the tax
#                ind_tax = self.pool.get('account.tax').read(cr, uid, tax['id'],
#                                                              ['indicator_id'])
#                val['indicator_id'] = ind_tax['id']
                tax['price_unit'] = cur_obj.round(cr, uid, cur,
                                                  tax['price_unit'])
                val = {}
                val['indicator_id'] = tax['indicator_id']
                val['invoice_id'] = inv.id
                val['name'] = tax['name']
                val['amount'] = tax['amount']
                val['manual'] = False
                val['sequence'] = tax['sequence']
                val['base'] = tax['price_unit'] * line['quantity']

                if inv.type in ('out_invoice', 'in_invoice'):
                    val['base_code_id'] = tax['base_code_id']
                    val['tax_code_id'] = tax['tax_code_id']
                    val['base_amount'] = cur_obj.compute(cr, uid,
                                 inv.currency_id.id, company_currency,
                                 val['base'] * tax['base_sign'],
                                 context={'date': inv.date_invoice or \
                                      time.strftime('%Y-%m-%d')}, round=False)
                    val['tax_amount'] = cur_obj.compute(cr, uid,
                                inv.currency_id.id, company_currency,
                                val['amount'] * tax['tax_sign'],
                                context={'date': inv.date_invoice or \
                                     time.strftime('%Y-%m-%d')}, round=False)
                    val['account_id'] = tax['account_collected_id'] or \
                                                            line.account_id.id
                else:
                    val['base_code_id'] = tax['ref_base_code_id']
                    val['tax_code_id'] = tax['ref_tax_code_id']
                    val['base_amount'] = cur_obj.compute(cr, uid,
                                 inv.currency_id.id, company_currency,
                                 val['base'] * tax['ref_base_sign'],
                                 context={'date': inv.date_invoice or \
                                      time.strftime('%Y-%m-%d')}, round=False)
                    val['tax_amount'] = cur_obj.compute(cr, uid,
                                inv.currency_id.id, company_currency,
                                val['amount'] * tax['ref_tax_sign'],
                                context={'date': inv.date_invoice or \
                                    time.strftime('%Y-%m-%d')}, round=False)
                    val['account_id'] = tax['account_paid_id'] or \
                                                        line.account_id.id

                key = (val['tax_code_id'], val['base_code_id'],
                       val['account_id'])
                if not key in tax_grouped:
                    tax_grouped[key] = val
                else:
                    tax_grouped[key]['amount'] += val['amount']
                    tax_grouped[key]['base'] += val['base']
                    tax_grouped[key]['base_amount'] += val['base_amount']
                    tax_grouped[key]['tax_amount'] += val['tax_amount']

        for t in tax_grouped.values():
            t['base'] = cur_obj.round(cr, uid, cur, t['base'])
            t['amount'] = cur_obj.round(cr, uid, cur, t['amount'])
            t['base_amount'] = cur_obj.round(cr, uid, cur, t['base_amount'])
            t['tax_amount'] = cur_obj.round(cr, uid, cur, t['tax_amount'])
        return tax_grouped

    def move_line_get(self, cr, uid, invoice_id):
        res = []
        cr.execute('SELECT * FROM account_invoice_tax WHERE invoice_id=%s',
                   (invoice_id,))
        for t in cr.dictfetchall():
            if not t['amount'] \
                    and not t['tax_code_id'] \
                    and not t['tax_amount']:
                continue
            res.append({
                'type':'tax',
                'name':t['name'],
                'price_unit': t['amount'],
                'quantity': 1,
                'price': t['amount'] or 0.0,
                'account_id': t['account_id'],
                'tax_code_id': t['tax_code_id'],
                'tax_amount': t['tax_amount'],
                'indicator_id': t['indicator_id']
            })
        return res

df_account_invoice_tax()


class df_account_tax(osv.osv):
    _name = 'account.tax'
    _inherit = 'account.tax'
    _description = 'Account Tax'
    
    def _unit_compute(self, cr, uid, taxes, price_unit, address_id=None,
                      product=None, partner=None, quantity=0):
        taxes = self._applicable(cr, uid, taxes, price_unit, address_id,
                                 product, partner)
        res = []
        cur_price_unit=price_unit
        obj_partener_address = self.pool.get('res.partner.address')
        for tax in taxes:
            # we compute the amount for the current tax object and append
            #it to the result
            data = {'id':tax.id,
                    'name':tax.description and tax.description + " - " + \
                                                          tax.name or tax.name,
                    'account_collected_id':tax.account_collected_id.id,
                    'account_paid_id':tax.account_paid_id.id,
                    'base_code_id': tax.base_code_id.id,
                    'ref_base_code_id': tax.ref_base_code_id.id,
                    'sequence': tax.sequence,
                    'base_sign': tax.base_sign,
                    'tax_sign': tax.tax_sign,
                    'ref_base_sign': tax.ref_base_sign,
                    'ref_tax_sign': tax.ref_tax_sign,
                    'price_unit': cur_price_unit,
                    'tax_code_id': tax.tax_code_id.id,
                    'ref_tax_code_id': tax.ref_tax_code_id.id,
                    'indicator_id': tax.indicator_id.id,
            }
            res.append(data)
            if tax.type=='percent':
                amount = cur_price_unit * tax.amount
                data['amount'] = amount

            elif tax.type=='fixed':
                data['amount'] = tax.amount
                data['tax_amount']=quantity
                # data['amount'] = quantity
            elif tax.type=='code':
                address = address_id and obj_partener_address.browse(cr, uid,
                                                            address_id) or None
                localdict = {'price_unit':cur_price_unit, 'address':address,
                             'product':product, 'partner':partner}
                exec tax.python_compute in localdict
                amount = localdict['result']
                data['amount'] = amount
            elif tax.type=='balance':
                data['amount'] = cur_price_unit - reduce(lambda x,y: y.\
                                                 get('amount',0.0)+x, res, 0.0)
                data['balance'] = cur_price_unit

            amount2 = data.get('amount', 0.0)
            if tax.child_ids:
                if tax.child_depend:
                    latest = res.pop()
                amount = amount2
                child_tax = self._unit_compute(cr, uid, tax.child_ids, amount,
                                        address_id, product, partner, quantity)
                res.extend(child_tax)
                if tax.child_depend:
                    for r in res:
                        for name in ('base','ref_base'):
                            if latest[name+'_code_id'] and \
                               latest[name+'_sign'] and not r[name+'_code_id']:
                                r[name+'_code_id'] = latest[name+'_code_id']
                                r[name+'_sign'] = latest[name+'_sign']
                                r['price_unit'] = latest['price_unit']
                                latest[name+'_code_id'] = False
                        for name in ('tax','ref_tax'):
                            if latest[name+'_code_id'] and \
                               latest[name+'_sign'] and not r[name+'_code_id']:
                                r[name+'_code_id'] = latest[name+'_code_id']
                                r[name+'_sign'] = latest[name+'_sign']
                                r['amount'] = data['amount']
                                latest[name+'_code_id'] = False
            if tax.include_base_amount:
                cur_price_unit+=amount2
        return res

df_account_tax()


class df_account_invoice_refund(osv.osv_memory):
    _name = "account.invoice.refund"
    _inherit = 'account.invoice.refund'
    _description = 'Invoice Refund'

    _columns = {
        'filter_refund':
            fields.selection([
                       ('refund', 'Create a draft Refund'),
                       ('cancel', 'Cancel: refund invoice and reconcile'),
                       ('modify', 'Modify: refund invoice, reconcile and create a new draft invoice')],
                             "Refund Method", required=True,
                             help='Refund invoice base on this type. You can not Modify and Cancel if the invoice is already reconciled'),
    }

    def _read_invoice(self, cr, uid, inv, context=None):
        """
        This function _read_invoice: Reading fields from original invoice.
        Inherit this method and add the fields you need
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param inv: current invoice object,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary with the updated values.
                type: dict
        """
        inv_obj = self.pool.get('account.invoice')

        invoice = inv_obj.read(cr, uid, [inv.id],
                                ['name', 'type', 'number', 'reference',
                                'comment', 'date_due', 'partner_id',
                                'address_contact_id', 'address_invoice_id',
                                'partner_insite', 'partner_contact',
                                'partner_ref', 'payment_term', 'account_id',
                                'currency_id', 'invoice_line', 'tax_line',
                                'journal_id', 'period_id'], context=context)

        return invoice

    def _invoice_vals(self, cr, uid, invoice, context=None):
        """
        This function _invoice_vals: Return a dict with updated invoice
        values.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param invoice: a dict with the invoice values,
        @param context: context arguments, like lang, time zone
        @return: Return a dict with updated invoice values.
        """
        inv_obj = self.pool.get('account.invoice')
        inv_tax_obj = self.pool.get('account.invoice.tax')
        inv_line_obj = self.pool.get('account.invoice.line')

        invoice_lines = inv_line_obj.read(cr, uid, invoice['invoice_line'],
                                          context=context)
        invoice_lines = inv_obj._refund_cleanup_lines(cr, uid, invoice_lines)
        tax_lines = inv_tax_obj.read(cr, uid, invoice['tax_line'],
                                     context=context)
        tax_lines = inv_obj._refund_cleanup_lines(cr, uid, tax_lines)

        invoice.update({
            'state': 'draft',
            'invoice_line': invoice_lines,
            'tax_line': tax_lines,
            'origin': invoice['number'],
            'comment': _("Invoice  created from invoice %s.") % invoice['number'],
            'number': False,
        })

        return invoice

    def compute_refund(self, cr, uid, ids, mode='refund', context=None):
        """
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: the account invoice refund’s ID or list of IDs

        """
        inv_obj = self.pool.get('account.invoice')
        reconcile_obj = self.pool.get('account.move.reconcile')
        account_m_line_obj = self.pool.get('account.move.line')
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        wf_service = netsvc.LocalService('workflow')
        res_users_obj = self.pool.get('res.users')
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        for form in self.browse(cr, uid, ids, context=context):
            created_inv = []
            date = False
            period = False
            description = False
            company = res_users_obj.browse(cr, uid, uid,
                                           context=context).company_id
            journal_id = form.journal_id.id
            for inv in inv_obj.browse(cr, uid, context.get('active_ids'),
                                      context=context):
                if inv.state in ['draft', 'proforma2', 'cancel']:
                    raise osv.except_osv(_('Error !'),
                     _('Can not %s draft/proforma/cancel invoice.') % (mode))
                if inv.reconciled and mode in ('cancel', 'modify'):
                    raise osv.except_osv(_('Error !'),
                     _('Can not %s invoice which is already reconciled, invoice should be unreconciled first. You can only Refund this invoice') % (mode))
                if form.period.id:
                    period = form.period.id
                else:
                    period = inv.period_id and inv.period_id.id or False

                if not journal_id:
                    journal_id = inv.journal_id.id

                if form.date:
                    date = form.date
                    if not form.period.id:
                            cr.execute("select name from ir_model_fields \
                                            where model = 'account.period' \
                                            and name = 'company_id'")
                            result_query = cr.fetchone()
                            if result_query:
                                cr.execute("""select p.id from account_fiscalyear y, account_period p where y.id=p.fiscalyear_id \
                                    and date(%s) between p.date_start AND p.date_stop and y.company_id = %s limit 1""", (date, company.id,))
                            else:
                                cr.execute("""SELECT id
                                        from account_period where date(%s)
                                        between date_start AND  date_stop  \
                                        limit 1 """, (date,))
                            res = cr.fetchone()
                            if res:
                                period = res[0]
                else:
                    date = inv.date_invoice
                if form.description:
                    description = form.description
                else:
                    description = inv.name

                if not period:
                    raise osv.except_osv(_('Data Insufficient !'), \
                                            _('No Period found on Invoice!'))

                refund_id = inv_obj.refund(cr, uid, [inv.id], date, period,
                                           description, journal_id)
                refund = inv_obj.browse(cr, uid, refund_id[0], context=context)
                inv_obj.write(cr, uid, [refund.id], {'date_due': date,
                                                'check_total': inv.check_total,
#                                                'document':inv.number,
                                                })
                inv_obj.button_compute(cr, uid, refund_id)

                created_inv.append(refund_id[0])
                if mode in ('cancel', 'modify'):
                    movelines = inv.move_id.line_id
                    to_reconcile_ids = {}
                    for line in movelines:
                        if line.account_id.id == inv.account_id.id:
                            to_reconcile_ids[line.account_id.id] = [line.id]
                        if type(line.reconcile_id) != osv.orm.browse_null:
                            reconcile_obj.unlink(cr, uid, line.reconcile_id.id)
                    wf_service.trg_validate(uid, 'account.invoice', refund.id,
                                            'invoice_open', cr)
                    refund = inv_obj.browse(cr, uid, refund_id[0],
                                            context=context)
                    for tmpline in  refund.move_id.line_id:
                        if tmpline.account_id.id == inv.account_id.id:
                            to_reconcile_ids[tmpline.account_id.id].append(tmpline.id)
                    for account in to_reconcile_ids:
                        account_m_line_obj.reconcile(cr, uid,
                                         to_reconcile_ids[account],
                                         writeoff_period_id=period,
                                         writeoff_journal_id=inv.journal_id.id,
                                         writeoff_acc_id=inv.account_id.id
                                         )
                    if mode == 'modify':
                        invoice = self._read_invoice(cr, uid, inv,
                                                     context=context)
                        invoice = invoice[0]
                        del invoice['id']
                        invoice.update(self._invoice_vals(cr, uid, inv,
                                                          context=context))
                        invoice.update(inv_obj._refund_cleanup_fields(cr, uid,
                                                      invoice, context=None))
                        inv_id = inv_obj.create(cr, uid, invoice, {})
                        if inv.payment_term.id:
                            data = \
                            inv_obj.onchange_payment_term_date_invoice(cr, uid,
                                           [inv_id], inv.payment_term.id, date)
                            if 'value' in data and data['value']:
                                inv_obj.write(cr, uid, [inv_id], data['value'])
                        created_inv.append(inv_id)
            xml_id = (inv.type == 'out_refund') and 'action_invoice_tree1' or \
                 (inv.type == 'in_refund') and 'action_invoice_tree2' or \
                 (inv.type == 'out_invoice') and 'action_invoice_tree3' or \
                 (inv.type == 'in_invoice') and 'action_invoice_tree4'
            result = mod_obj.get_object_reference(cr, uid, 'account', xml_id)
            id_ = result and result[1] or False
            result = act_obj.read(cr, uid, id_, context=context)
            invoice_domain = eval(result['domain'])
            invoice_domain.append(('id', 'in', created_inv))
            result['domain'] = invoice_domain
            return result
df_account_invoice_refund()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
