# coding=utf-8
from osv import fields, osv
from tools.translate import _
from tools import float_compare
from lxml import etree


class df_account_invoice(osv.osv):
    _inherit = 'account.invoice'

    def onchange_warehouse(self, cr, uid, ids, context=None):

        res = {}
        for obj in self.browse(cr, uid, ids, context):
            lines = [l.id for l in obj.invoice_line]
            if lines:
                self.pool.get('account.invoice.line').unlink(cr, uid, lines, context)
            res['invoice_line'] = None

        return {'value': res, }

    def check_existence_product(self, cr, uid, ids, context=None):
        from_sale = self.browse(cr, uid, ids[0], context).type in ('out_invoice', 'out_refund')
        if from_sale:
            for obj in self.browse(cr, uid, ids, context):
                picking_ids = [p.id for p in obj.picking_ids if p.state == 'done']
                if picking_ids:
                    for line in obj.invoice_line:
                        res = line.product_id
                        qty = line.quantity
                        uom = res.uom_id
                        compare_qty = float_compare(res.virtual_available * uom.factor, qty * res.uom_id.factor,
                                                    precision_rounding=res.uom_id.rounding)
                        if (res.type == 'product') and int(compare_qty) == -1 \
                                and (res.procure_method == 'make_to_stock'):
                            warn_msg = _(
                                'You plan to sell %.2f %s but you only have %.2f %s available !\nThe real stock is %.2f %s. (without reservations)') % \
                                       (qty, uom and uom.name or res.uom_id.name,
                                        max(0, res.virtual_available), res.uom_id.name,
                                        max(0, res.qty_available), res.uom_id.name)
                            raise osv.except_osv(_("Not enough stock ! : "), warn_msg)

        return True

    # def action_move_create(self, cr, uid, ids, context=None):
    #     res = super(df_account_invoice,self).action_move_create(cr, uid, ids, context=context)
    #
    #     self.action_provide_picking(cr, uid, ids, {}, False, context=context)
    #     return res

    def action_provide_picking(self, cr, uid, ids, invoice_obj=None, context=None):

        if not context:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        invoice_obj = invoice_obj or self.browse(cr, uid, ids[0], context)

        flag = False
        message = ''
        for line in invoice_obj.invoice_line:
            if line.product_id.type == 'product' and line.product_id.store_warehouse_id != invoice_obj.warehouse_id:
                message += '-' + line.product_id.name + ', '
                flag = True

        if flag:
            raise osv.except_osv(_("Warning"), _(
                "This product %s do not belong to a warehouse %s." % (message, invoice_obj.warehouse_id.name)))

        picking_ids = self.pool.get('stock.picking').create_from_invoice(cr, uid, ids, invoice_obj.id, context)
        if picking_ids:
            picking_objs = self.pool.get('stock.picking').browse(cr, uid, picking_ids, context)
            for picking in picking_objs:
                if picking.state == 'done':
                    context['pick_done'] = True
                    break
        invoice_obj.write({'provide_picking': False})
        invoice_obj.write({'state': 'pending'})
        return True

    def action_pending_to_draft(self, cr, uid, ids, context=None):
        if not context:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        vals = {'provide_picking': True, 'state': 'draft'}
        self.write(cr, uid, ids, vals, context)
        return True

    # def _picking_done(self, cr, uid, ids, field_name, args, context={}):
    #     result = {}
    #     for invoice in self.browse(cr, uid, ids, context):
    #         flag = False
    #         if invoice.picking_ids:
    #             for picking in invoice.picking_ids:
    #                 if picking.state == 'done':
    #                     flag = True
    #         result[invoice.id] = flag
    #     return result

    # def _picking_done_state(self, cr, uid, ids, context={}):
    #     result = {}
    #     for picking in self.pool.get('stock.picking').browse(cr, uid, ids, context=context):
    #         if picking.invoice_id:
    #             result[picking.invoice_id.id] = True
    #     return result.keys()

    def _all_lines_of_services(self, cr, uid, ids, field_name, args, context={}):
        result = {}
        flag = False
        for invoice in self.browse(cr, uid, ids, context):
            for line in invoice.invoice_line:
                flag = True
                if line.product_id.type != 'service':
                    flag = False
                    break
            result[invoice.id] = flag
        return result

    def _refund_cleanup_lines(self, cr, uid, lines):
        for line in lines:
            if 'stock_move_ids' in line:
                line['stock_move_ids'] = [(6, 0, line.get('stock_move_ids', []))]
        return super(df_account_invoice, self)._refund_cleanup_lines(cr, uid, lines)

    def unlink(self, cr, uid, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              node account invoice'.

        @return: Returns to delete node.
        '''
        if context is None:
            context = {}
        if not isinstance(ids, list):
            id = [ids]
        stock_picking_obj = self.pool.get('stock.picking')
        stock_id = stock_picking_obj.search(cr, uid, [('invoice_id', 'in', ids)], context=context)

        if stock_id:
            stock_picking_obj.write(cr, uid, stock_id, {'invoice_id': '', 'invoice_state': '2binvoiced'},
                                    context=context)
        return super(df_account_invoice, self).unlink(cr, uid, ids, context=context)

    _columns = {
        'provide_picking': fields.boolean('Provide Picking', readonly=True,
                                          help="It indicates that provide a picking."),
        'picking_ids': fields.one2many('stock.picking', 'invoice_id', 'Related Picking', readonly=True,
                                       help="This is a list of picking that has been generated for this invoice."),
        'warehouse_id': fields.many2one('stock.warehouse', 'Warehouse', readonly=True,
                                        states={'draft': [('readonly', False)]},
                                        help="This is a relation with a warehouse."),
        # 'picking_done': fields.function(_picking_done, string='Picking Done', type='boolean',
        #                                 store={
        #                                     'stock.picking': (_picking_done_state, ['state'], 50),
        #                                 }),
        'all_lines_of_services': fields.function(_all_lines_of_services, type='boolean', string='All of Services', method=True,
                        readonly=True)
        # 'warehouse_id': fields.dummy(string='Warehouse', relation='stock.warehouse', type='many2one'),
    }

    _defaults = {
        'provide_picking': False,
    }


df_account_invoice()


class df_account_invoice_line(osv.osv):
    _inherit = 'account.invoice.line'

    _columns = {
        'move_dest_id': fields.many2one('stock.move', 'Reservation Destination', ondelete='set null'),
        'product_type': fields.related('product_id', 'type', type='char', string='Product Type')
    }

    def fields_view_get(self, cr, uid, view_id=None, view_type='form', context=None, toolbar=False, submenu=False):
        '''
        Function fields_view_get: This function is responsible for creating the
                                  view for account.invoice.line model.

        @pararm view_id: Model View.

        @pararm view_type: Model Type View.

        @return: Returns a dict that contains the model view.
                 type: dict
        '''
        if context is None:
            context = {}
        res = super(df_account_invoice_line, self).fields_view_get(cr, uid, view_id=view_id, view_type=view_type,
                                                                   context=context, toolbar=toolbar, submenu=submenu)
        if view_type == 'form':
            doc = etree.XML(res['arch'])
            product_node = doc.xpath("//field[@name='product_id']")[0]
            domain = "[('type', 'not in', ['product', 'consu'])]"
            product_node.set('domain', domain)
            res['arch'] = etree.tostring(doc)
        return res

    def unlink(self, cr, uid, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              node account invoice line'.

        @return: Returns to delete node.
        '''
        if not ids:
            return True
        lines = self.browse(cr, uid, ids, context)
        from_picking = True if lines[0].invoice_id.picking_ids else False
        for line in lines:
            if from_picking and line.product_id.type in ['consu', 'product']:
                raise osv.except_osv(_("Error"), _(
                    "Invoice lines with stockables or consumables products proceeding from a picking can not be removed."))
        super(df_account_invoice_line, self).unlink(cr, uid, ids, context=context)
        return True

    def product_id_change(self, cr, uid, ids, product, uom, qty=0, name='', type='out_invoice', partner_id=False,
                          fposition_id=False, price_unit=False, address_invoice_id=False, currency_id=False,
                          context=None, company_id=None):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        a = False
        company_id = company_id if company_id != None else context.get('company_id', False)
        context = dict(context)
        context.update({'company_id': company_id})
        if not partner_id:
            raise osv.except_osv(_('No Partner Defined !'), _("You must first select a partner !"))
        if not product:
            if type in ('in_invoice', 'in_refund'):
                return {'value': {}, 'domain': {'product_uom': []}}
            else:
                return {'value': {'price_unit': 0.0}, 'domain': {'product_uom': []}}
        part = self.pool.get('res.partner').browse(cr, uid, partner_id, context=context)
        fpos_obj = self.pool.get('account.fiscal.position')
        fpos = fposition_id and fpos_obj.browse(cr, uid, fposition_id, context=context) or False

        if part.lang:
            context.update({'lang': part.lang})
        result = {}
        res = self.pool.get('product.product').browse(cr, uid, product, context=context)

        if type in ('in_invoice', 'in_refund'):
            if res.type in ('product'):
                a = res.property_stock_account_input.id
                if not a:
                    a = res.categ_id.property_stock_account_input_categ.id
            else:
                a = res.product_tmpl_id.property_account_expense.id
                if not a:
                    a = res.categ_id.property_account_expense_categ.id
        else:
            a = res.product_tmpl_id.property_account_income.id
            if not a:
                a = res.categ_id.property_account_income_categ.id

        if a:
            a = fpos_obj.map_account(cr, uid, fpos, a)
            if a:
                result['account_id'] = a

        if type in ('out_invoice', 'out_refund'):
            taxes = res.taxes_id and res.taxes_id or (
                a and self.pool.get('account.account').browse(cr, uid, a, context=context).tax_ids or False)
        else:
            taxes = res.supplier_taxes_id and res.supplier_taxes_id or (
                a and self.pool.get('account.account').browse(cr, uid, a, context=context).tax_ids or False)
        tax_id = fpos_obj.map_tax(cr, uid, fpos, taxes)

        if type in ('in_invoice', 'in_refund'):
            result.update({'price_unit': price_unit or res.standard_price, 'invoice_line_tax_id': tax_id})
        else:
            result.update({'price_unit': res.list_price, 'invoice_line_tax_id': tax_id})
        result['name'] = res.partner_ref

        domain = {}
        result['uos_id'] = res.uom_id.id or uom or False
        result['note'] = res.description
        if result['uos_id']:
            res2 = res.uom_id.category_id.id
            if res2:
                domain = {'uos_id': [('category_id', '=', res2)]}

        res_final = {'value': result, 'domain': domain}
        warning_msgs = ''

        if not company_id or not currency_id:
            return res_final

        company = self.pool.get('res.company').browse(cr, uid, company_id, context=context)
        currency = self.pool.get('res.currency').browse(cr, uid, currency_id, context=context)

        if company.currency_id.id != currency.id:
            if type in ('in_invoice', 'in_refund'):
                res_final['value']['price_unit'] = res.standard_price
            new_price = res_final['value']['price_unit'] * currency.rate
            res_final['value']['price_unit'] = new_price

        if uom:
            uom = self.pool.get('product.uom').browse(cr, uid, uom, context=context)
            if res.uom_id.category_id.id == uom.category_id.id:
                new_price = res_final['value']['price_unit'] * uom.factor_inv
                res_final['value']['price_unit'] = new_price

        if not uom:
            uom = res.uom_id

        compare_qty = float_compare(res.virtual_available * uom.factor, qty * res.uom_id.factor,
                                    precision_rounding=res.uom_id.rounding)
        if (res.type == 'product') and int(compare_qty) == -1 \
                and (res.procure_method == 'make_to_stock'):
            warn_msg = _(
                '\nYou plan to sell %.2f %s but you only have %.2f %s available !\nThe real stock is %.2f %s. (without reservations)') % \
                       (qty, uom and uom.name or res.uom_id.name,
                        max(0, res.virtual_available), res.uom_id.name,
                        max(0, res.qty_available), res.uom_id.name)
            warning_msgs += _("Not enough stock ! :") + warn_msg + "\n\n"

        if warning_msgs:
            res_final['warning'] = {
                'title': _('Configuration Error !'),
                'message': warning_msgs
            }
        return res_final


df_account_invoice_line()


class account_invoice_product_extension(osv.osv):
    _name = 'product.product'
    _inherit = 'product.product'

    def _check_product_in_invoice_line(self, cr, uid, product, context):
        invoice_line = self.pool.get('account.invoice.line')
        invoice_line_ids = invoice_line.search(cr, uid, [])
        invoice_line_objs = invoice_line.browse(cr, uid, invoice_line_ids, context)
        lines_from_picking = [line for line in invoice_line_objs if line.invoice_id.picking_ids]
        flag = False

        for line in lines_from_picking:
            if line.product_id.id == product.id:
                flag = True
                return flag
        return flag

    def write(self, cr, uid, ids, vals, context=None):
        '''
        Function write: Redeploying the function 'write' to save \
                        the product.

        @param vals: the current values for all fields to write,

        @return: Returns the function 'write' with the values​​.
        '''
        if context is None:
            context = {}
        if not isinstance(ids, list):
            id = [ids]
        product_objs = self.browse(cr, uid, ids, context)
        for p in product_objs:
            flag = self._check_product_in_invoice_line(cr, uid, p, context)
            if flag:
                exclude = {'type': p.type}
                for item in vals:
                    if item in exclude and vals.get(item) != exclude.get(item):
                        raise osv.except_osv(_('Error!'), _(
                            'You can not change product type in account invoices created from a picking.'))

        return super(account_invoice_product_extension, self).write(cr, uid, ids, vals, context)


account_invoice_product_extension()
