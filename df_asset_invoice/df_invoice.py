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
import decimal_precision as dp
from tools.translate import _
from datetime import datetime, date, timedelta
import netsvc
from openerp.osv import orm
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta
import time
from openerp.addons.df_invoice.df_invoice import df_account_invoice
from openerp.addons.account.account_invoice import account_invoice_line
from openerp.addons.df_payment_order_document_base.df_payable_document_sync import df_payable_document_sync
from lxml import etree


class df_account_invoice_refund(osv.osv_memory):
    '''
    Solution of the Company 'Desoft' to extension the refund invoice class
    through the inheritance to the original class with name
    account.invoice.refund developed in 'OpenERP'.With the objective to
    redefine important methods to rectify the invoicing of sale of assets.

    '''
    _name = "account.invoice.refund"
    _inherit = 'account.invoice.refund'
    _description = 'Invoice Refund'

    def _get_journal(self, cr, uid, context=None):
        '''
        This function _get_journal: Is used to add the types of \
        accounting journals to be effected if the sale of assets.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param context: context arguments, like lang, time zone
        @return:  returns a list that contains the type of accounting journals
        '''
        obj_journal = self.pool.get('account.journal')
        user_obj = self.pool.get('res.users')
        if context is None:
            context = {}
        inv_type = context.get('type', 'out_invoice')
        company_id = user_obj.browse(cr, uid, uid,
                                     context=context).company_id.id
        type_ = (inv_type == 'out_invoice') and 'sale_refund' or \
               (inv_type == 'out_refund') and 'sale' or \
               (inv_type == 'in_invoice') and 'purchase_refund' or \
               (inv_type == 'in_refund') and 'purchase' or \
               (inv_type == 'out_asset_invoice') and 'asset_sale_refund' or \
               (inv_type == 'out_asset_refund') and 'asset_sale'
        journal = obj_journal.search(cr, uid,
                                     [('type', '=', type_),
                                      ('company_id', '=', company_id)],
                                     limit=1, context=context)
        return journal and journal[0] or False

    _defaults = {
        'journal_id': _get_journal,
    }

    def fields_view_get(self, cr, uid, view_id=None, view_type=False,
                        context=None, toolbar=False, submenu=False):
        '''
        This function fields_view_get: Is used to extend base method \
        fields_view_get of OpenERP, with purpose to add the types of \
        accounting journals to be effected if the sale of assets.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param view_id: ids list views
        @param view_type: type of list view
        @param context: context arguments, like lang, time zone
        @param toolbar: contains a list of reports, wizards, and links related
         to current model
        @return: returns a dict that contains definition for fields, views,
        and toolbars.
        '''
        journal_obj = self.pool.get('account.journal')
        user_obj = self.pool.get('res.users')
# remove the entry with key 'form_view_ref', otherwise fields_view_get crashes
        context.pop('form_view_ref', None)
        res = super(df_account_invoice_refund, self).fields_view_get(cr, uid,
                                         view_id=view_id, view_type=view_type,
                                         context=context, toolbar=toolbar,
                                         submenu=submenu)
        type_ = context.get('type', 'out_invoice')
        company_id = user_obj.browse(cr, uid, uid,
                                     context=context).company_id.id
        journal_type = (type_ == 'out_invoice') and 'sale_refund' or \
                       (type_ == 'out_refund') and 'sale' or \
                       (type_ == 'in_invoice') and 'purchase_refund' or \
                       (type_ == 'in_refund') and 'purchase' or \
                       (type_ == 'out_asset_invoice') and \
                                'asset_sale_refund' or \
                       (type_ == 'out_asset_refund') and 'asset_sale'
        for field in res['fields']:
            if field == 'journal_id':
                journal_select = journal_obj._name_search(cr, uid, '',
                                  [('type', '=', journal_type),
                                   ('company_id', 'child_of', [company_id])],
                                                          context=context)
                res['fields'][field]['selection'] = journal_select
        return res

    def compute_refund(self, cr, uid, ids, mode='refund', context=None):
        '''
        This function compute_refund: It is used to override the method \
        of compute_refund the df_account_invoice_refund class, \
        for the purpose of adding the address to view \
        corresponding invoice a sale of asset.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param mode: specification of the invoice type, corrective invoice
        by default,
        @param context: context arguments, like lang, time zone
        @return:  returns a reference to the specified view
        '''
        inv_obj = self.pool.get('account.invoice')
        reconcile_obj = self.pool.get('account.move.reconcile')
        account_m_line_obj = self.pool.get('account.move.line')
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        wf_service = netsvc.LocalService('workflow')
        inv_tax_obj = self.pool.get('account.invoice.tax')
        inv_line_obj = self.pool.get('account.invoice.line')
        res_users_obj = self.pool.get('res.users')
        if context is None:
            context = {}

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
                    raise osv.except_osv(_('Error !'), _('Can not %s invoice which is already reconciled, invoice should be unreconciled first. You can only Refund this invoice') % (mode))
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
                                                'origin':inv.number,
                                                'comment':  _("Invoice  created from invoice %s.") % inv.number})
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
                    wf_service.trg_validate(uid, 'account.invoice', \
                                        refund.id, 'invoice_open', cr)
                    refund = inv_obj.browse(cr, uid, refund_id[0], context=context)
                    for tmpline in  refund.move_id.line_id:
                        if tmpline.account_id.id == inv.account_id.id:
                            to_reconcile_ids[tmpline.account_id.id].append(tmpline.id)
                    for account in to_reconcile_ids:
                        account_m_line_obj.reconcile(cr, uid, to_reconcile_ids[account],
                                        writeoff_period_id=period,
                                        writeoff_journal_id=inv.journal_id.id,
                                        writeoff_acc_id=inv.account_id.id
                                        )
                    if mode == 'modify':
                        invoice = inv_obj.read(cr, uid, [inv.id],
                                    ['name', 'type', 'number', 'reference',
                                    'comment', 'date_due', 'partner_id',
                                    'address_contact_id', 'address_invoice_id',
                                    'partner_insite', 'partner_contact',
                                    'partner_ref', 'payment_term', 'account_id',
                                    'currency_id', 'invoice_line', 'tax_line',
                                    'journal_id', 'period_id'], context=context)
                        invoice = invoice[0]
                        del invoice['id']
                        invoice_lines = inv_line_obj.read(cr, uid, invoice['invoice_line'], context=context)
                        invoice_lines = inv_obj._refund_cleanup_lines(cr, uid, invoice_lines)
                        tax_lines = inv_tax_obj.read(cr, uid, invoice['tax_line'], context=context)
                        tax_lines = inv_obj._refund_cleanup_lines(cr, uid, tax_lines)
                        invoice.update({
                            'type': inv.type,
                            'date_invoice': date,
                            'state': 'draft',
                            'number': False,
                            'invoice_line': invoice_lines,
                            'tax_line': tax_lines,
                            'period_id': period,
                            'name': description,
#                            'document':inv.number,
                            'origin':inv.number,
                            'comment':_("Invoice created modifying the invoice %s.") % inv.number
                        })
                        for field in ('address_contact_id', 'address_invoice_id', 'partner_id',
                                'account_id', 'currency_id', 'payment_term', 'journal_id'):
                                invoice[field] = invoice[field] and invoice[field][0]
                        inv_id = inv_obj.create(cr, uid, invoice, {})
                        if inv.payment_term.id:
                            data = inv_obj.onchange_payment_term_date_invoice(cr, uid, [inv_id], inv.payment_term.id, date)
                            if 'value' in data and data['value']:
                                inv_obj.write(cr, uid, [inv_id], data['value'])
                        created_inv.append(inv_id)
            xml_id = (inv.type == 'out_refund') and 'action_invoice_tree1' or \
                     (inv.type == 'in_refund') and 'action_invoice_tree2' or \
                     (inv.type == 'out_invoice') and 'action_invoice_tree3' or \
                     (inv.type == 'in_invoice') and 'action_invoice_tree4' or \
                     (inv.type == 'out_asset_invoice') and 'df_action_invoice_asset1' or \
                     (inv.type == 'out_asset_refund') and 'df_action_invoice_asset'
            if inv.type == 'out_asset_invoice' or inv.type == 'out_asset_refund':
                result = mod_obj.get_object_reference(cr, uid, 'df_asset_invoice', xml_id)
            else:
                result = mod_obj.get_object_reference(cr, uid, 'account', xml_id)
            id = result and result[1] or False
            result = act_obj.read(cr, uid, id, context=context)
            invoice_domain = eval(result['domain'])
            invoice_domain.append(('id', 'in', created_inv))
            result['domain'] = invoice_domain
            return result

df_account_invoice_refund()

class df_asset_account_invoice(osv.osv):
    '''
    Solution of the Company 'Desoft' to extension the invoice class through \
    the inheritance to the original class with name account.invoice \
    developed in 'OpenERP'.With the objective to redefine important methods \
    to invoicing of sale of assets and added values the "type" attribute to \
    invoice sale asset.
    The modified fields:
        -- type: Is the selection attribute to control the type \
        this invoice,adding those types "Customer Asset Invoice" \
        to the invoice and  "Customer Asset Refund" \
        to the refund invoice in sale of asset.
    '''
    _name = "account.invoice"
    _inherit = 'account.invoice'
    _description = 'Invoice'

    _columns = {
        'type': fields.selection([
            ('out_invoice','Customer Invoice'),
            ('in_invoice','Supplier Invoice'),
            ('out_refund','Customer Refund'),
            ('in_refund','Supplier Refund'),
            ('out_asset_invoice','Customer Asset Invoice'),
            ('out_asset_refund','Customer Asset Refund'),
            ],'Type', readonly=True, select=True, change_default=True),
        'move_expense_id': fields.many2one('account.move', 'Journal Entry', readonly=True, select=1, ondelete='restrict', help="Link to the automatically generated Journal Items."),
    }


    def action_move_create(self, cr, uid, ids, context=None):
        '''
        This function action_move_create: It is used to override the method \
        of action_move_create the df_account_invoice class, \
        for the purpose of adding the context param the write attribute \
        with value needed for sale of asset and modified the state \
        of movement the low for sale to "invoiced".

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param context: context arguments, like lang, time zone
        @return:  returns variable a boolean "True"
        '''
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
            context.update({'lang':user.context_lang})

        last_validated_invoice_id = self.search(cr, uid, [('state', 'in', ['open'])], 0, 1, 'number desc', context)
        if last_validated_invoice_id:
           last_validated_invoice = self.read(cr, uid, last_validated_invoice_id, ['date_invoice', 'emission_date_invoice'], context)

        for inv in self.browse(cr, uid, ids, context=context):
            if not inv.journal_id.sequence_id:
               raise osv.except_osv(_('Error !'), _('Please define sequence on the journal related to this invoice.'))
            if not inv.invoice_line:
               raise osv.except_osv(_('No Invoice Lines !'), _('Please create some invoice lines.'))
            self.validate_amount(inv, context)

            if last_validated_invoice_id:
               last_invoice_date = datetime.strptime(last_validated_invoice[0]['date_invoice'], '%Y-%m-%d')
               last_invoice_emission_date = datetime.strptime(last_validated_invoice[0]['emission_date_invoice'], '%Y-%m-%d')
               if inv.date_invoice:
                invoice_date = isinstance(inv.date_invoice, str) and datetime.strptime(inv.date_invoice, '%Y-%m-%d')
               else:
                invoice_date = datetime.strptime(time.strftime('%Y-%m-%d'), '%Y-%m-%d')
               if inv.emission_date_invoice:
                   invoice_emission_date = isinstance(inv.emission_date_invoice, str) and datetime.strptime(inv.emission_date_invoice, '%Y-%m-%d')
               else:
                   invoice_emission_date = datetime.strptime(time.strftime('%Y-%m-%d'), '%Y-%m-%d')
               if last_invoice_date > invoice_date:
                   raise osv.except_osv(_('Error !'), _('Date invoice must be greater than or equal to the last validated invoice.'))
               if inv.emission_date_invoice and last_invoice_emission_date > invoice_emission_date:
                   raise osv.except_osv(_('Error !'), _('Emission date invoice must be greater than or equal to the last validated invoice.'))
            self.check_existence_product(cr, uid, ids, context=context)

            #            account.invoice original method
            if not inv.journal_id.sequence_id:
               raise osv.except_osv(_('Error !'), _('Please define sequence on the journal related to this invoice.'))
            if not inv.invoice_line:
               raise osv.except_osv(_('No Invoice Lines !'), _('Please create some invoice lines.'))
            if inv.move_id:
               continue

            ctx = context.copy()
            ctx.update({'lang': inv.partner_id.lang})
            if not inv.date_invoice:
               self.write(cr, uid, [inv.id], {'date_invoice': fields.date.context_today(self, cr, uid, context=context)}, context=context)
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
            total, total_currency, iml = self.compute_invoice_totals(cr, uid, inv, company_currency, ref, iml)
            # total, total_currency, total_original, iml = self.compute_invoice_totals(cr, uid, inv, company_currency, ref, iml)
            acc_id = inv.account_id.id
            name = inv['name'] or '/'
            totlines = False
            if inv.payment_term:
               totlines = payment_term_obj.compute(cr,
                       uid, inv.payment_term.id, total, inv.date_invoice or False, context=ctx)
            if totlines:
               res_amount_currency = total_currency
               i = 0
               ctx.update({'date': inv.date_invoice})
               for t in totlines:
                   if inv.currency_id.id != company_currency:
                       amount_currency = cur_obj.compute(cr, uid, company_currency, inv.currency_id.id, t[1], context=ctx)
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
            # if type invoice is "out_asset_invoice" or "out_asset_refund" is called
            # the "line_get_convert_asset" method where the lines needed to create the accounting movement 
            if inv.type in ['out_asset_invoice', 'out_asset_refund']:
                line= self.line_get_convert_asset(cr, uid, inv, iml, part, date, context=ctx)
            else:
                line = map(lambda x:(0, 0, self.line_get_convert(cr, uid, x, part, date, context=ctx)), iml)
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
               'module':'invoice'
            }
            period_id = inv.period_id and inv.period_id.id or False
            ctx.update({'company_id': inv.company_id.id})
            context.update({'company_id': inv.company_id.id})
            if not period_id:
               period_ids = period_obj.find(cr, uid, inv.date_invoice, context)
               period_id = period_ids and period_ids[0] or False
            if period_id:
               move['period_id'] = period_id
               for i in line:
                   i[2]['period_id'] = period_id
            move_id = move_obj.create(cr, uid, move, context=ctx)
            new_move_name = move_obj.browse(cr, uid, move_id, context=ctx).name
            # make the invoice point to that move
            self.write(cr, uid, [inv.id], {'move_id': move_id, 'period_id':period_id, 'move_name':new_move_name}, context=ctx)
            # Pass invoice in context in method post: used if you want to get the same
            # account move reference when creating the same invoice after a cancelled one:
            ctx.update({'invoice': inv})
            ctx.update({'write': 'sale' if inv.type in ['out_invoice', 'out_refund'] else 'purchase'})
            #if invoice is type "out_asset_invoice" or 'out_asset_refund' is added the param context  the
            #write attribute with values needed for sale of asset
            if inv.type == 'out_asset_invoice':
                ctx.update({'write': 'asset_sale'})
            elif inv.type == 'out_asset_refund':
                ctx.update({'write': 'asset_sale_refund'})
            move_obj.post(cr, uid, [move_id], context=ctx)
            if inv.period_id:
               if inv.date_invoice < inv.period_id.date_start or inv.date_invoice > inv.period_id.date_stop:
                   raise osv.except_osv(_('ERROR'), _('Invoice date must be in selected period'))
            if not inv.emission_date_invoice:
               current_date = fields.date.context_today(self, cr, uid, context=context)
               if inv.date_due and current_date > inv.date_due:
                   raise osv.except_osv(_('ERROR'), _('Due date must be greater than emission date.'))
               self.write(cr, uid, [inv.id], {'emission_date_invoice': current_date}, context=context)
            else:
               if inv.date_due and inv.emission_date_invoice > inv.date_due:
                   raise osv.except_osv(_('ERROR'), _('Due date must be greater than emission date.'))
            if not inv.date_due:
               current_date = inv.emission_date_invoice or fields.date.context_today(self, cr, uid, context=context)
               if not inv.payment_term:
                   due_date = (datetime.strptime(current_date, '%Y-%m-%d') + relativedelta(days=30))
               else:
                   due_date = self.pool.get('account.payment.term').compute(cr, uid, inv.payment_term, value=1, date_ref=current_date)
            #               if inv.emission_date_invoice and inv.emission_date_invoice > due_date:
            #                   raise osv.except_osv(_('ERROR'), _('Due date must be greater than emission date.'))
               self.write(cr, uid, [inv.id], {'date_due': due_date}, context=context)
            else:
               if inv.emission_date_invoice and inv.emission_date_invoice > inv.date_due:
                   raise osv.except_osv(_('ERROR'), _('Due date must be greater than emission date.'))
            if not inv.projection_date:
               if inv.date_due:
                   projection_date = inv.date_due
               else:
                   current_date = inv.emission_date_invoice or fields.date.context_today(self, cr, uid, context=context)
                   if not inv.payment_term:
                       projection_date = (datetime.strptime(current_date, '%Y-%m-%d') + relativedelta(days=30))
                   else:
                       projection_date = self.pool.get('account.payment.term').compute(cr, uid, inv.payment_term, value=1, date_ref=current_date)
               self.write(cr, uid, [inv.id], {'projection_date': projection_date}, context=context)
            else:
               if inv.emission_date_invoice and inv.emission_date_invoice > inv.projection_date:
                   raise osv.except_osv(_('ERROR'), _('Due date must be greater than emission date.'))
            #if invoice is type "out_asset_invoice" is modified the state of movement the low for sale to "invoiced".
            if inv.type == 'out_asset_invoice':
                for invoice_line in inv.invoice_line:
                    asset_move_obj = self.pool.get('df.asset.move')
                    if invoice_line.asset_id:
                        asset_move_id = asset_move_obj.search(cr, uid, [('invoice_state','=','2binvoiced'),
                                                            ('account_asset_asset_id','=',invoice_line.asset_id.id)])
                        if asset_move_id:
                            asset_move_obj.write(cr, uid, asset_move_id, {'invoice_state':'invoiced'})
        self._log_event(cr, uid, ids)
        return True

    def action_number(self, cr, uid, ids, context=None):
        '''
        This function action_number: It is used to override the method \
        of action_number the df_account_invoice class, \
        for the purpose of adding the param context the write attribute \
        with value needed for sale of asset and modified the narration \
        the account move.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param context: context arguments, like lang, time zone
        @return:  returns res that is a boolean "True"
        '''
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang':user.context_lang})

        res = super(df_account_invoice, self).action_number(cr, uid, ids, context)
        move_obj = self.pool.get('account.move')

        for invoice in self.browse(cr, uid, ids, context=context):
            if invoice['type'] in ('in_invoice', 'in_refund'):
                narration = (_('Generated from Purchase invoice number %s') % (invoice.number))
                context.update({'write': 'purchase'})
            elif invoice['type'] in ['out_asset_invoice', 'out_asset_refund']:
                narration = (_('Generated from Sale Asset invoice number %s') % (invoice.number))
                if invoice['type'] == 'out_asset_invoice':
                    context.update({'write':'asset_sale'})
                else:
                    context.update({'write':'asset_sale_refund'})
            else:
                narration = (_('Generated from Sale invoice number %s') % (invoice.number))
                context.update({'write': 'sale'})

            move_obj.write(cr, uid, [invoice.move_id.id], {'narration':narration}, context=context)
            del(context['write'])
        return res

    def line_get_convert_asset(self, cr, uid, inv, iml, part, date, context=None):
        '''
        This function line_get_convert_asset:It is used to create the lines of accounting movement created  \
        in the action_move_create method in the case of a sale of assets. All lines is created \
        for the account move, considering lor payment terms lines in the receivable account varying \
        and affected account by the current value of the asset. If the sale is made at a higher price \
        to the current value of the asset creates a new line of movement where the income account \
        is affected. But if done for a lower price to the current value are created  two lines to generate \
        the accounting movement where spending takes the difference between the amount that was sold \
        and the current value the asset.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param inv: invoice generated by the accounting movement,
        @param iml: accounting movement lines,
        @param part: partner used for lines,
        @param date: date the accounting movement lines ,
        @param context: context arguments, like lang, time zone,
        @return:  returns list the line
        '''
        lines = []
        lines_1 = []
        #A line of accounting movement is generated for each value of the parameter iml
        for x in iml:
            # if the variable contains a "sss" key is verified if the asset is sold at the current value
            # or the selling price is different from the current value.
            if x.get('asset_id',False):
                diference = 0
                if not x['price'] == x['asset_id'].value_residual:
                    diference = x['price']-x['asset_id'].value_residual
                    #x['price'] = x['asset_id'].value_residual
                    if diference > 0:
                       x['price'] = x['asset_id'].value_residual
                line = {
                    'date_maturity': x.get('date_maturity', False),
                    'partner_id': part,
                    'name': x['name'][:64],
                    'date': date,
                    'debit': 0.0,
                    'credit': x['price'],
                    'account_id': x['account_id'],
                    'amount_currency': x['price']>0 and abs(x.get('amount_currency', False)) or -abs(x.get('amount_currency', False)),
                    'currency_id': x.get('currency_id', False),
                    'tax_code_id': x.get('tax_code_id', False),
                    'tax_amount': x.get('tax_amount', False),
                    'ref': x.get('ref', False),
                    'quantity': x.get('quantity',1.00),
                    'product_id': x.get('product_id', False),
                    'product_uom_id': x.get('uos_id', False),
                }
                lines.append((0, 0, line))
                # If there is a line difference is created to affect the difference with the
                # corresponding account and if the difference has negative value other line
                # of accounting event is created where the accounts are affects spending
                if diference != 0 :
                    company_currency = inv.company_id.currency_id.id
                    cur_obj = self.pool.get('res.currency')
                    analytic_lines = x.get('analytic_lines', []),
                    if diference < 0:
                        account_id = x['asset_id'].category_id.account_expense_sale_id.id
                        if analytic_lines[0]:
                            analytic_lines[0][0][2]['amount'] = cur_obj.compute(cr, uid, inv.currency_id.id, company_currency, diference, context={'date': inv.date_invoice})
                    else:
                        account_id = x['asset_id'].category_id.account_income_sale_id.id
                        if analytic_lines[0]:
                            analytic_lines[0][0][2]['amount'] = cur_obj.compute(cr, uid, inv.currency_id.id, company_currency, diference, context={'date': inv.date_invoice})
                    line1 = {
                        'date_maturity': x.get('date_maturity', False),
                        'partner_id': part,
                        'name': x['name'][:64],
                        'date': date,
                        'debit': diference < 0 and -diference or 0.0,
                        'credit': diference > 0 and diference or 0.0,
                        'account_id': account_id,
                        'analytic_lines': x.get('analytic_lines', []),
                        'amount_currency': diference>0 and abs(x.get('amount_currency', False)) or -abs(x.get('amount_currency', False)),
                        'currency_id': x.get('currency_id', False),
                        'tax_code_id': x.get('tax_code_id', False),
                        'tax_amount': x.get('tax_amount', False),
                        'ref': x.get('ref', False),
                        'quantity': x.get('quantity',1.00),
                        'product_id': x.get('product_id', False),
                        'product_uom_id': x.get('uos_id', False),
                        'analytic_account_id': x.get('account_analytic_id', False),
                    }
                    if diference < 0:
                        line2 = {
                            'date_maturity': x.get('date_maturity', False),
                            'partner_id': part,
                            'name': x['name'][:64],
                            'date': date,
                            'debit': 0.0,
                            'credit': abs(diference),
                            'account_id': x['account_id'],
                            'amount_currency': x['price']>0 and abs(x.get('amount_currency', False)) or -abs(x.get('amount_currency', False)),
                            'currency_id': x.get('currency_id', False),
                            'tax_code_id': x.get('tax_code_id', False),
                            'tax_amount': x.get('tax_amount', False),
                            'ref': x.get('ref', False),
                            'quantity': x.get('quantity',1.00),
                            'product_id': x.get('product_id', False),
                            'product_uom_id': x.get('uos_id', False),
                        }
                        lines_1.append((0, 0, line2))
                        lines_1.append((0, 0, line1))
                    else:
                        lines.append((0, 0, line1))
            else:
                line = {
                    'date_maturity': x.get('date_maturity', False),
                    'partner_id': part,
                    'name': x['name'][:64],
                    'date': date,
                    'debit': x['price']<0 and -x['price'] or 0.0,
                    'credit': x['price']>0 and x['price'] or 0.0,
                    'account_id': x['account_id'],
                    'analytic_lines': x.get('analytic_lines', []),
                    'amount_currency': x['price']>0 and abs(x.get('amount_currency', False)) or -abs(x.get('amount_currency', False)),
                    'currency_id': x.get('currency_id', False),
                    'tax_code_id': x.get('tax_code_id', False),
                    'tax_amount': x.get('tax_amount', False),
                    'ref': x.get('ref', False),
                    'quantity': x.get('quantity',1.00),
                    'product_id': x.get('product_id', False),
                    'product_uom_id': x.get('uos_id', False),
                    'analytic_account_id': x.get('account_analytic_id', False),
                }
                lines.append((0, 0, line))
        # If the variable has value then calls the method which creates the accounting movement affecting accounts with the expense
        if lines_1 != []:
            self.expense_create_move(cr, uid, inv, lines_1,diference,date,context)
        return lines

    def expense_create_move(self, cr, uid,inv, line, diference, date, context=None):
        '''
        This function expense_create_move:It is used to create accounting movement \
        where spending takes the difference between the amount that was sold \
        and the current value the asset. Referencing this movement \
        that generates the invoice.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param inv: invoice generated by the accounting movement,
        @param line: accounting movement lines,
        @param diference: difference between the amount that was sold and the current value the asset,
        @param date: date the accounting movement lines ,
        @param context: context arguments, like lang, time zone,
        @return:  returns variable a boolean "True"
        '''
        period_obj = self.pool.get('account.period')
        move_obj = self.pool.get('account.move')
        move_line_obj = self.pool.get('account.move.line')
        #line[0][2]['credit']= abs(diference)
        journal_id = inv.journal_id.id
        ctx = context.copy()
        ctx.update({'lang': inv.partner_id.lang})
        move = {
               'ref': inv.reference and inv.reference or inv.name,
               'line_id': line,
               'journal_id': journal_id,
               'date': date,
               'narration': _("Generated by the costs of the bill of sale of assets."),
               'module': 'invoice'
            }
        period_id = inv.period_id and inv.period_id.id or False
        ctx.update({'company_id': inv.company_id.id})
        context.update({'company_id': inv.company_id.id})
        if not period_id:
           period_ids = period_obj.find(cr, uid, inv.date_invoice, context)
           period_id = period_ids and period_ids[0] or False
        if period_id:
           move['period_id'] = period_id
           for i in line:
               i[2]['period_id'] = period_id
        move_id = move_obj.create(cr, uid, move, context=ctx)
        self.write(cr, uid, [inv.id], {'move_expense_id': move_id}, context=ctx)
        #new_move = move_obj.browse(cr, uid, move_id, context=ctx)
        #for move_line in new_move.move_line_id:
        #    if move_line.credit:
        #        move_line_obj.write(cr, uid, [move_line.id],{'credit':abs(diference)})
        ctx.update({'invoice':inv})
        ctx.update({'write':'asset_sale'})
        move_obj.post(cr, uid, [move_id], context=ctx)
        return True

    def _invoice_type(self, cr, uid, ids, context=None):
        '''
        This function _invoice_type: It is used to added value
        the dictonary create in the method _invoice_type \
        the df_account_invoice class, for the purpose of adding\
        the invoice types used in the sale of assets.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param context: context arguments, like lang, time zone
        @return:  returns dictionary asset_dict
        '''
        asset_dict = super(df_asset_account_invoice, self)._invoice_type(cr, uid, ids, context=context)
        asset_dict.update({
            'out_asset_invoice': 'out_asset_refund', # Customer Asset Invoice
            'out_asset_refund': 'out_asset_invoice', # Customer Asset Refund
        })
        return asset_dict

    def _invoice_lines_vals(self, cr, uid, invoice, context=None):
        '''
        This function _invoice_lines_vals: Is used to extend the _invoice_lines_vals method \
        of the parent class and and if it is in line asset_id check if the attribute is \
        an id or a list of id, in case of a list ids change the value to a single id.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param invoice: invoice that is employed in the method,
        @param context: context arguments, like lang, time zone
        @return:  returns dictionary the invoice
        '''
        invoice_lines = super(df_asset_account_invoice, self)._invoice_lines_vals(cr, uid, invoice, context=context)

        for invoice_line in invoice_lines:
            if invoice_line[2].get('asset_id', False):
                if isinstance(invoice_line[2].get('asset_id', False),(int,long)):
                    invoice_line[2]['asset_id'] = invoice_line[2]['asset_id']
                else:
                    invoice_line[2]['asset_id'] = invoice_line[2]['asset_id'][0]
        return invoice_lines

    # def refund(self, cr, uid, ids, date=None, period_id=None, description=None, journal_id=None):
    #     invoices = self.read(cr, uid, ids, ['name', 'type', 'number', 'reference', 'comment', 'date_due', 'partner_id', 'address_contact_id', 'address_invoice_id', 'partner_contact', 'partner_insite', 'partner_ref', 'payment_term', 'account_id', 'currency_id', 'invoice_line', 'tax_line', 'journal_id'])
    #     obj_invoice_line = self.pool.get('account.invoice.line')
    #     obj_invoice_tax = self.pool.get('account.invoice.tax')
    #     obj_journal = self.pool.get('account.journal')
    #     new_ids = []
    #     for invoice in invoices:
    #         del invoice['id']
    #
    #         type_dict = {
    #             'out_invoice': 'out_refund', # Customer Invoice
    #             'in_invoice': 'in_refund',   # Supplier Invoice
    #             'out_asset_invoice': 'out_asset_refund', # Customer Asset Invoice
    #             'out_refund': 'out_invoice', # Customer Refund
    #             'in_refund': 'in_invoice',   # Supplier Refund
    #             'out_asset_refund': 'out_asset_invoice', # Customer Asset Refund
    #         }
    #
    #         invoice_lines = obj_invoice_line.read(cr, uid, invoice['invoice_line'])
    #         invoice_lines = self._refund_cleanup_lines(cr, uid, invoice_lines)
    #
    #         tax_lines = obj_invoice_tax.read(cr, uid, invoice['tax_line'])
    #         tax_lines = filter(lambda l: l['manual'], tax_lines)
    #         tax_lines = self._refund_cleanup_lines(cr, uid, tax_lines)
    #         if journal_id:
    #             refund_journal_ids = [journal_id]
    #         elif invoice['type'] == 'in_invoice':
    #             refund_journal_ids = obj_journal.search(cr, uid, [('type','=','purchase_refund')])
    #         elif invoice['type'] == 'out_asset_invoice':
    #             refund_journal_ids = obj_journal.search(cr, uid, [('type','=','asset_sale_refund')])
    #         else:
    #             refund_journal_ids = obj_journal.search(cr, uid, [('type','=','sale_refund')])
    #
    #         if not date:
    #             date = time.strftime('%Y-%m-%d')
    #         invoice.update({
    #             'type': type_dict[invoice['type']],
    #             'date_invoice': date,
    #             'state': 'draft',
    #             'number': False,
    #             'invoice_line': invoice_lines,
    #             'tax_line': tax_lines,
    #             'journal_id': refund_journal_ids
    #         })
    #         if period_id:
    #             invoice.update({
    #                 'period_id': period_id,
    #             })
    #         if description:
    #             invoice.update({
    #                 'name': description,
    #             })
    #         invoice_lines = invoice['invoice_line']
    #         for invoice_line in invoice_lines:
    #             if invoice_line[2].get('asset_id', False):
    #                 if isinstance(invoice_line[2].get('asset_id', False),(int,long)):
    #                     invoice_line[2]['asset_id'] = invoice_line[2]['asset_id']
    #                 else:
    #                     invoice_line[2]['asset_id'] = invoice_line[2]['asset_id'][0]
    #         invoice.update({
    #             'invoice_line': invoice_lines,
    #         })
    #         # take the id part of the tuple returned for many2one fields
    #         for field in ('address_contact_id', 'address_invoice_id', 'partner_id',
    #                 'account_id', 'currency_id', 'payment_term', 'journal_id'):
    #             invoice[field] = invoice[field] and invoice[field][0]
    #         # create the new invoice
    #         new_ids.append(self.create(cr, uid, invoice))
    #
    #     return new_ids



    # def _refund_cleanup_lines(self, cr, uid, lines):
    #     for line in lines:
    #         del line['id']
    #         del line['invoice_id']
    #         for field in ('company_id', 'partner_id', 'account_id', 'product_id',
    #                       'uos_id', 'account_analytic_id', 'tax_code_id', 'base_code_id','asset_id'):
    #             if line.get(field):
    #                 line[field] = line[field][0]
    #         if 'invoice_line_tax_id' in line:
    #             line['invoice_line_tax_id'] = [(6,0, line.get('invoice_line_tax_id', [])) ]
    #     return map(lambda x: (0,0,x), lines)

    def _refund_cleanup_lines(self, cr, uid, lines):
        '''
        This function _refund_cleanup_lines: Is used to extend the \
        _refund_cleanup_lines method of the parent class and \
        if you are in the line attribute asset_id change \
        the value of a list of ids to a single id.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param lines: invoices lines that is employed in the method,
        @param context: context arguments, like lang, time zone
        @return:  returns dictionary the invoices lines
        '''

        for line in lines:
            field = 'asset_id'
            if line.get(field, False):
                line[field] = line[field][0]
        return super(df_asset_account_invoice, self)._refund_cleanup_lines(cr, uid, lines)

    def name_get(self, cr, uid, ids, context=None):
        '''
        This function name_get: It is used to override the method \
        of name_get the account_invoice class, for the purpose of adding \
        the variable "types"  the value that correspond to the asset invoice \
        and asset refund invoice.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param context: context arguments, like lang, time zone
        @return:  returns dictionary the invoices names
        '''
        if not ids:
            return []
        types = {
                'out_invoice': 'CI: ',
                'in_invoice': 'SI: ',
                'out_refund': 'OR: ',
                'in_refund': 'SR: ',
                'out_asset_invoice': 'CAI',
                'out_asset_refund': 'CAR',
                }
        return [(r['id'], (r['number']) or types[r['type']] + (r['name'] or '')) for r in self.read(cr, uid, ids, ['type', 'number', 'name'], context, load='_classic_write')]

    def action_cancel(self, cr, uid, ids, *args):
        '''
        This function action_cancel: It is used to override the method \
        of action_cancel the df_account_invoice class, \
        for the purpose of adding the param context the write attribute \
        with value needed for sale of asset and change the state  \
        the movements low sale to "Invoiced Cancel" in case cancel \
        invoice generated by these movements.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param *args: Arguments,
        @return: returns the boolean "True"
        '''
        context = {}  # TODO: Use context from arguments
        account_move_obj = self.pool.get('account.move')
        invoices = self.read(cr, uid, ids, ['move_id', 'payment_ids', 'type','invoice_line'])
        move_ids = []  # ones that we will need to remove
        for i in invoices:
            if i['move_id']:
                move_ids.append(i['move_id'][0])
            if i['payment_ids']:
                account_move_line_obj = self.pool.get('account.move.line')
                pay_ids = account_move_line_obj.browse(cr, uid, i['payment_ids'])
                for move_line in pay_ids:
                    if move_line.reconcile_partial_id and move_line.reconcile_partial_id.line_partial_ids:
                        raise osv.except_osv(_('Error !'), _('You can not cancel an invoice which is partially paid! You need to unreconcile related payment entries first!'))
            if i['type'] == 'out_asset_invoice' and i['invoice_line']:
                account_invoice_line_obj = self.pool.get('account.invoice.line')
                account_invoice_line = account_invoice_line_obj.browse(cr, uid, i['invoice_line'])
                for invoice_line in account_invoice_line:
                    asset_move_obj = self.pool.get('df.asset.move')
                    if invoice_line.asset_id:
                        asset_move_id = asset_move_obj.search(cr, uid, [('invoice_state', '=', 'invoiced'),
                                                            ('account_asset_asset_id', '=', invoice_line.asset_id.id)])
                        if asset_move_id:
                            asset_move_obj.write(cr, uid, asset_move_id, {'invoice_state':'invoiced_cancel'})

        # First, set the invoices as cancelled and detach the move ids
        context.update({'write': 'sale' if invoices[0]['type'] in ['out_invoice', 'out_refund'] else 'purchase'})
        if invoices[0]['type'] == 'out_asset_invoice':
            context.update({'write': 'asset_sale'})
        elif invoices[0]['type'] == 'out_asset_refund':
            context.update({'write': 'asset_sale_refund'})
        self.write(cr, uid, ids, {'state': 'cancel'})
        date = time.strftime('%Y-%m-%d')
        if len(move_ids):
            account_move_obj.revert_move(cr, uid, move_ids, None, None, date, True, context)
        del(context['write'])
        self._log_event(cr, uid, ids, -1.0, 'Cancel Invoice')

        return True

    def confirm_paid(self, cr, uid, ids, context=None):
        '''
        This function confirm_paid: Is used to extend the \
        confirm_paid method of the parent class and change the state  \
        the movements low sale to "Paid" in case paid \
        invoice generated by these movements.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param context: context arguments, like lang, time zone
        @return: returns the boolean "True"
        '''
        if context is None:
            context = {}
        for account_invoice in self.browse(cr, uid, ids):
            if account_invoice.type == 'out_asset_invoice' and account_invoice.invoice_line:
                for invoice_line in account_invoice.invoice_line:
                    asset_move_obj = self.pool.get('df.asset.move')
                    if invoice_line.asset_id:
                        asset_move_id = asset_move_obj.search(cr, uid, [('invoice_state', '=', 'invoiced'),
                                                            ('account_asset_asset_id', '=', invoice_line.asset_id.id)])
                        if asset_move_id:
                            asset_move_obj.write(cr, uid, asset_move_id, {'invoice_state':'paid'})
        super(df_asset_account_invoice, self).confirm_paid(cr, uid, ids, context)
        return True

df_asset_account_invoice()

class df_account_invoice_line(osv.osv):
    '''
    Solution of the Company 'Desoft' to extension the invoice line class through \
    the inheritance to the original class with name account.invoice.line \
    developed in 'OpenERP'.With the objective to redefine important methods \
    to invoicing of sale of assets and added the "asset_id" attribute to \
    link invoice line to the asset that is done the movement low.
    The modified fields:
        -- asset_id: The field with name "Asset" is the relation many2one with \
        class account.asset.asset for specify that the asset is carried \
        the movement low sale generated invoice line.
    '''
    _inherit = 'account.invoice.line'
    _columns = {
        'asset_id': fields.many2one('account.asset.asset', 'Asset', ondelete='restrict', required=False),
    }

    def fields_view_get(self, cr, uid, view_id=None, view_type='form', context=None, toolbar=False, submenu=False):
        '''
        This function fields_view_get: Is used to extend base method \
        fields_view_get of OpenERP, with purpose to add the domain \
        the "account_id "attribute the values corresponding the sale asset.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param view_id: ids list views
        @param view_type: type of list view
        @param context: context arguments, like lang, time zone
        @param toolbar: contains a list of reports, wizards, and links related
         to current model
        @return: returns a dict that contains definition for fields, views,
        and toolbars.
        '''
        type = False
        if context.get('type', False):
            type = context.get('type', False)
            if context.get('type', False) == 'out_asset_invoice':
                context['type'] = 'out_invoice'
            elif context.get('type', False) == 'out_asset_refund':
                context['type'] = 'out_refund'
        res = super(df_account_invoice_line, self).fields_view_get(cr, uid, view_id, view_type, context, toolbar=toolbar, submenu=submenu)
        if view_type in ['form']:
            doc = etree.XML(res['arch'])
            if type and type in ['in_invoice', 'in_refund']:
                account_domain = "[('type', 'in', ['expense', 'other'])]"
            elif type and type in ['out_asset_invoice', 'out_asset_refund']:
                account_domain = "[('type', 'in', ['income', 'other', 'payable'])]"
            else:
                account_domain = "[('type', '=', 'income')]"
            account_node = doc.xpath("//field[@name='account_id']")[0]
            account_node.set('domain', account_domain)
            res['arch'] = etree.tostring(doc)
        return res

    def move_line_get_item(self, cr, uid, line, context=None):
        '''
        This function move_line_get_item: It is used to override the method \
        of move_line_get_item the df_account_invoice class, \
        for the purpose to add a line invoice returned asset \
        to which it relates if there is a relationship.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param *args: Arguments,
        @return: returns the dictionary with values the invoice line
        '''
        if line.asset_id:
            return {
                'type': 'src',
                'name': line.name[:64],
                'price_unit': line.price_unit,
                'quantity': line.quantity,
                'price': line.price_subtotal,
                'account_id': line.account_id.id,
                'product_id': line.product_id.id,
                'uos_id': line.uos_id.id,
                'account_analytic_id': line.account_analytic_id.id,
                'taxes': line.invoice_line_tax_id,
                'asset_id': line.asset_id
            }
        else:
            return {
            'type':'src',
            'name': line.name[:64],
            'price_unit': line.price_unit,
            'quantity': line.quantity,
            'price': line.price_subtotal,
            'account_id': line.account_id.id,
            'product_id': line.product_id.id,
            'uos_id': line.uos_id.id,
            'account_analytic_id': line.account_analytic_id.id,
            'taxes': line.invoice_line_tax_id,
        }

df_account_invoice_line()

class df_payable_document(osv.osv):
    '''
     Solution for extend the payable document class through \
     of inheritance extension the original class with name \
     df.payment.order.payable.document developed in the module \
     df_payment_order_document_base. Is redefine important \
     attribute to the sale the asset.

     The added fields:
        -- related_document_type: Is the function attribute to specify \
        the type of payable document.
    '''

    _name = 'df.payment.order.payable.document'
    _inherit = 'df.payment.order.payable.document'

    def _get_related_doc_type(self, cr, uid, ids, field, arg, context=None):
        """
        This function _get_related_doc_type: It is used to override the method \
        of _get_related_doc_type of df_payable_document class, \
        with the purpose of returning the type of payable document "payment.order" \
        if the model of this payable document is "account.invoice" and \
        the invoice type is "out_invoice" or "out_asset_invoice".

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param field: Names of fields,
        @param arg: User defined arguments,
        @param context: context arguments, like lang, time zone
        @return: returns the dictionary with
            * keys: ID of model object
            * values: String with value the type of payable document
        """
        res = {}
        for doc in self.browse(cr, uid, ids, context):
            type = 'payment.request'
            res[doc.id] = type
            model = doc.model
            if model == 'sale.order':
                type = 'payment.order'
            if model == 'account.invoice':
                ioc_model = self.pool.get(doc.model)
                ioc_field = ioc_model._inherits[self._name]
                ioc_ids = ioc_model.search(cr, uid, [(ioc_field, '=', doc.id)], context=context)
                data = ioc_model.read(cr, uid, ioc_ids[0], ['type'], context=context)
                invoice_type = data['type']
                if invoice_type == 'out_invoice' or invoice_type == 'out_asset_invoice':
                    type = 'payment.order'
            res[doc.id] = type
        return res

    _columns = {
        'related_document_type': fields.function(_get_related_doc_type, type='char', string='Related Document Type', method=True,
                                readonly=True),
        }

df_payable_document()

class df_payable_document_line(osv.osv):
    '''
     Solution for extend the payable document line class through \
     of inheritance extension the original class with name \
     df.payment.order.payable.document.line developed in the module \
     df_payment_order_document_base. Is redefine important \
     attribute to the sale the asset.

     The added fields:
        -- name: Is the function attribute to specify the name \
        of payable document line.
        -- state: Is the function attribute to specify the state \
        of payable document line.
        -- origin_number: Is the function attribute to specify the origin number \
        of payable document line.
        -- price_subtotal: Is the function attribute to specify the subtotal \
        price of payable document line.
        -- product_id: Is the function attribute to specify the many2one \
        relation the payable document line with product.product class.
        -- product_id: Is the function attribute to specify the many2one \
        relation the payable document line with df.indicator class.
        -- account_analytic_id: Is the function attribute to specify the many2one \
        relation the payable document line with account.analytic.account class.
    '''

    _name = 'df.payment.order.payable.document.line'
    _inherit = 'df.payment.order.payable.document.line'

    def _get_model_fields_dict(self, cr, uid, doc_line, data, outcome):
        """
        This function _get_model_fields_dict: It is used to override the method \
        of _get_model_fields_dict of df_payable_document_line class, \
        with the purpose of change the indicator used in payable document line \
        for sale asset.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param doc_line: payable document line,
        @param data: Variable with the values used,
        @param outcome: Invoice type used of generate payable document line,
        @return: returns the dictionary with
            * keys: ID of model object
            * values: List of strings containing the values ​​of attributes in the class redefined
        """
        res = {}
        res[doc_line.id] = {
                            'model_id': 0,
                            'name': '',
                            'product_id': False,
                            'account_analytic_id': False,
                            'state': 'draft'
                            }
        origin = doc_line.payable_document_id.number
        product_id = data['product_id'] and data['product_id'][0] or False
        product_obj = product_id and self.pool.get('product.product').browse(cr, uid, product_id, None) or False
        indicator = product_obj and product_obj.income_indicator_id
        if outcome == 'out_invoice':
            indicator = product_obj and product_obj.outcome_indicator_id
        elif outcome == 'out_asset_invoice':
            indicator = product_obj and product_obj.asset_outcome_indicator_id
        tuple = (indicator.id, indicator.name) if indicator else False
        res[doc_line.id].update({
               'name': data['name'],
               'price_subtotal': data['price_subtotal'],
               'product_id': data['product_id'],
               'financial_id': tuple,
               'account_analytic_id': data['account_analytic_id'],
               'origin_number': origin,
               'state': data['state']
               })

        return res

    def _get_model_data(self, cr, uid, ids, field, arg, context=None):
        """
        This function _get_model_data: It is used to override the method \
        of _get_model_data of df_payable_document_line class, \
        with the purpose of change the value of "outcome" variable \
        used the param in the method _get_model_fields_dict when
        an asset is sold

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param field: Names of fields,
        @param arg: User defined arguments,
        @return: returns the dictionary with
            * keys: ID of model object
            * values: List of strings containing the values ​​of attributes in the class redefined
        """
        res = {}
        for doc_line in self.browse(cr, uid, ids, context=context):
            ioc_model = self.pool.get(doc_line.model)
            ioc_field = ioc_model._inherits[self._name]
            ioc_ids = ioc_model.search(cr, uid, [(ioc_field, '=', doc_line.id)], context=context)
            # _get_model_fields_list
            res_fields = self._get_model_fields_list(doc_line)
            data = ioc_model.read(cr, uid, ioc_ids[0], res_fields, context=context)
            # _get_model_fields_dict
            outcome = True
            if doc_line.model == 'sale.order.line':
                outcome = False
            elif doc_line.model == 'account.invoice.line':
                account_invoice_line = self.pool.get('account.invoice.line').browse(cr, uid, data['id'], context=context)
                type = account_invoice_line.invoice_id.type
                if type == 'out_invoice':
                    outcome = 'out_invoice'
                elif type == 'out_asset_invoice':
                    outcome = 'out_asset_invoice'
                else:
                    outcome = 'in_invoice'

            res.update(self._get_model_fields_dict(cr, uid, doc_line, data, outcome))
        return res

    _columns = {
        'name': fields.function(_get_model_data, type='char', string='Description', method=True,
                                readonly=True, multi='ref_field'),
        'state': fields.function(_get_model_data, type='char', string='State', method=True,
                                readonly=True, multi='ref_field'),
        'origin_number': fields.function(_get_model_data, type='char', string='Origin', method=True,
                                readonly=True, multi='ref_field'),
        'price_subtotal': fields.function(_get_model_data, type='float', string='Subtotal', method=True,
                                readonly=True, multi='ref_field'),
        'product_id': fields.function(_get_model_data, type='many2one', string='Product',
                                        relation='product.product', method=True, readonly=True, multi='ref_field'),
        'financial_id': fields.function(_get_model_data, type='many2one', string='Indicator',
                                        relation='df.indicator', method=True, readonly=True, multi='ref_field'),
        'account_analytic_id': fields.function(_get_model_data, type='many2one', string='Analytic Account', method=True,
                                readonly=True, multi='ref_field', relation='account.analytic.account'),
        }

df_payable_document_line()


class df_payment_order_document_base_wzd(osv.osv_memory):
    '''
     Solution for extend the payable document wizard class through \
     of inheritance extension the original class with name \
     df.payment.order.document.base.wzd developed in the module \
     df_payment_order_document_base. Is redefine important \
     method the class to the sale the asset.
    '''

    _name = "df.payment.order.document.base.wzd"
    _inherit = 'df.payment.order.document.base.wzd'
    _description = _("Create Payment Order")

    def validate_documents(self, cr, uid, documents, model, context):
        '''
        This function validate_documents: Is used to extend base method \
        validate_documents of df_payment_order_document_base_wzd class, \
        with purpose of validate if a sales order and this order payable document.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param documents: payment document list
        @param model: model refers to the payable document
        @return: returns a dictionary that contains definition for fields, views,
        and toolbars.
        '''
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        result = super(df_payment_order_document_base_wzd, self).validate_documents(cr, uid, documents, model, context)
        for m in documents:
            if model == 'account.invoice':
                if m.type == 'out_invoice' or m.type == 'out_asset_invoice':
                    from_sale = m.sale_order_id and m.sale_order_id.payable_document_id and \
                                m.sale_order_id.payable_document_id.is_stepped or False
                    if from_sale:
                        raise osv.except_osv(_("Error !"), _(
                            "The account invoice %s proceed from sale order %s that has been payed in a recovery order.") % (
                                                               m.name, m.sale_order_id.name))
        return result

    def create_order(self, cr, uid, ids, context=None):
        """
        This function create_order: It is used to override the method \
        of create_order of df_payment_order_document_base_wzd class, \
        with the purpose of change the order provenance\
        for sale asset.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param context: context arguments, like lang, time zone
        @return: returns a dictionary that contains the action type
        """
        wzd_obj = self.browse(cr, uid, ids[0], context=context)

        if not wzd_obj.lines_ids:
            raise osv.except_osv(_("Error !"), _("At least one document is required"))

        record_id = context and context.get('active_id') or False
        active_model = context and context.get('active_model') or False
        model_obj = self.pool.get(active_model).browse(cr, uid, record_id, context=context)
        is_debit = True

        reconciled = False  # Additional field added to payment order to reconcilied invoice
        nature = 'debit'
        if active_model == 'account.invoice':
            reconciled = True
            if model_obj.type == 'out_invoice':
                is_debit = False
                nature = 'credit'
            elif model_obj.type == 'out_asset_invoice':
                is_debit = False
                nature = 'credit'
        if active_model == 'sale.order':
            is_debit = False
            nature = 'credit'
        today = datetime.today().strftime("%Y-%m-%d")
        vals = {
            'partner_id': wzd_obj.partner_id.id,
            'partner_bank_account_id': wzd_obj.supplier_bank_account_id.id,
            'is_debit': is_debit,
            'emission_date': today,
            'reception_date': today
        }

        if is_debit:
            vals.update({'provenance': 'purchase'})
        else:
            if active_model == 'account.invoice':
                if model_obj.type == 'out_asset_invoice':
                    vals.update({'provenance': 'asset_sale'})
            else:
                vals.update({'provenance': 'sale'})
        self.get_payment_order_dict(cr, uid, ids, vals, reconciled, nature, context)

        return {'type': 'ir.actions.act_window_close'}

df_payment_order_document_base_wzd()


class df_payment_order_extension(osv.osv):
    '''
     Solution for extend the payable order class through \
     of inheritance extension the original class with name \
     df.payment.order developed in the module df_payment_order.\
     Is redefine important method the class to the sale the asset.
    '''
    _name = 'df.payment.order'
    _inherit = 'df.payment.order'

    def __init__(self, pool, cr):
        '''
        This function __init__: Is used to extend base method \
        __init__ of in 'OpenERP', with purpose of added the field\
        selection "Provenance" the value needing for the sale the asset.

        @param self: the self object of class Python,
        @param pool: the object of class df.payment.order,
        @param cr: the current row, from the database cursor,
        '''
        sale = tuple(['sale', _('Sale')])
        if sale not in self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(sale)

        asset_sale = tuple(['asset_sale', _('Asset Sale')])
        if asset_sale not in self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(asset_sale)

        purchase = tuple(['purchase', _('Purchase')])
        if purchase not in self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(purchase)

        super(df_payment_order_extension, self).__init__(pool, cr)

    def _validate(self, cr, uid, ids, context=None):
        if not context or not 'no_validate' in context or not context['no_validate']:
            super(df_payment_order_extension, self)._validate(cr, uid, ids, context=context)

df_payment_order_extension()

class df_payable_invoice(df_payable_document_sync, osv.osv):
    '''
     Solution for extend the payable invoice class through \
     of inheritance extension the original class with name \
     account.invoice developed in 'OpenERP'.\
     Is redefine important method the class to the sale the asset.
    '''
    _name = 'account.invoice'
    _inherit = 'account.invoice'
    _inherits = {'df.payment.order.payable.document': 'payable_document_id'}

    def write(self, cr, uid, ids, vals, context=None):
        '''
        This function write: Is used to extend base method \
        'write' of in 'OpenERP', with purpose of selecting \
        the "df.purchase.payment.order.line" object in \
        the case of the sale of assets.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param vals: the current values for all fields to save,
        @param ids: List of account IDs
        @return: Returns the function 'write' with the new values​​.
        '''
        result = super(df_payable_invoice, self).write(cr, uid, ids, vals, context=context)
        if vals and 'state' in vals and vals['state']:
            if vals['state'] == 'open':
                for inv in self.browse(cr, uid, ids, context=context):
                    move_line1_id = self.pool.get('account.invoice').move_line_id_payment_get(cr, uid, [int(inv.id)])[0]

                    if inv.payable_document_id and inv.payable_document_id.is_stepped:
                        pay_doc_lines_objs = inv.payable_document_id.line_ids
                        pay_doc_lines_ids = [p.id for p in pay_doc_lines_objs]
                        if inv.type in ('out_refund', 'out_invoice','out_asset_invoice','out_asset_refund'):
                            pool = self.pool.get('df.purchase.payment.order.line')
                        else:
                            pool = self.pool.get('df.purchase.payment.request.line')

                        comercial_ids = pool.search(cr, uid, [('payment_order_line_id', 'in', pay_doc_lines_ids)],
                                                    context=context)
                        related_finance_doc = pool.browse(cr, uid, comercial_ids[0],
                                                          context=context).purchase_payment_order_id.inherit_order_id
                        if inv.type in ('in_invoice, in_refund'):
                            if related_finance_doc.state not in ('paid', 'discarded', 'rejected'):
                                raise osv.except_osv(_("Error !"),
                                                     _("The related payment order is not completely paid or cancel."))
                        else:
                            if related_finance_doc.state not in ('received', 'discarded'):
                                raise osv.except_osv(_("Error !"), _(
                                    "The related received order is not completely received or cancel."))

        return result

df_payable_invoice()

#class df_account_advance(osv.osv):
#    '''
#     Solution for extend the account advance class through \
#     of inheritance extension the original class with name \
#     account.advance developed in module df_voucher.\
#     Is redefine important method the class to the sale the asset.
#    '''
#    _name = 'account.advance'
#    _inherit = 'account.advance'
#
#    def cancel_account_advance(self, cr, uid, ids, context=None):
#        reconcile_pool = self.pool.get('account.move.reconcile')
#        move_pool = self.pool.get('account.move')
#
#        for voucher in self.browse(cr, uid, ids, context=context):
#            recs = []
#            for line in voucher.move_ids:
#                if line.reconcile_id:
#                    recs += [line.reconcile_id.id]
#                if line.reconcile_partial_id:
#                    recs += [line.reconcile_partial_id.id]
#
#            reconcile_pool.unlink(cr, uid, recs)
#
#            if voucher.move_id:
#                move_pool.button_cancel(cr, uid, [voucher.move_id.id])
#                move_pool.unlink(cr, uid, [voucher.move_id.id])
#        res = {
#            'state': 'cancel',
#            'move_id': False,
#        }
#        self.write(cr, uid, ids, res)
#        return True
#
#df_account_advance()