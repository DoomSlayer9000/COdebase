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

import time
from lxml import etree
import decimal_precision as dp
from dateutil.relativedelta import relativedelta

import netsvc
import pooler
from osv import fields, osv, orm
from tools.translate import _
from workflow import workitem


class df_account_invoice(osv.osv):
    _name = "account.invoice"
    _inherit = 'account.invoice'
    _description = 'Invoice'

    _columns = {
        'sale_order_id': fields.many2one('sale.order', 'Sale Order', readonly=True,
                                         states={'draft': [('readonly', False)]},
                                         help='Sales Order for which the invoice is issued. Sale order lines pending \n'
                                              'to invoice are added automatically. If not warehouse is selected only \n'
                                              'services or consumable are added.'),
        'is_advance': fields.boolean('Advance', invisible=True),
    }
    _defaults = {
        'is_advance': False
    }

    def action_move_create(self, cr, uid, ids, context=None):
        res = super(df_account_invoice, self).action_move_create(cr, uid, ids, context=context)

        if res:
            for inv in self.browse(cr, uid, ids, context=context):
                if not inv.emission_date_invoice:
                    self.write(cr, uid, [inv.id],
                               {'emission_date_invoice': fields.date.context_today(self, cr, uid, context=context)},
                               context=context)
        return res

    def onchange_sale_order(self, cr, uid, ids, sale_order_id, invoice_lines, context=None):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        res = {}
        #         unlink_invoice_lines = []
        res_invoice_lines = []

        account_invoice_line_model = self.pool.get('account.invoice.line')
        id = 0

        if sale_order_id:
            sale_order_states = ['confirmed', 'done', 'exception']
            sale_order_obj = self.pool.get('sale.order')
            sale_order_line = self.pool.get('sale.order.line')

            lines_ids = []
            order = sale_order_obj.browse(cr, uid, sale_order_id, context=context)

            lines = order.order_line
            for line in lines:
                lines_ids.append(line.id)

            created_lines = sale_order_line.invoice_line_context(cr, uid, lines_ids, context=context)
            res_invoice_lines.extend(created_lines)
            res['invoice_line'] = res_invoice_lines
            res['partner_id'] = order.partner_id.id
            res['origin'] = order.name
            res['currency_id'] = order.pricelist_id.currency_id.id
        else:
            res['invoice_line'] = res_invoice_lines
            res['origin'] = ''

        return {'value': res}



    def write(self, cr, uid, ids, vals, context={}):
        unlink_invoice_lines = []
        account_invoice_line_model = self.pool.get('account.invoice.line')

        state = vals.get('state')
        invoices = self.browse(cr,uid,ids,context)
        exist_order = 'sale_order_id' in vals
        if exist_order:
            sale_order_obj = self.pool.get('sale.order')
            sale_order_line_obj = self.pool.get('sale.order.line')
            wf_service = netsvc.LocalService("workflow")
            order_id = vals.get('sale_order_id')

            for invoice in invoices:
                if order_id:
                    vals.update({'origin':order_id})
                    line = None
                    order_line_id = []
                    if invoice.sale_order_id and invoice.sale_order_id.id != order_id:
                        inv_lines = account_invoice_line_model.search(cr, uid, [('invoice_id','=', invoice.id)])
                        for iline in inv_lines:
                            account_invoice_line_model.unlink(cr, uid, [iline], context)
                            cr.commit()
                    if vals.get('invoice_line', False):
                        invoice_lines = vals.get('invoice_line')
                        for lines in invoice_lines:
                            line_ids = lines[1]
                            if lines[0]== 2:
                                unlink_invoice_lines.append(line_ids)
                                account_invoice_line_model.unlink(cr, uid, unlink_invoice_lines, context)
                            else:
                                if line_ids:
                                    cr.execute('select order_line_id from sale_order_line_invoice_rel where invoice_id = %s' %(line_ids))
                                    sql_res = cr.dictfetchall()

                                    for sql in sql_res:
                                        order_line_id.append(sql['order_line_id'])
                                        order_lines_ids = sale_order_line_obj.browse(cr, uid, order_line_id, context=None)
                    #
                                    for line in order_lines_ids:
                                        if line.invoiced or line.state not in ['confirmed', 'done', 'exception']:
                                            #maybe delete tuple of relations between sale.order.line and invoice.line
                                            continue
                                        sale_order_line_obj.write(cr, uid, [line.id], { 'invoiced': True } )
                    if not invoice.is_advance or state=='open':
                        wf_service.trg_write(uid, 'sale.order', order_id, cr)
                        sale_order_obj.write(cr, uid, [order_id], { 'state': 'progress' } )
                    order = sale_order_obj.browse(cr, uid, order_id, context=context)
                    #partner shoul be in onchange order
                    vals['partner_id']= order.partner_id.id
                elif invoice.sale_order_id:
                    inv_lines = []
                    inv_lines = account_invoice_line_model.search(cr, uid, [('invoice_id','=', invoice.id)])
                    account_invoice_line_model.unlink(cr, uid, inv_lines, context)

        if state == 'open':
            vals.update({'is_advance':False})
        return super(df_account_invoice, self).write(cr, uid, ids, vals, context)

    def create(self, cr, uid, vals, context={}):
        order_id = vals.get('sale_order_id')
        invoice  =  vals.get('type')
        if order_id and invoice == "out_invoice":

            #validate if create a line without order

            if order_id:
                account_invoice_line_model = self.pool.get('account.invoice.line')
                sale_order = self.pool.get('sale.order')
                sale_order_line = self.pool.get('sale.order.line')
                wf_service = netsvc.LocalService("workflow")
                line = None
                order_line_id = []
                unlink_invoice_lines = []

                if  vals.get('invoice_line', False):
                    
                    invoice_lines = vals.get('invoice_line')
                    for lines in invoice_lines:
                        line_ids = lines[1] if len(lines) == 2 else lines[2]
                        if lines[0]== 2:
                            unlink_invoice_lines.append(line_ids)
                        else:
                            if line_ids:
                                order_line_ids = sale_order_line.search(cr, uid, [('invoice_lines','in',line_ids),'|',('invoiced','=',True),('state','not in',['confirmed', 'done', 'exception'])])
                                if order_line_ids:
                                    sale_order_line.write(cr, uid, order_line_ids, { 'invoiced': True } )
#                                cr.execute('select order_line_id from sale_order_line_invoice_rel where invoice_id in (%s)' %(line_ids))
#                                sql_res = cr.dictfetchall()
#
#                                for sql in sql_res:
#                                    order_line_id.append(sql['order_line_id'])
#
#                                order_lines_ids = sale_order_line.browse(cr, uid, order_line_id, context=None)
#                                for line in order_lines_ids:
#                                    if line.invoiced or line.state not in ['confirmed', 'done', 'exception']:
#                                         #maybe delete tuple of relations between sale.order.line and invoice.line
#                                        continue
#                                    sale_order_line.write(cr, uid, [line.id], { 'invoiced': True } )

                    account_invoice_line_model.unlink(cr, uid, unlink_invoice_lines, context)

                if order_id:
                    order = sale_order.browse(cr, uid, order_id, context=context)
                    if not vals.get('is_advance',False):
                        wf_service.trg_write(uid, 'sale.order', order_id, cr)
                        sale_order.write(cr, uid, [order_id], { 'state': 'progress' } )
                    else:
                        no_lines = self.check_lines_to_advance(cr, uid, order, context)
                        if no_lines:
                            wf_service.trg_write(uid, 'sale.order', order_id, cr)
                            sale_order.write(cr, uid, [order_id], { 'state': 'progress' } )
                    #partner shoul be in onchange order
                    vals['partner_id']= order.partner_id.id
                    vals.update({'origin':order.name})

                id = super(df_account_invoice, self).create(cr, uid, vals, context)

#                ids_line_invoice = account_invoice_line_model.browse(cr, uid, id, context=context)

                if order_id:
                    cr.execute('delete from sale_order_invoice_rel where order_id=%s and invoice_id=%s', (order_id, id))
                    cr.execute('insert into sale_order_invoice_rel (order_id,invoice_id) values (%s,%s)', (order_id, id))

                return id

        return super(df_account_invoice, self).create(cr, uid, vals, context)


    def unlink(self,cr, uid, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              account.invoice node'.
        @return: Returns to delete node.
        '''
        sale_order_ids= []
        invoice_lines = []
        deleted = False
        invoices = self.read(cr, uid, ids,['sale_order_id','invoice_line'], context)
        wf_service = netsvc.LocalService("workflow")

        for inv in invoices:
            if inv['sale_order_id']:
                sale_order_ids.append(inv['sale_order_id'][0])
                invoice_lines.extend(inv['invoice_line'])

        if invoice_lines:
            invoice_order_line_obj = self.pool.get('account.invoice.line')

            deleted = invoice_order_line_obj.unlink(cr, uid, invoice_lines, context)

            if deleted:
                s_orders_to_change_state = []
                sale_order_obj = self.pool.get('sale.order')
                sale_order_line_obj = self.pool.get('sale.order.line')
                deleted = super(df_account_invoice,self).unlink(cr, uid, ids, context)
                sale_orders = sale_order_obj.browse(cr, uid, sale_order_ids,context)

                cr.execute("select * from wkf_activity where name='wait_invoice'")
                res = cr.dictfetchall()[0]

                for so in sale_orders:
#                    ident = (uid, 'sale.order', so.id)
                    cr.execute('select id from wkf_instance where res_id=%s and res_type=%s and state=%s', (so.id or None,'sale.order' or None, 'active'))
                    id_instance = cr.dictfetchall()[0]['id']
#                    stack=[]

                    cr.execute("select nextval('wkf_workitem_id_seq')")
                    id_new = cr.fetchone()[0]

                    sale_order_obj.write(cr, uid, so.id, { 'state': 'manual' })
                    sale_order_line_obj.write(cr, uid, so.id, { 'invoiced': False })
                    cr.execute("insert into wkf_workitem (id,act_id,inst_id,state) values (%s,%s,%s,'complete')", (id_new, res['id'], id_instance))

#                    workitem.create(cr, res, id_instance, ident, stack)
#                    invoiced = False
#                    for so_line in so.order_line:
#                        if so_line.invoiced:
#                            invoiced = True
#                            break

                    #wf_service.trg_validate(uid, 'sale.order', so.id, 'order_wait_invoice', cr)
                    #sale_order_obj.write(cr, uid, so.id, { 'state': 'manual' })

        else:
            deleted = super(df_account_invoice,self).unlink(cr, uid, ids, context)
        return deleted

    def check_lines_to_advance(self, cr, uid, sale_order, context=None):
        invoice_line_obj = self.pool.get('account.invoice.line')
        lines = True
        invoice_line_ids = []

        for line in sale_order.order_line:
            if line.invoiced:
                continue
            quantity = line.product_uom_qty
            cr.execute('select invoice_id from sale_order_line_invoice_rel where order_line_id = %s' %(line.id))
            sql_res = cr.dictfetchall()

            for sql in sql_res:
                invoice_line_ids.append(sql['invoice_id'])

            if(invoice_line_ids):
                invoice_lines = invoice_line_obj.browse(cr,uid,invoice_line_ids,context)
                for inv_line in invoice_lines:
                    quantity-= inv_line.quantity
            if quantity > 0:
                lines = False
                break
        return lines
    
    def confirm_paid(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        wf_service = netsvc.LocalService('workflow')
        self.write(cr, uid, ids, {'state':'paid'}, context=context)
        for inv_id, name in self.name_get(cr, uid, ids, context=context):
            message = _("Invoice '%s' is paid.") % name
            self.log(cr, uid, inv_id, message)
            invoice = self.browse(cr, uid, inv_id, context=context)
            if invoice.sale_order_id:
                wf_service.trg_write(uid, 'sale.order', invoice.sale_order_id.id, cr)
        return True


df_account_invoice()


class df_sale_order_line(osv.osv):
    _name = "sale.order.line"
    _inherit = 'sale.order.line'

    _columns = {
        'sale_order_lines':fields.many2many('sale.order.line','sale_order_line_invoice_rel','invoice_id','order_line_id','Sale Order Lines', readonly=True),
    }

    def invoice_line_context(self, cr, uid, lines, context=None):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        create_ids = []
        for line in self.browse(cr, uid, lines, context=context):
            vals = self._prepare_order_line_invoice_line(cr, uid, line, False, context)
            if vals:
                inv_id = self.pool.get('account.invoice.line').create(cr, uid, vals, context=context)
                cr.execute('insert into sale_order_line_invoice_rel (order_line_id,invoice_id) values (%s,%s)', (line.id, inv_id))
                create_ids.append(inv_id)
        return create_ids

    def _prepare_order_line_invoice_line(self, cr, uid, line, account_id=False, context=None):
        res = {}
        res = super(df_sale_order_line, self)._prepare_order_line_invoice_line(cr, uid, line, account_id, context=context)

        quantity = self.pool.get('sale.order').check_available_qty_line(cr, uid, line, context)

        if quantity == 0:
            res = {}
        else:
            res.update({
                    'account_analytic_id': line.account_analytic_id.id if line.account_analytic_id else False,
                    'discount': line.percent_line,
                    'quantity': quantity,
                    'invoice_line_tax_id': [(6, 0, [x.id for x in line.tax_id])],
                })

        return res

df_sale_order_line()


class df_sale_order(osv.osv):
    _inherit = 'sale.order'

    def _get_invoice_line(self, cr, uid, ids, context=None):
        result = {}
        for line in self.browse(cr, uid, ids, context=context):
            result[line.order_id.id] = True
        return result.keys()

    def _invoice_line(self, cursor, user, ids, name, arg, context=None):
        res = {}
        for sale in self.browse(cursor, user, ids, context=context):
            res[sale.id] = {'invoiced_lines_linked': True}
            order_existence = False
            for order_line in sale.order_line:
                if order_line.invoiced:
                    order_existence = True
                else:
                    res[sale.id] = {'invoiced_lines_linked': False}
                    break
            if not order_existence:
                res[sale.id] = {'invoiced_lines_linked': False}
        return res

    _columns = {
        'invoiced_lines_linked': fields.function(_invoice_line, string='Invoiced',
                                                 store={
                                                     'sale.order.line': (_get_invoice_line, ['invoiced'], 20),
                                                 },
                                                 multi='all', type='boolean',
                                                 help="It indicates that all sales lines has been linked with an invoice lines."),
    }

    def _prepare_invoice(self, cr, uid, order, lines, context=None):
        """Prepare the dict of values to create the new invoice for a
           sale order. This method may be overridden to implement custom
           invoice generation (making sure to call super() to establish
           a clean extension chain).
 
           :param browse_record order: sale.order record to invoice
           :param list(int) line: list of invoice line IDs that must be
                                  attached to the invoice
           :return: dict of value to create() the invoice
        """
        if context is None:
            context = {}

        journal_ids = self.pool.get('account.journal').search(cr, uid,
                                                              [('type', '=', 'sale'),
                                                               ('company_id', '=', order.company_id.id)],
                                                              limit=1)
        if not journal_ids:
            raise osv.except_osv(_('Error !'),
                                 _('There is no sales journal defined for this company: "%s" (id:%d)') % (
                                 order.company_id.name, order.company_id.id))

        invoice_vals = self.prepare_invoice_vals(cr, uid, order, lines, journal_ids, context)

        # Care for deprecated _inv_get() hook - FIXME: to be removed after 6.1
        invoice_vals.update(self._inv_get(cr, uid, order, context=context))

        return invoice_vals

    def prepare_invoice_vals(self, cr, uid, order, lines, journal_ids, context=None):
        invoice_vals = {}

        invoice_vals = {
            'name': order.client_order_ref or '',
            'origin': order.name,
            'sale_order_id': order.id,
            'type': 'out_invoice',
            'reference': order.client_order_ref or order.name,
            'account_id': order.partner_id.property_account_receivable.id,
            'partner_id': order.partner_id.id,
            'journal_id': journal_ids[0],
            'address_invoice_id': order.partner_invoice_id.id,
            'address_contact_id': order.partner_order_id.id,
            'invoice_line': [(6, 0, lines)],
            'currency_id': order.pricelist_id.currency_id.id,
            'comment': order.note,
            'payment_term': order.payment_term and order.payment_term.id or False,
            'fiscal_position': order.fiscal_position.id or order.partner_id.property_account_position.id,
            'date_invoice': context.get('date_invoice', False),
            'company_id': order.company_id.id,
            'user_id': order.user_id and order.user_id.id or False,
        }

        company_id = self.pool.get('res.company')._company_default_get(cr, uid, 'product.template', None)
        company = self.pool.get('res.company').browse(cr, uid, company_id, None)

        extra = True
        if (order.pricelist_id and order.pricelist_id.currency_id.id == company.currency_id.id):
            extra = False
        invoice_vals.update({
            'extra_currency': extra,
            })
        return invoice_vals

    def check_available_qty_line(self, cr, uid, line, context=None):
        invoice_line_obj = self.pool.get('account.invoice.line')
#        lines =[]
        invoice_line_ids = []

#        if line.invoiced:
#            continue
        quantity = line.product_uom_qty
        cr.execute('select invoice_id from sale_order_line_invoice_rel where order_line_id = %s' %(line.id))
        sql_res = cr.dictfetchall()

        for sql in sql_res:
            invoice_line_ids.append(sql['invoice_id'])

        if (invoice_line_ids):
            invoice_lines = invoice_line_obj.browse(cr, uid, invoice_line_ids, context)
            for inv_line in invoice_lines:
                quantity -= inv_line.quantity
            if quantity < 1e-4:
                quantity = 0
#        data = self.prepare_order_vals(cr, uid, line, quantity, context)
#        lines.append((0, 0, data))

        return quantity

    def action_advance_invoice(self, cr, uid, ids, context=None):
        sale_memory_obj = self.pool.get('df.sale.advance.payment.inv')
#        invoice_line_obj = self.pool.get('account.invoice.line')
        lines =[]
#        invoice_line_ids = []
        sale_order = self.browse(cr, uid, ids, context=context)
        for so in sale_order:
            for line in so.order_line:
                if line.invoiced:
                    continue
                quantity = self.check_available_qty_line(cr, uid, line, context)
#                quantity = line.product_uom_qty
#                cr.execute('select invoice_id from sale_order_line_invoice_rel where order_line_id = %s' %(line.id))
#                sql_res = cr.dictfetchall()
#
#                for sql in sql_res:
#                    invoice_line_ids.append(sql['invoice_id'])
#
#                if(invoice_line_ids):
#                    invoice_lines = invoice_line_obj.browse(cr,uid,invoice_line_ids,context)
#                    for inv_line in invoice_lines:
#                        quantity-= inv_line.quantity
                if quantity == 0:
                    continue
                data = self.prepare_order_vals(cr, uid, line, quantity, context)
                lines.append((0, 0, data))
        vals = {}
        if not lines:
            raise osv.except_osv(
                        _('Error'),
                        _("This sale order has no lines to advance."))
        vals['order_lines']= lines
        sale_memory = sale_memory_obj.create(cr, uid, vals, context)

        context.update({'sale_order_id': ids[0]})

        return {
            'name': _("Advance Invoice"),
            'view_mode': 'form',
            'view_id': False,
            'view_type': 'form',
            'res_model': 'df.sale.advance.payment.inv',
            'res_id': sale_memory,
            'type': 'ir.actions.act_window',
            'nodestroy': True,
            'target': 'new',
            'domain': '[]',
            'context': context
        }

    def prepare_order_vals(self, cr, uid, line, quantity, context=None):
        data = {}

        data = {
            'sale_order_line': line.id,
            'product_uom_qty': quantity,
            'product_uom': line.product_uom.id,
            'product_uos_qty': line.product_uos_qty,
            'product_uos': line.product_uos.id,
            'price_unit': line.price_unit,
            'discount': line.percent_line,
            'tax_id': line.tax_id,
            'product_id': line.product_id.id
            }
        return data

    def action_invoice_create(self, cr, uid, ids, grouped=False, states=['confirmed', 'done', 'exception'],
                              date_inv=False, context=None):
        res = False

        invoices_c = {}
        invoice_ids = []
        picking_obj = self.pool.get('stock.picking')
        invoice = self.pool.get('account.invoice')
        obj_sale_order_line = self.pool.get('sale.order.line')
        product_obj = self.pool.get('product.product')
        partner_currency = {}
        if context is None:
            context = {}

        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        context.update({'lang': user.context_lang})
        # If date was specified, use it as date invoiced, usefull when invoices are generated this month and put the
        # last day of the last month as invoice date
        if date_inv:
            context['date_inv'] = date_inv
        for o in self.browse(cr, uid, ids, context=context):

            currency_id = o.pricelist_id.currency_id.id
            if (o.partner_id.id in partner_currency) and (partner_currency[o.partner_id.id] <> currency_id):
                raise osv.except_osv(
                    _('Error !'),
                    _('You cannot group sales having different currencies for the same partner.'))

            partner_currency[o.partner_id.id] = currency_id
#            lines = []
            line_product_ids = []
            line_service_ids = []
            warehouse_ids = []
            invoices_ids = []
            for line in o.order_line:
                if line.invoiced:
                    continue
                elif (line.state in states):

                    if line.product_id.type == 'product':
                        invoice_ids.append(line.id)
                        #store_id = line.product_id.store_warehouse_id.id
                        #if not store_id in warehouse_ids:
                        #    warehouse_ids.append(store_id)
                    else:
                        invoice_ids.append(line.id)
#                        create_service_ids.append((0, 0, inv_lines_adv))

#                    lines.append(line.id)
            created_lines = []
            if invoice_ids:
                created_lines = obj_sale_order_line.invoice_line_create(cr, uid, invoice_ids, context)
            if created_lines:
                invoices_c.setdefault(o.partner_id.id, []).append((o, created_lines))
#            if not invoices_service:
#                for o in self.browse(cr, uid, ids, context=context):
#                    for i in o.invoice_ids:
#                        if i.state == 'draft':
#                            return i.id
            if invoices_c:
                for val in invoices_c.values():
                    if grouped:
                        res = self._make_invoice(cr, uid, val[0][0],
                                                 reduce(lambda x, y: x + y, [l for o, l in val], []), context=context)
                        invoice_ref = ''
                        for o, l in val:
                            invoice_ref += o.name + '|'
                            self.write(cr, uid, [o.id], {'state': 'progress'})
                            if o.order_policy == 'picking':
                                picking_obj.write(cr, uid, map(lambda x: x.id, o.picking_ids),
                                                  {'invoice_state': 'invoiced'})
                            if o.order_policy == 'postpaid':
                                    picking_obj.write(cr, uid, map(lambda x: x.id, o.picking_ids),
                                                      {'invoice_id': res})
                            cr.execute('delete from sale_order_invoice_rel where order_id=%s and invoice_id=%s',
                                       (o.id, res))
                            cr.execute('insert into sale_order_invoice_rel (order_id,invoice_id) values (%s,%s)',
                                       (o.id, res))
                                #                    cr.execute('insert into sale_order_invoice_rel (order_id,invoice_id) values (%s,%s)', (o.id, res))
                        invoice.write(cr, uid, [res], {'origin': invoice_ref, 'name': invoice_ref})
                    else:
                        for order, il in val:
                            res = self._make_invoice(cr, uid, order, il, context=context)
                            invoice_ids.append(res)
                            self.write(cr, uid, [order.id], {'state': 'progress'})
                            if order.order_policy == 'picking':
                                picking_obj.write(cr, uid, map(lambda x: x.id, order.picking_ids),
                                                  {'invoice_state': 'invoiced'})
                            if order.order_policy == 'postpaid':
                                    picking_obj.write(cr, uid, map(lambda x: x.id, order.picking_ids),
                                                      {'invoice_id': res})
                            cr.execute('delete from sale_order_invoice_rel where order_id=%s and invoice_id=%s',
                                       (o.id, res))
                            cr.execute('insert into sale_order_invoice_rel (order_id,invoice_id) values (%s,%s)',
                                       (order.id, res))


        return res

    def manual_invoice(self, cr, uid, ids, context=None):

        mod_obj = self.pool.get('ir.model.data')
        wf_service = netsvc.LocalService("workflow")
        sale_obj = self.pool.get('sale.order')

        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang':user.context_lang})


        inv_ids = set()
        inv_ids1 = set()
        for id in ids:
            for record in sale_obj.browse(cr, uid, id).invoice_ids:
                inv_ids.add(record.id)
#         inv_ids would have old invoices if any
        for id in ids:
            wf_service.trg_validate(uid, 'sale.order', id, 'manual_invoice', cr)
            for record in sale_obj.browse(cr, uid, id).invoice_ids:
                inv_ids1.add(record.id)
        inv_ids = list(inv_ids1.difference(inv_ids))



#        inv_obj = self.pool.get('account.invoice')
#        lines =[]
#        sale_order = self.browse(cr, uid, ids, context=context)
#        for so in sale_order:
#            for line in so.order_line:
#                if line.invoiced:
#                    continue
#                quantity = self.check_available_qty_line(cr, uid, line, context)
#
#                if quantity == 0:
#                    continue
#                data = {
#                    'name': line.product_id.name,
#                    'product_id': line.product_id.id,
#                    'account_id': res['account_id'],
#                    'price_unit': line.price_unit,
#                    'quantity': quantity,
#                    'discount': False,
#                    'uos_id': res.get('uos_id'),
#                    'invoice_line_tax_id': [(6, 0, res.get('invoice_line_tax_id'))],
#                    'account_analytic_id': sale.project_id.id or False,
#                    'discount': line.discount,
#                    }
#                data = self.prepare_order_vals(cr, uid, line, quantity, context)
#                lines.append((0, 0, data))
#        vals = {}
#        vals['order_lines']= lines
#        sale_memory = inv_obj.create(cr, uid, vals, context)
#
#        context.update({'sale_order_id': ids[0]})

        res = mod_obj.get_object_reference(cr, uid, 'account', 'invoice_form')
        res_id = res and res[1] or False

        for sale in self.browse(cr, uid, ids, context=context):
            tree_res = mod_obj.get_object_reference(cr, uid, 'account', 'invoice_tree')
            tree_id = tree_res and tree_res[1] or False
        inv_ids = list(inv_ids)
        
#        return {
#            'name': _('Customer Invoices'),
#            'view_type': 'form',
#            'view_mode': 'form,tree',
#            'res_model': 'account.invoice',
##            'view_id': [res_id],
##            'res_id': context['invoice_id'] and int(context['invoice_id'][0]) or False,
#            'view_id': False,
#            'views': [(tree_id, 'tree')],
#            'context': "{'type': 'out_invoice'}",
#            'type': 'ir.actions.act_window',
#            'domain': [('id', 'in', inv_ids)],
#        }
        message = _("Created customer invoices from this Order sale, go to the Customer Invoices menu to manage them.") % (inv_ids)
        sale_obj.log(cr, uid, ids[0], message)
        return {'type':'ir.actions.act_window_close'}

df_sale_order()


class df_account_invoice_line(osv.osv):
    _inherit = 'account.invoice.line'

    def unlink(self, cr, uid, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              account.invoice.line node'.
        @return: Returns to delete node.
        '''
        unlink_ids = []
        sale_order_line = self.pool.get('sale.order.line')

        for id in ids:
            cr.execute('select order_line_id from sale_order_line_invoice_rel where invoice_id = %s' % (id))
            sql_res = cr.dictfetchall()

            order_line_id = []
            for sql in sql_res:
                order_line_id.append(sql['order_line_id'])

            order_lines_invoiced_ids = sale_order_line.browse(cr, uid, order_line_id, context=None)

            for line in order_lines_invoiced_ids:
                #validate line is invoiced
                if line.invoiced:
#                    unlink_ids.append(id)
                    sale_order_line.write(cr, uid, [line.id], { 'invoiced': False } )
                    cr.execute('delete from sale_order_line_invoice_rel where invoice_id = %s and order_line_id = %s' %(line.id, id))
                    cr.commit();

        return super(df_account_invoice_line,self).unlink(cr, uid, ids, context=context)

df_account_invoice_line()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
