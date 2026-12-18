
from osv import fields, osv
import decimal_precision as dp
import netsvc
from tools.translate import _
from datetime import datetime, date, timedelta
from tools import DEFAULT_SERVER_DATE_FORMAT, DEFAULT_SERVER_DATETIME_FORMAT, float_compare


class df_stock_picking(osv.osv):
    _inherit = 'stock.picking'

    def fields_view_get(self, cr, uid, view_id=None, view_type=False,
                                context=None, toolbar=False, submenu=False):
        '''
        Function fields_view_get: This function is responsible for creating
                            the view for stock.picking model.

        @pararm view_id: Model View.

        @pararm view_type: Model Type View.

        @return: Returns a dict that contains the model view.
                 type: dict
        '''
        if not context:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        out_picking = context.get('out_picking', False)
        if view_type == 'tree' and out_picking:
            view_id = self.pool.get('ir.model.data'). \
                    get_object_reference(cr, uid, 'df_stock',
                                            'view_picking_tree')[1]
        return super(df_stock_picking, self). \
                    fields_view_get(cr, uid, view_id, view_type, context,
                                                            toolbar, submenu)

df_stock_picking()


class df_sale_order(osv.osv):
    _inherit = 'sale.order'

    def create(self, cr, uid, vals, context=None):
        """
        This method is used to create a sale.order node.
        :returns: dictionary with updated value to each node.
        """
        type_ord = 'offer'
        if vals and 'document_type' in vals:
            type_ord = vals['document_type']
        else:
            pass
        if type_ord == 'order':
            seq = self.pool.get('ir.sequence').\
                    next_by_code(cr, uid, 'sale.order.pv')
        else:
            seq = self.pool.get('ir.sequence'). \
                        next_by_code(cr, uid, 'sale.order')
        vals.update({'name': seq})

        return super(df_sale_order, self).\
                            create(cr, uid, vals, context=context)

    def view_header_get(self, cr, uid, view_id, view_type, context=None):
        if view_type == 'form':
            if not context:
                context = {}
                res_users_obj = self.pool.get('res.users')
                user = res_users_obj.browse(cr, uid, uid, context)
                context.update({'lang': user.context_lang})
            document_type = context.get('document_type', 'order')
            if document_type == 'offer':
                return _('Sale Offer')
            elif document_type == 'order':
                return _('Sale Order')
        return False

    def fields_view_get(self, cr, uid, view_id=None, view_type=False,
                            context=None, toolbar=False, submenu=False):
        '''
        Function fields_view_get: This function is responsible for creating
                            the view for sale.order model.
        @pararm view_id: Model View.
        @pararm view_type: Model Type View.
        @return: Returns a dict that contains the model view.
                 type: dict
        '''
        result = super(df_sale_order, self).fields_view_get(cr, uid, view_id,
                view_type, context=context, toolbar=toolbar, submenu=submenu)

        return result

    def onchange_price_list(self, cr, uid, ids, pricelist_id, lines_ids,
                                    partner_id, current_date, context=None):
        """
        This method is used to update fields: in case of pricelist field is
        selected.
        @param pricelist_id: pricelist select.
        @param lines_ids: lines select.
        @param partner_id: partner select.
        @param current_date: date select.
        @returns: dictionary with the new values of fields.
        """
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        res = {}
        temp_exists = {}
        lines_order = []

        # - determine product_uom_qty and date_planned based on seller info
        if not current_date:
            current_date = fields.date.context_today(self, cr, uid, context)

        if not pricelist_id:
            return {}
        product_pricelist = self.pool.get('product.pricelist')
        pricelist_obj = product_pricelist.\
                            browse(cr, uid, pricelist_id, context)
        currency_id = pricelist_obj.currency_id.id
        line_model = self.pool.get('sale.order.line')
        product_product = self.pool.get('product.product')

        for line in lines_ids:
            if line[0] == 2:
                line_model.unlink(cr, uid, [line[1]])
            if line[0] == 4:
                temp_exists = {}
                id_ = line[1]
                line_obj = line_model.browse(cr, uid, id_, context)
                product_uom_qty = line_obj.product_uom_qty  # quantity
                product = line_obj.product_id
                name = line_obj.name
                price_unit = line_obj.price_unit
                price_subtotal = line_obj.price_subtotal  # amount
                account_analytic_id = line_obj.account_analytic_id.id

                temp_exists.update({'account_analytic_id':
                        account_analytic_id, 'price_subtotal': price_subtotal,
                         'product_uom_qty': product_uom_qty, 'name': name,
                            'product_id': product.id})

            elif line[0] == 0:
                temp = line[2]
                product_uom_qty = temp['product_uom_qty']
                product = product_product. \
                    browse(cr, uid, temp['product_id'], context)
                price_unit = temp['price_unit']

            elif line[0] == 1:
                temp_exists = {}
                id_ = line[1]
                line_obj = line_model.browse(cr, uid, id_, context)
                temp = line[2]
                product_id = temp['product_id'] if 'product_id' in temp else \
                                                        line_obj.product_id.id
                product = product_product.browse(cr, uid, product_id, context)
                product_uom_qty = temp['product_uom_qty'] if \
                    'product_uom_qty' in temp else  line_obj.product_uom_qty
                price_unit = temp['price_unit'] if 'price_unit' in temp else \
                                                         line_obj.price_unit
                name = temp['name'] if 'name' in temp else line_obj.name
                price_subtotal = temp['price_subtotal'] if \
                        'price_subtotal' in temp else line_obj.price_subtotal
                account_analytic_id = temp['account_analytic_id'] if \
                        'account_analytic_id' in temp else \
                                        line_obj.account_analytic_id.id

                temp_exists.update({'account_analytic_id':
                                    account_analytic_id,
                                    'price_unit': price_unit,
                                    'price_subtotal': price_subtotal,
                                    'product_uom_qty': product_uom_qty,
                                    'name': name, 'product_id': product.id})
#                uom_id = product.uom_po_id.id

            temp_rate = line_model.onchange_rate(cr, uid, ids, currency_id,
                            product_uom_qty, pricelist_id, price_unit,
                                product.id, partner_id, current_date,
                                                            context)['value']

            if line[0] == 4 or line[0] == 1:
                temp_exists.update(temp_rate)
                line[2] = temp_exists
                lines_order.append((1, line[1], line[2]))
            elif line[0] == 0:
                line[2].update(temp_rate)
                lines_order.append((0, 0, line[2]))

        if lines_order:
            res.update({'order_line': lines_order})

        return {'value': res}

    def onchange_line(self, cr, uid, ids, order_lines, context=None):

        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

#        tax_obj = self.pool.get('account.tax')
#        cur_obj = self.pool.get('res.currency')
        sale_order_line = self.pool.get('sale.order.line')
#        cols_read_only = ['discount_order','surcharge_order']

        res = {}
        found = False
        val = False

        for order_line in order_lines:
            if order_line[0] != 2:
                if order_line[0] == 4:
                    line = sale_order_line. \
                            browse(cr, uid, order_line[1], context)
                    val = line.discount_line or line.surcharge_line

                elif order_line[0] == 1:
                    if not order_line[2].get('discount_line', False) and not \
                                    order_line[2].get('surcharge_line', False):
                        line = sale_order_line. \
                            browse(cr, uid, order_line[1], context)
                        val = line.checked_discount_line
                    if order_line[2].get('discount', False):
                        val = True
                    if order_line[2].get('discount_line', False):
                        val = True
                    if order_line[2].get('surcharge_line', False):
                        val = True
                else:
                    val = order_line[2].get('discount_line', False) or \
                                    order_line[2].get('surcharge_line', False)

                if val:
                    found = True

                    res['percent_order'] = 0.0
                    res['amount_percent_order'] = 0.0
                    res['total_percent_order'] = 0.0
                    res['surcharge_order'] = False
                    res['discount_order'] = False
                    continue

        res['checked_discount_line'] = found
        return {'value': res}

    def onchange_discount(self, cr, uid, ids, discount_order, surcharge_order,
                                                                context=None):
        '''
        Function onchange_discount: This function runs each time the boolean
        discount_order is changed prior.
        @pararm discount_order: boolean Selected
        @pararm surcharge_order: boolean Selected
        @return: Returns a dict that contains the values of the view.
                 type: dict
        '''
        res = {}

        if discount_order:
            res['discount_order'] = discount_order
            res['surcharge_order'] = not discount_order
            res['checked_discount_order'] = True

        if not surcharge_order and not discount_order:
            res['percent_order'] = 0.0
            res['amount_percent_order'] = 0.0
            res['discount_order'] = False
            res['surcharge_order'] = False
            res['checked_discount_order'] = False
            if ids and int(ids[0]):
#                for order in self.browse(cr, uid, ids, context=context):
                res = {
                         'percent_order': 0.0,
                         'amount_percent_order': 0.0,
                         'discount_order': False,
                         'surcharge_order': False,
                         'checked_discount_order': False,
                 }
                self.write(cr, uid, ids, res, context=context)

        return {'value': res}

    def onchange_surcharge(self, cr, uid, ids, surcharge_order, discount_order,
                                                                 context=None):
        '''
        Function onchange_discount: This function runs each time the boolean
        surcharge_order is changed prior.
        @pararm discount_order: boolean Selected
        @pararm surcharge_order: boolean Selected
        @return: Returns a dict that contains the values of the view.
                 type: dict
        '''
        res = {}

        if surcharge_order:
            res['discount_order'] = not surcharge_order
            res['surcharge_order'] = surcharge_order
            res['checked_discount_order'] = True
            if ids and int(ids[0]):
                res = {
                       'discount_order': not surcharge_order,
                       'surcharge_order': surcharge_order,
                       'checked_discount_order': True,
                       }
                self.write(cr, uid, ids, res, context=context)

        if not surcharge_order and not discount_order:
            res['percent_order'] = 0.0
            res['amount_percent_order'] = 0.0
            res['discount_order'] = False
            res['surcharge_order'] = False
            res['checked_discount_order'] = False
            if ids and int(ids[0]):
#                for order in self.browse(cr, uid, ids, context=context):
                res = {
                         'percent_order': 0.0,
                         'amount_percent_order': 0.0,
                         'discount_order': False,
                         'surcharge_order': False,
                         'checked_discount_order': False,
                 }
                self.write(cr, uid, ids, res, context=context)

        return {'value': res}

    def onchange_percent(self, cr, uid, ids, amount_untaxed, amount_tax,
                         amount_percent_order, percent_order, context=None):
        per = {'value': {'amount_percent_order': 0.00, 'percent_order': 0.00}}
        des = 0.0
        if not amount_tax:
            if percent_order == False:
                per['percent_order'] = 0.0
                per['amount_percent_order'] = 0.0
            elif percent_order:
                des = (amount_untaxed * (percent_order or 0.0)) / 100.0
                per['percent_order'] = percent_order
                per['amount_percent_order'] = des
        return {'value': per}

    def onchange_partner_id(self, cr, uid, ids, part, context=None):
        if not part:
            return {'value': {'partner_invoice_id': False,
                              'partner_shipping_id': False,
                              'partner_order_id': False,
                              'payment_term': False,
                              'fiscal_position': False}}

        addr = self.pool.get('res.partner'). \
            address_get(cr, uid, [part], ['delivery', 'invoice', 'contact'])
        part = self.pool.get('res.partner').browse(cr, uid, part)
        pricelist = part.property_product_pricelist and \
                        part.property_product_pricelist.id or False
        payment_term = part.property_payment_term and \
                                part.property_payment_term.id or False
        fiscal_position = part.property_account_position and \
                            part.property_account_position.id or False
        dedicated_salesman = part.user_id and part.user_id.id or uid
        val = {
            'partner_invoice_id': addr['invoice'],
            'partner_order_id': addr['contact'],
            'partner_shipping_id': addr['delivery'],
            'payment_term': payment_term,
            'fiscal_position': fiscal_position,
            'user_id': dedicated_salesman,
        }
        if pricelist:
            val['pricelist_id'] = pricelist
            pricelist_object = self.pool.get("product.pricelist").\
                            browse(cr, uid, pricelist, context=context)
            currency_id = pricelist_object.currency_id.id
            val['currency_id'] = currency_id
        return {'value': val}

    def onchange_order_policy(self, cr, uid, ids, order_policy, context=None):
        res = {}
        if order_policy and order_policy == 'picking' or \
                                    order_policy == 'postpaid':
            res['invoice_quantity'] = 'procurement'
        elif order_policy and order_policy == 'prepaid':
            res['invoice_quantity'] = 'order'

        return {'value': res}

    def onchange_project_id(self, cr, uid, ids, project_id, lines_ids,
                                                            context=None):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        res = {}
        lines_order = []

        if not project_id:
            return {}

        line_model = self.pool.get('sale.order.line')

        for line in lines_ids:
            if line[0] == 4:
                temp = {}
                line_obj = line_model.browse(cr, uid, line[1], context)
                if not line_obj.account_analytic_id:
                    temp.update({'account_analytic_id': project_id})

            elif line[0] == 1:
                temp = {}
                temp_line = line[2]
                line_obj = line_model.browse(cr, uid, line[1], context)
                if not temp_line['account_analytic_id']:
                    temp.update({'account_analytic_id': project_id})

            elif line[0] == 0:
                temp = {}
                temp_line = line[2]
                if not temp_line['account_analytic_id']:
                    temp.update({'account_analytic_id': project_id})

            if line[0] == 4 or line[0] == 1:
                lines_order.append((1, line[1], temp))
            elif line[0] == 0:
                line[2].update(temp)
                lines_order.append((0, 0, line[2]))

        if lines_order:
            res.update({'order_line': lines_order})

        return {'value': res}

    def onchange_amount(self, cr, uid, ids, amount_untaxed, amount_tax,
                        amount_percent_order, percent_order, context=None):
        per = {'value': {'amount_percent_order': 0.00, 'percent_order': 0.00}}
        des = 0.0
        if not amount_tax:
            if amount_percent_order == False:
                per['percent_order'] = 0.0
                per['amount_percent_order'] = 0.0
            elif amount_percent_order:
                des = ((amount_percent_order or 0.0) * 100.0) / amount_untaxed
                per['percent_order'] = des
                per['amount_percent_order'] = amount_percent_order
        return {'value': per}

    def _amount_percent_order(self, cr, uid, ids, context=None):
        #No se utiliza en ningun lugar.
        res = {}
        order_obj = self.browse(cr, uid, ids, context)
        desc = 0.0
        for obj in order_obj:
            if not obj.amount_tax:
                if obj.percent_order and \
                                (obj.surcharge_order or obj.discount_order):
                    price = obj.amount_untaxed
                    total = price * (1 - (obj.percent_order or 0.0) / 100.0)
                    desc = price - (total)
        res[obj.id] = desc
        return res

    def _total_percent_order(self, cr, uid, ids, field_name, arg,
                                                        context=None):
        #No se utiliza en ningun lugar.
        res = {}
        order_obj = self.browse(cr, uid, ids, context)
        desc = 0.0
        for obj in order_obj:
            if not obj.amount_tax:
                if obj.percent_order and \
                                (obj.surcharge_order or obj.discount_order):
                    price = obj.amount_untaxed
                    total = price * (1 - (obj.percent_order or 0.0) / 100.0)
                    desc = price - (total)
            res[obj.id] = {
                  'total_percent_order': 0.0,
                  'amount_percent_order': 0.0,
                  }
            res[obj.id]['total_percent_order'] = desc
        return res

    def _amount_all(self, cr, uid, ids, field_name, arg, context=None):
        cur_obj = self.pool.get('res.currency')
        res = {}
        percent = 0.0
        disc = 0.0
        amount_total = 0.0

        for order in self.browse(cr, uid, ids, context=context):
            res[order.id] = {
                'amount_untaxed': 0.0,
                'amount_tax': 0.0,
                'amount_total': 0.0,
                'amount_percent_order': 0.0,
                'total_percent_order': 0.0,
                'surcharge_order': False,
                'discount_order': False
            }
            val = val1 = 0.0
            if not order.pricelist_id:
                continue
            cur = order.pricelist_id.currency_id

            for line in order.order_line:
                val1 += line.price_subtotal
                val += self._amount_line_tax(cr, uid, line, context=context)
            res[order.id]['amount_tax'] = cur_obj.round(cr, uid, cur, val) \
                                                                if cur else 0.0
            res[order.id]['amount_untaxed'] = cur_obj. \
                                    round(cr, uid, cur, val1) if cur else 0.0
            amount_total = res[order.id]['amount_untaxed'] + \
                                                    res[order.id]['amount_tax']
            res[order.id]['amount_total'] = amount_total

            if not order.checked_discount_line:
                if not order.surcharge_order and not order.discount_order:
                    res[order.id].update({'percent_order': 0.0,
                                          'amount_percent_order': 0.0,
                                          'total_percent_order': 0.0})
                elif order.percent_order and (order.surcharge_order or \
                                                         order.discount_order):
                    percent = order.amount_percent_order
                    subtotal = order.amount_untaxed
                    total = subtotal *  \
                                (1 - (order.percent_order or 0.0) / 100.0)
                    disc = subtotal - (total)
                    res[order.id].update({'amount_percent_order': percent,
                                          'total_percent_order': disc
                                           })
                    if res[order.id]['total_percent_order'] and \
                                                        order.discount_order:
                        amount_total = res[order.id]['amount_untaxed'] + \
                                            res[order.id]['amount_tax'] - disc
                        res[order.id].update({'amount_total': amount_total})
                    if res[order.id]['total_percent_order'] and \
                                                        order.surcharge_order:
                        amount_total = res[order.id]['amount_untaxed'] + \
                                            res[order.id]['amount_tax'] + disc
                        res[order.id].update({'amount_total': amount_total})

            if amount_total < 0.0:
                    raise osv.except_osv(_('Error !'),
                            _("The amount total cannot be less than zero."))
        return res

    def _get_order(self, cr, uid, ids, context=None):
        result = {}
        for line in self.pool.get('sale.order.line').browse(cr, uid, ids,
                                                            context=context):
            result[line.order_id.id] = True
        return result.keys()

    def action_order_create(self, cr, uid, ids, context=None):
        '''  Funcionalidad: Crea tantos Pedidos de Venta (estado: En proceso)
            como clientes distintos contengan las lineas.
            Se conserva el Pedido original con todas sus lineas.
        '''
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)

        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        order_model = self.pool.get('sale.order')
        sale_order_line_id = self.pool.get('sale.order.line')
        wf_service = netsvc.LocalService("workflow")
        order_ids = []
        order_id = []

        for obj in self.browse(cr, uid, ids, context):

            order_lines = obj.order_line
            if not order_lines or not obj.amount_total:
                raise osv.except_osv(_('Error !'),
        _("You can't create a sale order from an offer without detail lines."))

            partner_ids = []

            for line in order_lines:
                partner_id = line.line_partner_id.id
                if not partner_id in partner_ids:
                    partner_ids.append(partner_id)

            for partner_id in partner_ids:
                lines_to_create = []
                data = {}
                res = {}
                is_product = False
                lines_ids = sale_order_line_id.search(cr, uid,
                                    [('line_partner_id', '=', partner_id),
                                     ('order_id', '=', obj.id)])

                for line in sale_order_line_id. \
                                        browse(cr, uid, lines_ids, context):
                    data = self.create_line(cr, uid, line, obj,
                                                        context=context)
                    lines_to_create.append((0, 0, data))
                    if line.product_id.product_tmpl_id.type in ('product'):
                        is_product = True
                # Cambiando la politica de facturacion si no hay productos
                # almacenables en las lineas
                if not is_product:
                    obj.order_policy = 'prepaid'

                res = self.create_order(cr, uid, partner_id, lines_to_create,
                                                        obj, context=context)

                order_id = order_model.create(cr, uid, res, context=context)
                order_ids.append(order_id)
                wf_service.trg_validate(uid, 'sale.order', order_id,
                                                    'order_confirm', cr)

            sale_order_line_id.write(cr, uid, [l.id for l in obj.order_line],
                                                        {'state': 'done_my'})

            self.write(cr, uid, obj.id, {'state': 'done_my'})

        return order_ids

    def create_order(self, cr, uid, partner_id, lines_to_create, obj,
                                                            context=None):
        """
        This method is used to prepare a sale.order node.
        :returns: dictionary with updated value to each node.
        """
        res_partner_id = self.pool.get('res.partner')

        partner_invoice_id = res_partner_id.address_get(cr, uid, [partner_id],
                                                    ['invoice'])['invoice'],
        partner_order_id = res_partner_id.address_get(cr, uid, [partner_id],
                                                      ['contact'])['contact'],
        partner_shipping_id = res_partner_id.address_get(cr, uid, [partner_id],
                                                    ['delivery'])['delivery'],

        account_analityc = 0
        if obj.project_id:
            account_analityc = obj.project_id.id
        res = {
#           'name': self.pool.get('ir.sequence').get(cr, uid, 'sale.order.pv'),
            'shop_id': obj.shop_id.id,
            'client_order_ref': obj.client_order_ref,
            'date_order': fields.datetime.now(),
            'invoiced': obj.invoiced,
            'shipped': obj.shipped,
            'state': 'draft',
            'partner_id': partner_id,
            'pricelist_id': obj.pricelist_id.id,
            'partner_invoice_id': partner_invoice_id,
            'partner_order_id': partner_order_id,
            'partner_shipping_id': partner_shipping_id,
            'order_line': lines_to_create,
            'discount_order': obj.discount_order,
            'surcharge_order': obj.surcharge_order,
            'percent_order': obj.percent_order,
            'checked_discount_line': obj.checked_discount_line,
            'checked_discount_order': obj.checked_discount_order,
            'document_type': 'order',
            'expired_date': obj.expired_date,
            'due_date': obj.due_date,
            'incoterm': obj.incoterm.id,
            'picking_policy': obj.picking_policy,
            'order_policy': obj.order_policy,
            'invoice_quantity': obj.invoice_quantity,
            'user_id': obj.user_id.id,
            'note': obj.note,
#                    'section_id': obj.section_id.id,
#                    'origin': _('Offer: %s') % str(obj.name),
            'origin': obj.name,
            'origin_id': obj.id,
            'payment_term': obj.payment_term.id,
            'fiscal_position': obj.fiscal_position.id,
            'project_id': account_analityc,
            'company_id': obj.company_id.id,
        }
        return res

    def create_line(self, cr, uid, line, order, context=None):
        """
        This method is used to prepare a sale.order.line node.
        :returns: dictionary with updated value to each node.
        """
        account_analityc = 0
        if line.account_analytic_id:
            account_analityc = line.account_analytic_id.id if \
                line.account_analytic_id else (order.project_id.id if \
                                               order.project_id else False)

        data = {
            'name': line.name,
            'delay': line.delay,
            'product_id': line.product_id.id,
            'invoice_lines': [(6, 0, [l.id for l in line.invoice_lines])],
            'invoiced': line.invoiced,
            'price_unit': line.price_unit,
            'tax_id': [(6, 0, [l.id for l in line.tax_id])],
            'type': line.type,
            'address_allotment_id': line.address_allotment_id.id,
            'product_uom_qty': line.product_uom_qty,
            'product_uom': line.product_uom.id,
            'product_uos_qty': line.product_uos_qty,
            'product_uos': line.product_uos.id,
            'product_packaging': line.product_packaging.id,
            'discount': line.discount,
            'discount_ro': line.discount_ro,
            'percent_line': line.percent_line,
            'checked_discount_line': line.checked_discount_line,
            'notes': line.notes,
            'th_weight': line.th_weight,
            'line_partner_id': line.line_partner_id.id,
            'discount_line': line.discount_line,
            'surcharge_line': line.surcharge_line,
            'document_type': 'order',
            'property_ids': [(6, 0, [l.id for l in line.property_ids])],
            'account_analytic_id': account_analityc,
        }
        return data

    def _picked_rate(self, cr, uid, ids, name, arg, context=None):
        if not ids:
            return {}
        res = {}
        tmp = {}
        for id_ in ids:
            tmp[id_] = {'picked': 0.0, 'total': 0.0}
        cr.execute('''SELECT
                p.sale_id as sale_order_id, sum(m.product_qty) as nbr,
                mp.state as procurement_state, m.state as move_state,
                p.type as picking_type
            FROM
                stock_move m
            LEFT JOIN
                stock_picking p on (p.id=m.picking_id)
            LEFT JOIN
                procurement_order mp on (mp.move_id=m.id)
            WHERE
                p.sale_id IN %s GROUP BY m.state, mp.state,
                p.sale_id, p.type''', (tuple(ids),))

        for item in cr.dictfetchall():
            if item['move_state'] == 'cancel':
                continue

            if item['picking_type'] == 'in':  # this is a returned picking
                # Deducting the return picking qty
                tmp[item['sale_order_id']]['total'] -= item['nbr'] or 0.0
                if item['procurement_state'] == 'done' or \
                                                item['move_state'] == 'done':
                    tmp[item['sale_order_id']]['picked'] -= item['nbr'] or 0.0
            else:
                tmp[item['sale_order_id']]['total'] += item['nbr'] or 0.0
                if item['procurement_state'] == 'done' or \
                                                item['move_state'] == 'done':
                    tmp[item['sale_order_id']]['picked'] += item['nbr'] or 0.0

        for order in self.browse(cr, uid, ids, context=context):
            if order.shipped:
#                res[order.id] = 100.0
                tot = 0.0
                for picking in order.picking_ids:
#                    for picking in self.pool.get('stock.picking'). \
#                    browse(cr, uid, pi.id, context=context):
                    for line in picking.move_lines:
                        tot += line.product_qty
                if tot:
                    o_tot = 0.0
                    for li in order.order_line:
                        o_tot += li.product_uom_qty

                    res[order.id] = min(100.0, tot * 100.0 / (o_tot or 1.00))

            else:
                res[order.id] = tmp[order.id]['total'] and (100.0 * tmp[order.id]['picked'] / tmp[order.id]['total']) or 0.0
        return res

    def _invoiced_amount(self, cursor, user, ids, name, arg, context=None):
        res = {}
        for sale in self.browse(cursor, user, ids, context=context):
            tot = 0.0
            for invoice in sale.invoice_ids:
                if invoice.state not in ('draft', 'cancel'):
                    tot += invoice.amount_untaxed
            if tot:
                res[sale.id] = tot
            else:
                res[sale.id] = 0.0
        return res

    def _invoiced_rate(self, cursor, user, ids, name, arg, context=None):
        res = {}
        for sale in self.browse(cursor, user, ids, context=context):
            tot = 0.0
            for invoice in sale.invoice_ids:
                if invoice.state not in ('draft', 'cancel'):
                    tot += invoice.amount_untaxed
            if tot:
                res[sale.id] = min(100.0, tot * 100.0 / \
                                    (sale.amount_untaxed or 1.00))
            else:
                res[sale.id] = 0.0
        return res

    def _invoiced_search(self, cursor, user, obj, name, args, context=None):
        if not len(args):
            return []
        clause = ''
        sale_clause = ''
        no_invoiced = False
        for arg in args:
            if arg[1] == '=':
                if arg[2]:
                    clause += 'AND inv.state = \'paid\''
                else:
                    clause += 'AND inv.state != \'cancel\' AND sale.state != \'cancel\'  AND inv.state <> \'paid\'  AND rel.order_id = sale.id '
                    sale_clause = ',  sale_order AS sale '
                    no_invoiced = True

        cursor.execute('SELECT rel.order_id ' \
                'FROM sale_order_invoice_rel AS rel, account_invoice AS inv '+ sale_clause + \
                'WHERE rel.invoice_id = inv.id ' + clause)
        res = cursor.fetchall()
        if no_invoiced:
            cursor.execute('SELECT sale.id ' \
                    'FROM sale_order AS sale ' \
                    'WHERE sale.id NOT IN ' \
                        '(SELECT rel.order_id ' \
                        'FROM sale_order_invoice_rel AS rel) and sale.state != \'cancel\'')
            res.extend(cursor.fetchall())
        if not res:
            return [('id', '=', 0)]
        return [('id', 'in', [x[0] for x in res])]

    def unlink(self, cr, uid, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                            sale.order node if this is not in Processed state'.
        @return: Returns to delete node.
        '''
        sale_orders = self.read(cr, uid, ids, ['state'], context=context)
        unlink_ids = []
        for s in sale_orders:
            if s['state'] in ['draft', 'cancel_my', 'cancel']:
                unlink_ids.append(s['id'])
            if s['state'] in ['done_my']:
                raise osv.except_osv(_('Invalid action !'),
                    _('You can not delete a sale offer in state Processed.'))
            if s['state'] not in ['draft', 'cancel', 'done_my', 'cancel_my']:
                raise osv.except_osv(_('Invalid action !'),
                     _("In order to delete a confirmed sale order, "
                       "you must cancel it before ! To cancel a sale order, "
                       "you must first cancel related delivery orders."))
        return osv.osv.unlink(self, cr, uid, unlink_ids, context=context)

    def action_cancel(self, cr, uid, ids, context=None):
        wf_service = netsvc.LocalService("workflow")
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        context.update({'lang': user.context_lang})

        sale_order_line_obj = self.pool.get('sale.order.line')
        proc_obj = self.pool.get('procurement.order')
        for sale in self.browse(cr, uid, ids, context=context):
#            e = sale.document_type
            for pick in sale.picking_ids:
                if pick.state not in ('draft', 'cancel'):
                    raise osv.except_osv(
                        _('Could not cancel sales order !'),
        _('You must first cancel all picking attached to this sales order.'))
                if pick.state == 'cancel':
                    for mov in pick.move_lines:
                        proc_ids = proc_obj.search(cr, uid,
                                                   [('move_id', '=', mov.id)])
                        if proc_ids:
                            for proc in proc_ids:
                                wf_service.trg_validate(uid,
                                        'procurement.order', proc,
                                                    'button_check', cr)
            for r in self.read(cr, uid, ids, ['picking_ids']):
                for pick in r['picking_ids']:
                    wf_service.trg_validate(uid, 'stock.picking', pick,
                                                    'button_cancel', cr)
            for inv in sale.invoice_ids:
                if inv.state not in ('draft', 'cancel'):
                    raise osv.except_osv(
                        _('Could not cancel this sales order !'),
        _('You must first cancel all invoices attached to this sales order.'))
            for r in self.read(cr, uid, ids, ['invoice_ids']):
                for inv in r['invoice_ids']:
                    wf_service.trg_validate(uid, 'account.invoice', inv,
                                                        'invoice_cancel', cr)
            for l in sale.order_line:
                if sale.document_type in ('offer'):
                    sale_order_line_obj.write(cr, uid, l.id,
                                              {'state': 'cancel_my'})
                else:
                    sale_order_line_obj.write(cr, uid, l.id,
                                              {'state': 'cancel'})
            message = _("The sales order '%s' has been cancelled.") % \
                                                                (sale.name,)
            self.log(cr, uid, sale.id, message)
        if sale.document_type in ('offer'):
            self.write(cr, uid, ids, {'state': 'cancel_my'})
        else:
            pv_ids = self.search(cr, uid, [('origin_id', '=', sale.origin_id),
                        ('state', 'not in', ['cancel']),
                        ('document_type', '=', 'order')])
            if pv_ids:
                pending = []
                for p_id in pv_ids:
                    if p_id in ids:
                        pass
                    else:
                        pending.append(p_id)
                if not pending:
                    self.write(cr, uid, sale.origin_id, {'state': 'cancel_my'})
                    message = _("The sale offer '%s' has been cancelled.") % \
                                                                (sale.origin,)
                    self.log(cr, uid, sale.id, message)
            self.write(cr, uid, ids, {'state': 'cancel'})
        return True

    def _get_expired_date(self, cr, uid, ids, field_name, args, context=None):
        res = {}

        for o in self.browse(cr, uid, ids):
            state_id = o.state
            vdate = None

            if state_id in ('draft', 'manual'):
                vdate = str(datetime.strptime(o.due_date, '%Y-%m-%d'))
                today = datetime.today().strftime('%Y-%m-%d 00:00:00')
                if vdate < today:
                    res[o.id] = 1
                else:
                    res[o.id] = 0
            else:
                res[o.id] = 0
        return res

    def read(self, cr, uid, ids, fields=None, context=None,
                                                    load='_classic_read'):

        res = super(df_sale_order, self).read(cr, uid, ids, fields=fields,
                                                context=context, load=load)
        return res

    def action_wait(self, cr, uid, ids, context=None):

        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        context.update({'lang': user.context_lang})

        for o in self.browse(cr, uid, ids):
            if not o.order_line:
                raise osv.except_osv(_('Error !'),
                _('You cannot confirm a sale order which has no line.'))
            if (o.order_policy == 'manual' or o.order_policy == 'prepaid'):
                self.write(cr, uid, [o.id], {'state': 'manual',
                                             'date_confirm': fields.date. \
                                                context_today(self, cr, uid,
                                                            context=context)})
            else:
                self.write(cr, uid, [o.id], {'state': 'progress',
                                             'date_confirm': fields.date. \
                                                context_today(self, cr, uid,
                                                            context=context)})
            self.pool.get('sale.order.line').button_confirm(cr, uid,
                                                [x.id for x in o.order_line])
            message = _("The quotation '%s' has been converted to a "
                        "sales order.") % (o.name,)
            self.log(cr, uid, o.id, message)

        return True

    def action_ship_create(self, cr, uid, ids, context=None):
        for order in self.browse(cr, uid, ids, context=context):
            self._create_pickings_and_procurements(cr, uid, order,
                                order.order_line, None, context=context)
        return True

    def _get_order_tax(self, cr, uid, ids, context=None):
        result = {}
        sale_line = self.pool.get('sale.order.line')
        line_ids = sale_line.search(cr, uid, [('tax_id', 'in', ids)])
        for line in sale_line.browse(cr, uid, line_ids, context):
            if line.state == 'draft':
                result[line.order_id.id] = True
        return result.keys()

    def _check_due_date(self, cr, uid, ids):
        for dis in self.browse(cr, uid, ids):
            if not dis.due_date:
                due_date = (date.today() + timedelta(30)).strftime('%Y-%m-%d')
                return due_date
            else:
                return True

    def _check_detail_lines(self, cr, uid, ids):
        order_obj = self.browse(cr, uid, ids)
        for order in order_obj:
            if not order.order_line:
                return False
            else:
                return True

    def _get_currency_id(self, cr, uid, ids, name, arg, context=None):
        res = {}
        for sale in self.browse(cr, uid, ids, context=context):
            if sale.pricelist_id:
                res[sale.id] = sale.pricelist_id.currency_id.id
        return res

    _columns = {
        'document_type': fields.selection([('offer', 'Sale Offer'),
                            ('order', 'Sale Order')], 'Document Type',
            help="This type is used to separate sale offer and sale order"),
        'percent_order': fields.float('Percent (%)', digits=(16, 2),
                        readonly=True, states={'draft': [('readonly', False)],
                            'done_my': [('readonly', True)]},
                    help="Value in percent (%) to discount or to surcharge."),
        'amount_percent_order': fields.float('Amount', digits=(16, 2),
                        readonly=True, invisible=True,
                        states={'draft': [('readonly', False),
                            ('invisible', False)],
                        'done_my': [('readonly', True)]},
                            help="Amount of discount or surcharge applied."),
        'total_percent_order': fields.function(_amount_all,
                            digits_compute=dp.get_precision('Sale Price'),
                             string='Amount', readonly=True,
                             states={'draft': [('invisible', True)]},
                             help="Amount of discount or surcharge applied.",
            store={
                'sale.order': (lambda self, cr, uid, ids, c={}: ids,
                             ['order_line',
                              'amount_percent_order',
                              'percent_order',
                              'discount_order',
                              'surcharge_order'], 10),
                'sale.order.line': (_get_order,
                                    ['price_unit',
                                     'tax_id',
                                     'discount',
                                     'product_uom_qty'], 10),
            },
            multi='sums'
            ),
        'amount_total': fields.function(_amount_all,
                            digits_compute=dp.get_precision('Sale Price'),
                            string='Total',
            store={
                'sale.order': (lambda self, cr, uid, ids, c={}: ids,
                               ['order_line',
                                'amount_percent_order',
                                'percent_order',
                                'discount_order',
                                'surcharge_order'], 10),
                'sale.order.line': (_get_order,
                                    ['price_unit',
                                     'tax_id',
                                     'discount',
                                     'product_uom_qty'], 10),
                'account.tax': (_get_order_tax, ['amount', 'type'], 10),
            },
            multi='sums', help="The total amount."),
        'amount_untaxed': fields.function(_amount_all,
                            digits_compute=dp.get_precision('Sale Price'),
                                                    string='Untaxed Amount',
            store={
                'sale.order': (lambda self, cr, uid, ids, c={}: ids,
                                ['order_line',
                                'amount_percent_order',
                                'percent_order',
                                'discount_order',
                                'surcharge_order'], 10),
                'sale.order.line': (_get_order,
                                    ['price_unit',
                                    'tax_id',
                                    'discount',
                                    'product_uom_qty'], 10),
                'account.tax': (_get_order_tax,
                                 ['amount', 'type'], 10),
            },
            multi='sums',
        help="The amount without applying taxes, surcharges or discounts."),
        'amount_tax': fields.function(_amount_all,
                    digits_compute=dp.get_precision('Sale Price'),
                                                        string='Taxes',
            store={
                'sale.order': (lambda self, cr, uid, ids, c={}: ids,
                               ['order_line',
                                'amount_percent_order',
                                'percent_order',
                                'discount_order',
                                'surcharge_order'], 10),
                'sale.order.line': (_get_order,
                                    ['price_unit',
                                     'tax_id',
                                     'discount',
                                     'product_uom_qty'], 10),
                'account.tax': (_get_order_tax, ['amount', 'type'], 10),
            },
            multi='sums', help="The tax amount."),
        'checked_discount_line': fields.boolean('Check Discount Line',
                                                    help="", invisible=True),
        'checked_discount_order': fields.boolean('Check Discount Order',
                                                    help="", invisible=True),
        'discount_order': fields.boolean('Discount', readonly=True,
                                states={'draft': [('readonly', False)]},
        help="Check this checkbox if you want to apply a discount amount."),
        'surcharge_order': fields.boolean('Surcharge', readonly=True,
                            states={'draft': [('readonly', False)]},
        help="Check this checkbox if you want to apply a surcharge amount."),
        'invoiced_amount': fields.function(_invoiced_amount,
                                            string='Invoiced Amount'),
        'picked_rate': fields.function(_picked_rate, string='Picked',
                                                            type='float'),
        'invoiced_rate': fields.function(_invoiced_rate, string='Invoiced',
                                                                type='float'),
        'state': fields.selection([
            ('draft', 'Offer'),
            ('waiting_date', 'Waiting Schedule'),
            ('manual', 'To Invoice'),
            ('progress', 'In Progress'),
            ('shipping_except', 'Shipping Exception'),
            ('invoice_except', 'Invoice Exception'),
            ('done', 'Done'),
            ('done_my', 'Processed'),
            ('cancel', 'Cancelled'),
            ('cancel_my', 'Cancelled')
            ], 'Order State', readonly=True, help="Gives the state of the quotation or sales order. \nThe exception state is automatically set when a cancel operation occurs in the invoice validation (Invoice Exception) or in the picking list process (Shipping Exception). \nThe 'Waiting Schedule' state is set when the invoice is confirmed but waiting for the scheduler to run on the order date.", select=True),
        'create_date': fields.datetime('Creation Date', readonly=True,
                    select=True, help="Date on which sales order is created."),
        'due_date': fields.date('Due Date', required=True, readonly=True,
                    select=True, states={'draft': [('readonly', False)]},
                                        help="Due date of this document."),
        'expired_date': fields.function(_get_expired_date, type='boolean',
                                                string='Expired', method=True),
        'order_policy': fields.selection([
            ('picking', 'Invoice based on deliveries'),
            ('postpaid', 'Invoice on order after delivery'),
            ('prepaid', 'Pay before delivery')], 'Invoice Policy',
                            required=True, readonly=True,
                                states={'draft': [('readonly', False)]},
                help="""The Invoice Policy is used to synchronise invoice and delivery operations.
                      - The 'Invoice based on deliveries' choice is used to create an invoice during the picking process.
                      - The 'Invoice on order after delivery' choice will generate the draft invoice based on sales order after all picking lists have been finished.
                      - The 'Pay before delivery' choice will first generate the invoice and then generate the picking order after the payment of this invoice."""),
        'date_order': fields.date('Date', required=True, readonly=True,
                        select=True, states={'draft': [('readonly', False)],
                                             'manual': [('readonly', False)]}),
        'shop_id': fields.many2one('sale.shop', 'Shop', readonly=True,
                                   states={'draft': [('readonly', False)]}),
        'company_id': fields.related('shop_id', 'company_id', type='many2one',
                        relation='res.company', string='Company', store=True,
                    readonly=True, states={'draft': [('readonly', False)]}),
        'origin_id': fields.integer('Origin Offer ID', readonly=True),
        'currency_id': fields.related('pricelist_id', 'currency_id',
                        type='many2one', relation='res.currency',
                                    string='Currency', readonly=True),
    }

    _defaults = {
        'document_type': lambda self, cr, uid, context: \
                        context['document_type'] if context and \
                                    'document_type' in context else 'offer',
        'due_date': lambda *a: (date.today() + timedelta(30)). \
                                                    strftime('%Y-%m-%d'),
        'picking_policy': lambda *a: 'direct',
        'order_policy': lambda *a: 'picking',
        'name': False,
        'company_id': lambda self, cr, uid, c: self.pool.get('res.company'). \
                        _company_default_get(cr, uid, 'sale.order', context=c),
    }
    _sql_constraints = [
        ('date_check', "CHECK (date_order <= due_date)",
            "The expedition date must be before or equal to the due date!"),
    ]
    _constraints = [
        (_check_due_date, '.', ['due_date']),
        (_check_detail_lines,
                    "Error! You can't create a sale offer without "
                        "detail lines.",
                    ['order_line']),
    ]
df_sale_order()


class df_sale_order_line(osv.osv):
    _inherit = 'sale.order.line'

    def onchange_discount_line(self, cr, uid, ids, discount_line,
                                    surcharge_line, discount, context=None):
        res = {}
        if discount_line:
            res['discount_line'] = discount_line
            res['surcharge_line'] = not discount_line
            res['checked_discount_line'] = True
            if discount:
                res['percent_line'] = - discount

        if not surcharge_line and not discount_line:
            res['discount'] = 0.0
            res['discount_ro'] = 0.0
            res['percent_line'] = 0.0
            res['discount_line'] = False
            res['surcharge_line'] = False
            res['checked_discount_line'] = False

        return {'value': res}

    def onchange_surcharge_line(self, cr, uid, ids, surcharge_line,
                                    discount_line, discount, context=None):
        res = {}

        if surcharge_line:
            res['discount_line'] = not surcharge_line
            res['surcharge_line'] = surcharge_line
            res['checked_discount_line'] = True
            if discount:
                res['percent_line'] = discount

        if not surcharge_line and not discount_line:
            res['discount'] = 0.0
            res['discount_ro'] = 0.0
            res['percent_line'] = 0.0
            res['discount_line'] = False
            res['surcharge_line'] = False
            res['checked_discount_line'] = False
        return {'value': res}

    def onchange_line_percent(self, cr, uid, ids, discount, discount_line,
                                                surcharge_line, context=None):
        res = {}
        if discount and discount_line:
            res['percent_line'] = - discount
        elif discount and surcharge_line:
            res['percent_line'] = discount
        return {'value': res}

    def onchange_rate(self, cr, uid, ids, currency_id, quantity, pricelist_id,
                            price_unit, product_id, partner_id, current_date,
                                                                context=None):

        res = {}

        if not product_id:
            return res

        if not current_date:
            current_date = fields.date.context_today(self, cr, uid, context)

        currency = None
        product_pricelist = self.pool.get('product.pricelist')

        product_product = self.pool.get('product.product')
        product = product_product.browse(cr, uid, product_id, context)
        product_uom_po_id = product.uom_po_id.id
        uom_id = product_uom_po_id

        price_list_obj = product_pricelist.browse(cr, uid, [pricelist_id],
                                                                    context)[0]

        if currency_id:
            currency = self.pool.get('res.currency').browse(cr, uid,
                                                        currency_id, context)
#        else:
#            currency = self.pool.get('res.company').browse(cr, uid,
#                                            company_id, context).currency_id

        if price_list_obj.currency_id.id != currency.id:
            res['price_unit'] = price_unit * currency.rate
        else:
            res['price_unit'] = product_pricelist.price_get(cr, uid,
                                                            [pricelist_id],
                    product_id, quantity or 1.0, partner_id,
                        {'uom': uom_id, 'date': current_date})[pricelist_id]
        res['price_subtotal'] = res['price_unit'] * quantity

        return {'value': res}

    def product_id_change(self, cr, uid, ids, pricelist, product, qty=0,
            uom=False, qty_uos=0, uos=False, name='', partner_id=False,
            lang=False, update_tax=True, date_order=False, packaging=False,
            fiscal_position=False, flag=False, context=None):
        res = super(df_sale_order_line, self).product_id_change(cr, uid, ids,
                                pricelist, product, qty, uom, qty_uos, uos,
                                name, partner_id, lang, update_tax, date_order,
                                packaging, fiscal_position, flag,
                                context=context)
        if not product:
            return {'value': {'th_weight': 0, 'product_packaging': False,
                'product_uos_qty': qty}, 'domain': {'product_uom': [],
                   'product_uos': []}}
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

    def onchange_price(self, cr, uid, ids, price_unit, product_id,
                       context=None):
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        if not context:
            context = {}
            context.update({'lang': user.context_lang})
        res = {}
        if not product_id:
            return res
        product_product = self.pool.get('product.product')
        product = product_product.browse(cr, uid, product_id, context)
        if (product.standard_price) and (price_unit < product.standard_price):
            warning = {
                'title': _('Alert'),
                'message': _("The selling price %s for product %s must be greater than the cost price %s.") % (price_unit,product.name,product.standard_price)
                    }
            res['warning'] = warning
            res['price_unit'] = price_unit
        return res

    def _discount_ro(self, cr, uid, ids, field, *args):
        res = {}
        for id_ in ids:
            obj = self.browse(cr, uid, id_)
            res[id_] = obj.discount
        return res

    def _sale_order_partner(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        return context.get('line_partner_id', False)

    def _amount_line(self, cr, uid, ids, field_name, arg, context=None):
        tax_obj = self.pool.get('account.tax')
        cur_obj = self.pool.get('res.currency')
        res = {}
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        for line in self.browse(cr, uid, ids, context=context):
            if line.discount and line.surcharge_line:
                price = \
                    line.price_unit * (1 - (-(line.discount) or 0.0) / 100.0)
            else:
                price = line.price_unit * (1 - (line.discount or 0.0) / 100.0)
            taxes = tax_obj.compute_all(cr, uid, line.tax_id, price,
                                line.product_uom_qty,
                                line.order_id.partner_invoice_id.id,
                                line.product_id, line.order_id.partner_id)
            if not line.order_id.pricelist_id:
                res[line.id] = 0.0
            else:
                cur = line.order_id.pricelist_id.currency_id
                res[line.id] = cur_obj.round(cr, uid, cur,
                                             taxes['total']) if cur else 0.0
        return res

    def _check_discount(self, cr, uid, ids, context=None):
        for line in self.browse(cr, uid, ids):
            if line.discount_line and not line.discount:
                return False
            if line.surcharge_line and not line.discount:
                return False
            if line.discount and not \
                            (line.surcharge_line or line.discount_line):
                return False
        return True

    def _check_account_analytic(self, cr, uid, ids, context=None):
        for line in self.browse(cr, uid, ids):
            if not line.account_analytic_id and line.order_id.project_id:
                return False
        return True

    def _check_price_unit(self, cr, uid, ids, context=None):
        order_obj = self.browse(cr, uid, ids[0], context)
        if order_obj.price_unit < 999999999999.99:
            return True
        else:
            return False

    def _check_price_unit_cero(self, cr, uid, ids, context=None):
        order_obj = self.browse(cr, uid, ids[0], context)
        if order_obj.price_unit <= 0 and order_obj.state != 'draft':
            return False
        else:
            return True

    def _check_quantity(self, cr, uid, ids, context=None):
        order_obj = self.browse(cr, uid, ids[0], context)
        if order_obj.product_uom_qty < 9999999999999:
            return True
        else:
            return False

    def _check_quantity_cero(self, cr, uid, ids, context=None):
        order_obj = self.browse(cr, uid, ids[0], context)
        if order_obj.product_uom_qty > 0:
            return True
        else:
            return False

    _columns = {
        'price_unit':
            fields.float('Unit Price',
                         digits_compute=dp.get_precision('Sale Price'),
                         states={'draft': [('readonly', False)]}),
        'order_id':
            fields.many2one('sale.order', 'Order Reference', required=True,
                            ondelete='cascade', select=True, readonly=True,
                            states={'draft': [('readonly', False)]}),
        'line_partner_id':
            fields.many2one('res.partner', 'Customer', required=True,
                            domain=[('customer', '=', True)]),
        'price_subtotal':
            fields.function(_amount_line, string='Subtotal',
                            digits_compute=dp.get_precision('Sale Price')),
        'discount':
            fields.float('Percent (%)', digits=(16, 2), readonly=True,
                         states={'draft': [('readonly', False)]},
                     help="Value in percent (%) to discount or to surcharge."),
        'discount_ro':
            fields.function(_discount_ro, method=True, string='Percent (%)',
                            digits=(16, 2),
                    help="Value in percent (%) to discount or to surcharge."),
        'percent_line':
            fields.float('Percent (%)', digits=(16, 2), help="Value in percent to discount if the value is negative or to surcharge if the value is positive."),
        'discount_line':
            fields.boolean('Discount', readonly=True,
                           states={'draft': [('readonly', False)]},
           help="Check this checkbox if you want to apply a discount amount."),
        'surcharge_line':
            fields.boolean('Surcharge', readonly=True,
                           states={'draft': [('readonly', False)]},
          help="Check this checkbox if you want to apply a surcharge amount."),
        'checked_discount_line':
            fields.boolean('Check Discount Line', invisible=True),
        'document_type':
            fields.char('document type', size=64, store=False),
        'account_analytic_id':
            fields.many2one('account.analytic.account', 'Analytic Account'),
        'state':
            fields.selection([('cancel', 'Cancelled'),
                              ('cancel_my', 'Cancelled'),
                              ('draft', 'Draft'), ('confirmed', 'Confirmed'),
                              ('exception', 'Exception'), ('done', 'Done'),
                              ('done_my', 'Processed')], 'State',
                             required=True, readonly=True,
                help='* The \'Draft\' state is set when the related sales order in draft state. \
                    \n* The \'Confirmed\' state is set when the related sales order is confirmed. \
                    \n* The \'Exception\' state is set when the related sales order is set as exception. \
                    \n* The \'Done\' state is set when the sales order line has been picked. \
                    \n* The \'Cancelled\' state is set when a user cancel the sales order related.'),
    }

    _defaults = {
         'line_partner_id': lambda self, cr, uid, context: \
                context['line_partner_id'] if context and \
                            'line_partner_id' in context else None,
         'document_type': lambda self, cr, uid, context: \
                context['document_type'] if context and \
                            'document_type' in context else 'offer',
         'account_analytic_id': lambda self, cr, uid, context: \
                context['account_analytic_id'] if context and \
                            'account_analytic_id' in context else None,
    }
    _constraints = [
        (_check_account_analytic, 'If you specify an analytic account in the offer, you must specify an analytic account in the detail line.', ['discount']),
        (_check_price_unit, "Error! The price of the product in the line can not be a big number.", ['price_unit']),
        (_check_price_unit_cero, "Error! The price of the product in the line can not be zero or negative.", ['price_unit']),
        (_check_quantity, "Error! The quantity of product in the line can not be a big number.", ['product_uom_qty']),
        (_check_quantity_cero, "Error! The quantity of product in the line can not be zero or negative.", ['product_uom_qty']),
    ]

df_sale_order_line()


class df_sale_report(osv.osv):
    _inherit = 'sale.report'

    def __init__(self, pool, cr):
        t = tuple(['done_my', _('Processed Offer')])
        if t not in self._columns['state'].selection:
            self._columns['state'].selection.append(t)
        t = tuple(['cancel_my', _('Canceled Offer')])
        if t not in self._columns['state'].selection:
            self._columns['state'].selection.append(t)
        super(df_sale_report, self).__init__(pool, cr)

df_sale_report()


class sale_make_invoice(osv.osv_memory):
    _inherit = "sale.make.invoice"

    def view_init(self, cr, uid, fields_list, context=None):
        """
        This function checks for precondition before wizard executes
        @param fields: List of fields
        @return:
        """
        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})
        record_id = context and context.get('active_id', False)
        order = self.pool.get('sale.order').browse(cr, uid, record_id,
                                                   context=context)
        if order.state in ('draft', 'done_my', 'cancel_my'):
            raise osv.except_osv(_('Warning !'),
                             _('You can only create invoice from an order.'))
        return False

sale_make_invoice()


class res_partner(osv.osv):

    _inherit = 'res.partner'

    def unlink(self, cursor, user, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              res.partner node'.
        @return: Returns to delete node.
        '''
        parnter_line_id = self.pool.get('sale.order.line').search(cursor, user,
                                              [('line_partner_id', 'in', ids)])
        parnter_id = self.pool.get('sale.order').search(cursor, user,
                                            [('partner_id', 'in', ids)])

        if parnter_line_id:
            raise osv.except_osv(_('Invalid action !'),
                         _("You cannot delete a partner which is assigned to "
                           "sale offer line or sale order line."))
        if parnter_id:
            raise osv.except_osv(_('Invalid action !'),
                        _("You cannot delete a partner which is assigned to "
                          "sale offer or sale order."))

        return super(res_partner, self).unlink(cursor, user, ids,
                                               context=context)

res_partner()


class res_partner_address(osv.osv):

    _inherit = 'res.partner.address'

    def unlink(self, cursor, user, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              res.partner.address node'.
        @return: Returns to delete node.
        '''
        contact_id = self.pool.get('sale.order').search(cursor, user,
                                    [('partner_order_id', 'in', ids) or \
                                     ('partner_invoice_id', 'in', ids) or \
                                     ('partner_shipping_id', 'in', ids)])

        if contact_id:
            raise osv.except_osv(_('Invalid action !'),
                         _("You cannot delete a contact which is assigned to "
                           "sale offer or sale order."))

        return super(res_partner_address, self).unlink(cursor, user, ids,
                                                       context=context)
res_partner_address()


class comercial_user(osv.osv):
    _inherit = 'res.users'

    def unlink(self, cursor, user, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              res.users node'.
        @return: Returns to delete node.
        '''
        comercial_id = self.pool.get('sale.order').search(cursor, user,
                                                  [('user_id', 'in', ids)])

        if comercial_id:
            raise osv.except_osv(_('Invalid action !'),
                                 _("You cannot delete a commercial which "
                                   "is assigned to sale offer or sale order."))

        return super(comercial_user, self).unlink(cursor, user, ids,
                                                  context=context)
comercial_user()


class product_product(osv.osv):
    _inherit = 'product.product'

    def unlink(self, cursor, user, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              product.product node'.
        @return: Returns to delete node.
        '''
        product_id = self.pool.get('sale.order.line').search(cursor, user,
                                                 [('product_id', 'in', ids)])

        if product_id:
            raise osv.except_osv(_('Invalid action !'),
                         _("You cannot delete a product which is assigned to "
                           "sale offer line or sale order line."))

        return super(product_product, self).unlink(cursor, user, ids,
                                                   context=context)
product_product()


class account_tax(osv.osv):

    _inherit = 'account.tax'

    def unlink(self, cursor, user, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              account.tax node'.
        @return: Returns to delete node.
        '''
        tax_id = self.pool.get('sale.order.line').search(cursor, user,
                                                     [('tax_id', 'in', ids)])

        if tax_id:
            raise osv.except_osv(_('Invalid action !'),
                         _("You cannot delete a tax which is assigned to "
                           "sale offer line or sale order line."))

        return super(account_tax, self).unlink(cursor, user, ids,
                                               context=context)
account_tax()


class account_analytic_account(osv.osv):
    _inherit = 'account.analytic.account'
    _description = 'Analytic Account'

    def unlink(self, cursor, user, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              account.analytic.account node'.
        @return: Returns to delete node.
        '''
        analytic_line_id = self.pool.get('sale.order.line').search(cursor,
                                   user, [('account_analytic_id', 'in', ids)])
        analytic_id = self.pool.get('sale.order').search(cursor, user,
                                         [('project_id', 'in', ids)])

        if analytic_line_id:
            raise osv.except_osv(_('Invalid action !'),
                 _("You cannot delete a analytic account which is assigned to "
                   "sale offer line or sale order line."))
        if analytic_id:
            raise osv.except_osv(_('Invalid action !'),
                 _("You cannot delete a analytic account which is assigned to "
                   "sale offer or sale order."))

        return super(account_analytic_account, self).unlink(cursor, user, ids,
                                                            context=context)
account_analytic_account()


class product_pricelist(osv.osv):
    _inherit = 'product.pricelist'

    def unlink(self, cursor, user, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              product.pricelist node'.
        @return: Returns to delete node.
        '''
        pricelist_id = self.pool.get('sale.order').search(cursor, user,
                                              [('pricelist_id', 'in', ids)])

        if pricelist_id:
            raise osv.except_osv(_('Invalid action !'),
                     _("You cannot delete a price list which is assigned to "
                       "sale offer or sale order."))
        return super(product_pricelist, self).unlink(cursor, user, ids,
                                                     context=context)

    _defaults = {
        'type': lambda *a: 'sale',
    }

product_pricelist()


class product_packaging(osv.osv):
    _inherit = 'product.packaging'

    def unlink(self, cursor, user, ids, context=None):
        '''
        This function unlink: Redeploying the function 'unlink' to delete \
                              product.packaging node'.
        @return: Returns to delete node.
        '''
        pac_id = self.pool.get('sale.order.line').search(cursor, user,
                                         [('product_packaging', 'in', ids)])

        if pac_id:
            raise osv.except_osv(_('Invalid action !'),
                 _("You cannot delete a product packaging which is assigned to"
                   " sale offer line or sale order line."))

        return super(product_packaging, self).unlink(cursor, user, ids,
                                                     context=context)

product_packaging()
