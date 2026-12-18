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


from osv import fields, osv, orm
from tools.translate import _
import time
import netsvc
import warning
import decimal_precision as dp
from lxml import etree
import datetime

#----------------------------------------------------------------------------
#Clase Factura (extiende la factura de account)
#----------------------------------------------------------------------------
class df_stock_invoice(osv.osv):
    """
    Class intended to extends an invoice to include information about if it 
    has been processed with an stock document.
    
    Model Fields:
        - stock_processed:  Boolean function that returns if the invoice 
            has been processed by an stock document.
            Allowed return values: True or False.
            
        - document_type: Selection field, allowed values are invoice and lead.
        
        - invoice_line_ids: one2many('account.invoice.line') Reference to all 
            invoice lines of the invoice.
    
    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Invoice of OpenERP.

    Inherited model:
        - account.invoice

    Restrictions: None

    Related views: None
    
    Workflow: None
    """
    _name = "account.invoice"
    _inherit = 'account.invoice'
    _description = 'Invoice'

    def _stock_processed_calc(self, cr, uid, ids, name, arg, context):
        """
        Computes if invoices have being processed by stock pickings 

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the invoices to compute
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the values True or False in each case
        """
        invoices = self.pool.get('account.invoice').browse(cr, uid, ids)

        res = {}
        
        for invoice in invoices:
            res[invoice.id] = True
            for line in invoice.invoice_line_ids:
                if line.product_id.type == 'product':
                    if not line.stock_move_ids:
                        res[invoice.id] = False
                        break

                    found = False
                    for stock_move in line.stock_move_ids:
                        if context.has_key('picking_id'):
                            if stock_move.picking_id.id == context.get('picking_id',False):
                                continue
                        if stock_move.state != 'cancel':
                            found = True
                            break
                    if not found:
                        res[invoice.id] = False
                        break

        return res

    def _stock_processed_search(self, cr, uid, obj, name, args, context):
        """
        Searchs for all stock processed invoices  
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the model calling the function
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: list of tuples of ids of all stock processed invoices
        """
        invoice_ids = self.pool.get('account.invoice').search(cr, uid, [('id', '!=', 0)])
        invoices = self.pool.get('account.invoice').browse(cr, uid, invoice_ids)

        partial_used_invoices = []

        for invoice in invoices:
            for line in invoice.invoice_line_ids:
                if line.product_id.type == 'product':
                    if not line.stock_move_ids:
                        partial_used_invoices.append(invoice.id)
                        break

                    found = False
                    for stock_move in line.stock_move_ids:
                        if context.get('picking_id',False):
                            if stock_move.picking_id.id == context.get('picking_id',False):
                                continue
                        if stock_move.state != 'cancel':
                            found = True
                            break
                    if not found:
                        partial_used_invoices.append(invoice.id)
                        break

        if not partial_used_invoices:
            return [('id', '=', 0)]
        return [('id', 'in', [x for x in partial_used_invoices])]

    _columns = {
        'stock_processed': fields.function(_stock_processed_calc,
                         type='boolean',
                         method=True,
                         store=False,
                         multi=False,
                         arg=None,
                         fnct_inv=None,
                         fnct_inv_arg=None,
                         fnct_search=_stock_processed_search,
                         obj=None),
        'document_type': fields.selection([('invoice', 'Invoice'),
                                        ('lead', 'Lead')], 'Document Type'),
        'invoice_line_ids': fields.one2many('account.invoice.line',
                                            'invoice_id',
                                            'Products',
                                            readonly=False)
    }

    _defaults = {'document_type': 'invoice'}


df_stock_invoice()
#----------------------------------------------------------------------------


#----------------------------------------------------------------------------
#Clase Linea de Factura
#----------------------------------------------------------------------------
class df_stock_invoice_line(osv.osv):
    """
    Class intended to extends an invoice line to include information about if 
    it has been processed with an stock document.
    
    Model Fields:
        - processed:  Boolean function that returns if the invoice line
            has been processed by an stock move.
            Allowed return values: True or False.
            
        - 'stock_move_ids': one2many('stock.move') Reference to all 
            stock moves of the invoice line.
    
    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Invoice Line of OpenERP.

    Inherited model:
        - account.invoice.line

    Restrictions: None

    Related views: None
    
    Workflow: None
    """
    _name = "account.invoice.line"
    _inherit = 'account.invoice.line'
    _description = 'Invoice Line'

    def _processed_calc(self, cr, uid, ids, name, arg, context):
        """
        Computes if invoice lines have being processed by stock pickings 

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the invoice lines to compute
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the values True or False in each case
        """
        invoice_lines = self.pool.get('account.invoice.line').browse(cr, uid, ids)

        res = {}

        for line in invoice_lines:
            res[line.id] = True
            if line.product_id.type == 'product':
                if not line.stock_move_ids:
                    res[line.id] = False
                    continue

                found = False
                for stock_move in line.stock_move_ids:
                    #if stock_move.picking_id.id==context['picking_id']:
                    #    continue
                    if stock_move.state != 'cancel':
                        found = True
                        continue

                if not found:
                    res[line.id] = False

        return res

    _columns = {
        'processed':fields.function(_processed_calc,
                         type='boolean',
                         method=True,
                         store=False,
                         multi=False,
                         arg=None,
                         fnct_inv=None,
                         fnct_inv_arg=None,
                         fnct_search=None,
                         obj=None),
        'stock_move_ids': fields.one2many('stock.move', 'invoice_line_id',
                                          'Stock Move'),
    }


df_stock_invoice_line()
#----------------------------------------------------------------------------



#----------------------------------------------------------------------------
# Stock Picking
#----------------------------------------------------------------------------
class df_stock_picking(osv.osv):
    _name = "stock.picking"
    _inherit = "stock.picking"
    _description = "Inventory Move List"

    def _get_move_lines(self, cr, uid, ids, name, arg, context=None):
        """
        Returns all account move lines related with stock pickings

        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary with id of picking as key and list of all account move lines as value
        """
        res = {}
        for picking in self.browse(cr, uid, ids, context=context):
            id = picking.id
            res[id] = []
            if not picking.account_move_id:
                continue
            data_lines = [x.id for x in picking.account_move_id.line_id]
            res[id] = data_lines
        return res

    def round(self, number, digits=0):
        """
        Auxiliary function to round numbers

        @param number: number to round
        @type number: float or integer
        @param digits: precision of round operation
        @type digits: integer
        @return: number rounded with the given precision
        """
        x = pow(10, digits)
        return round(number * x) / x

    def default_get(self, cr, uid, fields, context=None):
        """
        Computes the default values for stock picking
        @param cr: database cursor
        @param uid: current user id
        @param fields: name of the field to get the default value
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary with field names as keys and default values as values
        """
        move_type_obj = self.pool.get('df.stock.move.type')
        move_type_ids = move_type_obj.search(cr, uid, [('id', '>', '0')])
        move_type = move_type_obj.browse(cr, uid, move_type_ids)

        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        company = user.company_id.stock_opening_done

        res = super(df_stock_picking, self).default_get(cr,
                                                        uid, fields, context=context)
        result = []
        for x in move_type:
            if company == True:
                if x.initial_load != True and x.automatic_process != True:
                    result.append(x.id)
            else:
                if x.initial_load == True:
                    result.append(x.id)

        res['move_type_domain'] = str(result)
        return res

    def _total_quantity_calc(self, cr, uid, ids, name, arg, context):
        """
        Calculates the total quantity of products of stock pickings based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total quantity in each case
        """
        res = {}
        pickings = self.pool.get('stock.picking') \
            .browse(cr, uid, ids)
        for picking in pickings:
            qty = 0
            line_ids = self.pool.get('stock.move').search(
                cr, uid, [('picking_id', '=', picking.id)])
            lines = self.pool.get('stock.move').browse(
                cr, uid, line_ids)
            for line in lines:
                qty += line.product_qty

            res[picking.id] = float(qty)
        return res
    
    def _move_type_domain_calc(self, cr, uid, ids, name, arg, context):
        """
        Calculates the move type domain field of stock pickings

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of stock move type domain in each case
        """
        res = {}
        move_type_obj = self.pool.get('df.stock.move.type')
        move_type_ids = move_type_obj.search(cr, uid, [('id', '>', '0')])
        move_type = move_type_obj.browse(cr, uid, move_type_ids)
        result = []
        pickings = self.pool.get('stock.picking').browse(cr, uid, ids)
        for picking in pickings:
            for x in move_type:
                if picking.company_id.stock_opening_done:
                    if not x.initial_load and not x.automatic_process:
                        result.append(x.id)
                elif x.initial_load:
                    result.append(x.id)

            res[picking.id] = str(result)
        
        return res
    
    def can_change_quantities_calc(self, cr, uid, ids, name, arg, context):
        """
        Calculates if stock pickings can change their quantities
        @deprecated: This function will return always False, it is available for compatibility issues
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value True of False in each case
        """
        res = {}
        pickings = self.pool.get('stock.picking').browse(cr, uid, ids)
        for picking in pickings:
            res[picking.id] = False
        
        return res

    def _total_amount_calc(self, cr, uid, ids, name, arg, context):
        """
        Calculates the total amount of products of stock pickings based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total amount in each case
        """
        res = {}
        pickings = self.pool.get('stock.picking') \
            .browse(cr, uid, ids)
        for picking in pickings:
            amount = 0
            line_ids = self.pool.get('stock.move').search(
                cr, uid, [('picking_id', '=', picking.id)])
            lines = self.pool.get('stock.move').browse(
                cr, uid, line_ids)
            for line in lines:
                amount += line.amount

            res[picking.id] = float(amount)
        return res


    def _total_existence_calc(self, cr, uid, ids, name, arg, context):
        """
        Calculates the total existence of products of stock pickings based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total existence in each case
        """
        res = {}
        pickings = self.pool.get('stock.picking') \
            .browse(cr, uid, ids)
        for picking in pickings:
            existence = 0
            line_ids = self.pool.get('stock.move').search(
                cr, uid, [('picking_id', '=', picking.id)])
            lines = self.pool.get('stock.move').browse(
                cr, uid, line_ids)
            for line in lines:
                if line.existence:
                    existence += line.existence

            res[picking.id] = float(existence)
        return res

    def _total_price_unit_calc(self, cr, uid, ids, name, arg, context):
        """
        Calculates the total unit price of products of stock pickings based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total unit price in each case
        """
        res = {}
        pickings = self.pool.get('stock.picking') \
            .browse(cr, uid, ids)
        for picking in pickings:
            qty = 0
            line_ids = self.pool.get('stock.move').search(
                cr, uid, [('picking_id', '=', picking.id)])
            lines = self.pool.get('stock.move').browse(
                cr, uid, line_ids)
            for line in lines:
                qty += line.price_unit

            res[picking.id] = float(qty)
        return res

    def _detail_readonly_calc(self, cr, uid, ids, name, arg, context):
        """
        Calculates if stock moves related to stock pickings are read only

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value True or False in each case
        """
        res = {}
        pickings = self.browse(cr, uid, ids)
        for picking in pickings:
            if picking.move_type_id and picking.warehouse_id:
                res[picking.id] = False
            
            if picking.invoice_config == 'requires_invoice_closed':
                res[picking.id] = True
        
        return res

    def _zero_quantity_calc(self, cr, uid, ids, name, arg, context):
        """
        Calculates if stock moves related to stock pickings are 'zero_quantity' based on their move type

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value True or False in each case
        """
        res = {}
        pickings = self.browse(cr, uid, ids)
        for picking in pickings:
            res[picking.id] = picking.move_type_id.zero_quantity

        return res

    def _auto_price_calc(self, cr, uid, ids, name, arg, context):
        """
        Calculates if stock moves related to stock pickings are 'auto_price' based on their move type

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value True or False in each case
        """
        res = {}
        pickings = self.browse(cr, uid, ids)
        for picking in pickings:
            res[picking.id] = picking.move_type_id.auto_price

        return res

    def name_get(self, cr, uid, ids, context=None):
        """Returns the preferred display value (text representation) for the records with the
           given ``ids``. By default this will be the value of the ``name`` column, unless
           the model implements a custom behavior.
           Can sometimes be seen as the inverse function of :meth:`~.name_search`, but it is not
           guaranteed to be.

           @rtype: list(tuple)
           @return: list of pairs ``(id,text_repr)`` for all records with the given ``ids``.
        """
        res = []
        for picking in self.browse(cr, uid, ids, context=context):
            if picking.type=='in':
                res.append((picking.id,(picking.name and picking.name or picking.move_type_id.name+': '+picking.location_id.name+' --> '+picking.warehouse_id.name+' ('+_(picking.state=='cancel' and 'canceled' or picking.state)+')')))
            else:
                res.append((picking.id,(picking.name and picking.name or picking.move_type_id.name+': '+picking.warehouse_id.name+' --> '+picking.location_dest_id.name+' ('+_(picking.state=='cancel' and 'canceled' or picking.state)+')')))
        return res
    
    _columns = {
        'name': fields.char('Reference', size=64, readonly=True, select=True),
        'origin': fields.char('Origin', size=64, help="Reference of the document that produced this picking.",
                              select=True),
        'backorder_id': fields.many2one('stock.picking', 'Back Order of',
                                        help="If this picking was split this field links to the picking that contains the other part that has been processed already.",
                                        select=True),
        'type': fields.selection([('out', 'Output'), ('in', 'Input'), ('internal', 'Internal')],
                                 'Type', required=True, select=True,
                                 help="Type specify, products coming in or going out."),
        'note': fields.text('Notes'),
        'stock_journal_id': fields.many2one('stock.journal', 'Stock Journal', select=True),
        'location_id': fields.many2one('stock.location', 'Origin Location', select=True),
        'location_dest_id': fields.many2one('stock.location', 'Destination Location', select=True),
        'move_type': fields.selection([('direct', 'Partial Delivery'), ('one', 'All at once')], 'Delivery Method',
                                      required=True,
                                      help="It specifies goods to be delivered all at once or by direct delivery"),
        #'period_id': fields.many2one('account.period', 'Period', required=True, select=True),
        'can_change_quantities':fields.function(can_change_quantities_calc,
                        type='boolean',
                        string="Can change quantities",
                        method=True,
                        store=False,
                        multi=False,
                        arg=None,
                        fnct_inv=None,
                        fnct_inv_arg=None,
                        fnct_search=None,
                        obj=None),
        'state': fields.selection([
                                      ('auto', 'Auto'),
                                      ('draft', 'Draft'),
                                      ('waiting', 'Waiting'),
                                      ('ready', 'Ready'),
                                      ('confirmed', 'Waiting Availability'),
                                      ('assigned', 'Ready to Process'),
                                      ('done', 'Done'),
                                      ('cancel', 'Canceled')
                                  ], 'State', readonly=True, select=True),
        'date': fields.datetime('Emission Date',
                                select=True, required=True),
        'move_type_domain':fields.function(_move_type_domain_calc,
                        type='char',
                        string="Condition",
                        method=True,
                        store=False,
                        multi=False,
                        arg=None,
                        fnct_inv=None,
                        fnct_inv_arg=None,
                        fnct_search=None,
                        obj=None),
        'move_type_id': fields.many2one('df.stock.move.type',
                                        'Move type',
                                        required=True,
                                        ondelete="restrict",
                                        domain="['id', 'in', _get_move_type]"),
        'warehouse_id': fields.many2one('stock.warehouse',
                                        'Warehouse',
                                        required=True,
                                        ondelete="restrict",
                                        readonly=True,
                                        states={'draft': [('readonly', False)]}),
        'invoice_id': fields.many2one('account.invoice',
                                      'Backing Document',
                                      domain="[('state','=','Unused')]",
                                      required=False,
                                      ondelete="restrict",
                                      readonly=True,
                                      states=
                                      {
                                          'draft': [('readonly', False)]
                                      }),
        'partner_id': fields.many2one('res.partner', 'Partner', ondelete="restrict"),
        'address_id': fields.many2one('res.partner.address', 'Address', ondelete="restrict"),
        'invoice_line_ids': fields.related('invoice_id',
                                           'invoice_line_ids',
                                           type='one2many',
                                           relation='account.invoice.line',
                                           string='Backing Document Lines',
                                           readonly=True,
                                           states=
                                           {
                                               'draft': [('readonly', False)]
                                           }),
        'move_lines': fields.one2many('stock.move',
                                      'picking_id',
                                      'Stock Moves'),
        'external_receiver_name': fields.char('External Receiver Name',
                                              size=256,
                                              required=False,
                                              readonly=False),
        'external_receiver_idnumber': fields.char('External Receiver Id Number',
                                                  size=11,
                                                  required=False,
                                                  readonly=False),
        'deliverer_id': fields.many2one('hr.employee',
                                        "Delivered By",
                                        required=False,
                                        ondelete="restrict",
                                        readonly=False),
        'receiver_id': fields.many2one('hr.employee',
                                       "Received By",
                                       required=False,
                                       ondelete="restrict",
                                       readonly=False),
        'warehouse_chief_id': fields.related('warehouse_id',
                                             'employee_id',
                                             type='many2one',
                                             relation="hr.employee",
                                             string="Warehouse Chief",
                                             store=True,
                                             select=True,
                                             readonly=True),
        'transporter_company_id': fields.many2one('res.company',
                                                  'Company',
                                                  required=False,
                                                  select=1,
                                                  readonly=False,
                                                  states=
                                                  {
                                                      'done': [('readonly', True)],
                                                      'cancel': [('readonly', True)]
                                                  }),
        'transporter_name': fields.char('Name',
                                        size=256,
                                        required=False,
                                        readonly=False,
                                        states=
                                        {
                                            'done': [('readonly', True)],
                                            'cancel': [('readonly', True)]
                                        }),
        'transporter_idnumber': fields.char('Id Number',
                                            size=11,
                                            required=False,
                                            readonly=False,
                                            states=
                                            {
                                                'done': [('readonly', True)],
                                                'cancel': [('readonly', True)]
                                            }),
        'transporter_vehicle': fields.char('Vehicle',
                                           size=7,
                                           required=False,
                                           readonly=False,
                                           states=
                                           {
                                               'done': [('readonly', True)],
                                               'cancel': [('readonly', True)]
                                           }),
        'transporter_railroad_locker': fields.char('Railroad Locker',
                                                   size=12,
                                                   required=False,
                                                   readonly=False,
                                                   states=
                                                   {
                                                       'done': [('readonly', True)],
                                                       'cancel': [('readonly', True)]
                                                   }),
        'transporter_aerial_guide': fields.char('Aerial Guide',
                                                size=12,
                                                required=False,
                                                readonly=False,
                                                states=
                                                {
                                                    'done': [('readonly', True)],
                                                    'cancel': [('readonly', True)]
                                                }),
        'total_quantity': fields.function(
            _total_quantity_calc,
            type='float',
            method=True,
            store=False,
            multi=False,
            arg=None,
            fnct_inv=None,
            fnct_inv_arg=None,
            fnct_search=None,
            obj=None),
        'total_amount': fields.function(
            _total_amount_calc,
            type='float',
            method=True,
            store=False,
            multi=False,
            arg=None,
            fnct_inv=None,
            fnct_inv_arg=None,
            fnct_search=None,
            obj=None),
        'total_existence': fields.function(
            _total_existence_calc,
            type='float',
            method=True,
            store=False,
            multi=False,
            arg=None,
            fnct_inv=None,
            fnct_inv_arg=None,
            fnct_search=None,
            obj=None),
        'total_price_unit': fields.function(
            _total_price_unit_calc,
            type='float',
            method=True,
            store=False,
            multi=False,
            arg=None,
            fnct_inv=None,
            fnct_inv_arg=None,
            fnct_search=None,
            obj=None),
        'remote_cost_center_id': fields.many2one('account.analytic.account',
                                                 'Remote Cost Center',
                                                 required=False,
                                                 select=1,
                                                 readonly=False),
        'remote_company_id': fields.many2one('res.company',
                                             'Remote Company',
                                             required=False,
                                             ondelete="restrict",
                                             readonly=False,
                                             states={'draft':
                                                         [('readonly', False)]}),
        'remote_warehouse_id': fields.many2one('stock.warehouse',
                                               'Remote Warehouse',
                                               required=False,
                                               ondelete="restrict",
                                               readonly=False,
                                               states={'draft':
                                                           [('readonly', False)]}
        ),
        'detail_readonly': fields.function(
            _detail_readonly_calc,
            type='boolean',
            method=True,
            store=False,
            multi=False,
            arg=None,
            fnct_inv=None,
            fnct_inv_arg=None,
            fnct_search=None,
            obj=None),
        'zero_quantity': fields.function(
            _zero_quantity_calc,
            type='boolean',
            method=True,
            store=False,
            multi=False,
            arg=None,
            fnct_inv=None,
            fnct_inv_arg=None,
            fnct_search=None,
            obj=None),
        'auto_price': fields.function(
            _auto_price_calc,
            type='boolean',
            method=True,
            store=False,
            multi=False,
            arg=None,
            fnct_inv=None,
            fnct_inv_arg=None,
            fnct_search=None,
            obj=None),
        'invoice_config': fields.selection(
                                        [
                                            ('creates_manual_invoice', 'Creates invoice manually after confirmation time'),
                                              ('creates_auto_invoice', 'Creates invoice automatically on confirmation time'),
                                              ('requires_invoice_closed', 'Requires an invoice to automatically create non editable move lines'),
                                              ('requires_invoice_open', 'Requires an invoice to automatically create editable move lines'),
                                              ('not_invoice', 'Invoicing not allowed'),
                                          ],
                                          'Invoice Configuration', required=True, select=True),
        'requires_remote_cost_center': fields.boolean(
            'Requires Remote Cost Center'),
        'requires_remote_company': fields.boolean(
            'Requires Remote Company'),
        'requires_remote_warehouse': fields.boolean(
            'Requires Remote Warehouse'),
        'requires_deliverer': fields.boolean(
            'Requires Deliverer'),
        'requires_receiver': fields.boolean(
            'Requires Internal Receiver'),
        'requires_transporter': fields.boolean(
            'Requires Transporter'),
        'requires_external_receiver': fields.boolean(
            'Requires External Receiver'),
        'location_config': fields.selection([('fixed', 'Fixed'),
                                             ('children', 'Children'),
                                             ('open', 'Open')],
                                            'Location Config'),
        'trace_char': fields.char('Trace char', size=100),
        'ban_workflow': fields.boolean(''),
        'all_move_lines': fields.function(_get_move_lines, type='many2many', relation='account.move.line',
                                          string='Entry Lines'),
        'account_move_id': fields.many2one('account.move',
                                           'Account Move',
                                           required=False,
                                           select=1,
                                           readonly=False),
        'initial_load': fields.boolean('Initial Load'),
    }

    def _get_user_datetime(self, cr, uid, context=None):
        """
        Returns current time for user
        
        @param cr: database cursor
        @param uid: current user id
        @param id: ids of the stock pickings
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: formatted time
        @rtype: str
        """
        t = time.strftime('%Y-%m-%d %H:%M:%S')
        return t

    _defaults = {
        'name': lambda self, cr, uid, context: None,
        'state': 'draft',
        'move_type': 'direct',
        'type': False,
        'move_type_domain': '[]',
        'date': _get_user_datetime,
        'company_id': lambda self, cr, uid, c: self.pool.get('res.company'). \
            _company_default_get(cr, uid, 'stock.picking', context=c),
        'location_config': 'open',
        'invoice_config': 'not_invoice',
        'requires_remote_cost_center': False,
        'requires_remote_company': False,
        'requires_remote_warehouse': False,
        'requires_deliverer': False,
        'requires_receiver': False,
        'requires_transporter': False,
        'requires_external_receiver': False,
        'detail_readonly': True,
        'zero_quantity': False,
        'auto_price': False,
        'ban_workflow': True,
        'initial_load': False,
    }
    
    def change_quantities(self,cr,uid,ids,context=None):
        """
        Returns validation wizard if needed 
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary of view info 
        @rtype: dictionary
        """
        #retornar el wizard de validacion de cantidades si es necesario
        pickings=self.browse(cr,uid,ids)
        for picking in pickings:
            if picking.can_change_quantities:
                data_obj = self.pool.get('ir.model.data')
                id2 = data_obj._get_id(cr, uid, 'df_stock', 'view_df_stock_picking_change_quantities_form')
                if id2:
                    id2 = data_obj.browse(cr, uid, id2, context=context).res_id
                return {
                        'view_type': 'form',
                        'view_mode': 'form',
                        'res_model': 'df.stock.picking.change.quantities',
                        'views': [(id2, 'form')],
                        'type': 'ir.actions.act_window',
                        'target': 'new',
                        'context': {'active_id': picking.id}
                   }
                
    _order = 'date asc'

    def _check_location_move_type(self, cr, uid, ids, context=None):
        """
        Checks if location is valid for selected move type
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: True if valid or False if not valid 
        @rtype: boolean
        
        """
        for picking in self.browse(cr, uid, ids):
            if picking.move_type_id.type == 'in':
                if picking.move_type_id.location_config == 'fixed':
                    if picking.location_id:
                        if picking.move_type_id.location_id.id != picking.location_id.id:
                            return False
                if picking.move_type_id.location_config == 'children':
                    if picking.location_id:
                        if picking.location_id.id not in picking.move_type_id.location_id._get_sublocations():
                            return False

            if picking.move_type_id.type == 'out':
                if picking.move_type_id.location_config == 'fixed':
                    if picking.location_dest_id:
                        if picking.move_type_id.location_id.id != picking.location_dest_id.id:
                            return False
                if picking.move_type_id.location_config == 'children':
                    if picking.location_dest_id:
                        if picking.location_dest_id.id not in picking.move_type_id.location_id._get_sublocations():
                            return False

        return True

    _constraints = [
        (_check_location_move_type, 'This location can not be selected with this move type!',
         ['location_id', 'location_dest_id', 'move_type_id'])
    ]

    def copy(self, cr, uid, id, default=None, context=None):
        """
        Duplicate record with given id updating it with default values

        @param cr: database cursor
        @param uid: current user id
        @param id: id of the record to copy
        @param default: dictionary of field values to override in the original values of the copied record, e.g: ``{'field_name': overriden_value, ...}``
        @type default: dictionary
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: id of the newly created record

        """
        if default is None:
            default = {}
        default = default.copy()
        picking_obj = self.browse(cr, uid, id, context=context)
        move_obj = self.pool.get('stock.move')
        #if picking_obj.invoice_state == 'invoiced':
        #    default['invoice_state'] = '2binvoiced'
        res = super(df_stock_picking, self).copy(cr, uid, id, default, context)
        if res:
            picking_obj = self.browse(cr, uid, res, context=context)
            for move in picking_obj.move_lines:
                move_obj.write(cr, uid, [move.id],
                               {'tracking_id': False, 'prodlot_id': False, 'move_history_ids2': [(6, 0, [])],
                                'move_history_ids': [(6, 0, [])]})
        return res

    def validate_fields(self, cr, uid, ids, context=None):
        """
        Updates hidden fields of picking according to it move type
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: True 
        @rtype: boolean
        """
        #Valida todos los campos
        pickings = self.pool.get('stock.picking').browse(cr, uid, ids, context)
        for picking in pickings:
            move_type = picking.move_type_id
            vals = {}
            if not move_type.requires_receiver:
                vals.update({'receiver_id': False,
                             'requires_receiver': False})
            if not move_type.requires_deliverer:
                vals.update({'deliverer_id': False,
                             'requires_deliverer': False})
            if not move_type.requires_external_receiver:
                vals.update({'external_receiver_name': False,
                             'external_receiver_idnumber': False,
                             'requires_external_receiver': False})
            self.pool.get('stock.picking').write(cr, uid, [picking.id], vals)
        return True

    def onchange_company(self, cr, uid, ids, company_id, move_type_id=False, warehouse_id=False):
        """
        Triggers when company has changed. It calls onchange_warehouse who 
        really do the heavy processing
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings        
        @param company_id: id of the new selected company
        @type company_id: integer
        @param move_type_id: id of the move_type
        @type move_type_id: integer
        @param warehouse_id: id of the warehouse
        @type warehouse_id: integer
        @return: Dictionary of changed values
        @rtype: dictionary
        """
        if warehouse_id:
            warehouse = self.pool.get('stock.warehouse').browse(
                cr, uid, warehouse_id)
            if warehouse.company_id.id != company_id:
                warehouse_id = 0
                
        return self.onchange_warehouse(cr, uid, ids, move_type_id, warehouse_id,company_id)

    def onchange_warehouse(self, cr, uid, ids, move_type_id=False, warehouse_id=False,company_id=False):
        """
        Triggers when warehouse has changed. It updates some fields of the 
        picking to respond that change.
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param move_type_id: id of the move_type
        @type move_type_id: integer
        @param warehouse_id: id of the new selected warehouse
        @type warehouse_id: integer
        @param company_id: id of the company
        @type company_id: integer
        @return: Dictionary of changed values
        @rtype: dictionary
        """
        result = []
        locations_origin = []
        company=self.pool.get('res.company').browse(cr,uid,company_id)
        move_type_obj = self.pool.get('df.stock.move.type')
        move_type_ids = move_type_obj.search(cr, uid, [('id', '>', '0')])
        move_type = move_type_obj.browse(cr, uid, move_type_ids)
        location_obj = self.pool.get('stock.location')
        
        for x in move_type:
            if company.stock_opening_done:
                if not x.initial_load and not x.automatic_process:
                    result.append(x.id)
            elif x.initial_load:
                result.append(x.id)
        
        if move_type_id:
            if move_type_id not in result:
                move_type_id=False
                




        res = {'value': {
                'move_type_domain': str(result),
                'warehouse_id': warehouse_id,
                'move_type_id': move_type_id,
                'detail_readonly': True,
                'warehouse_chief_id': False,
                'move_lines': [],
                'invoice_id': False,
                'parner_id': False,
                'address_id': False,
                'remote_warehouse_id':False,
            }}

        #employee and read only calc
        if warehouse_id:
            warehouse = self.pool.get('stock.warehouse') \
                .browse(cr, uid, warehouse_id)
            
            if warehouse.employee_id:
                res['value'].update({'warehouse_chief_id':warehouse.employee_id.id})


            if warehouse.lot_stock_id:
                    locations = location_obj.search(cr, uid, ['|', ('location_id', 'child_of',
                                                           [warehouse.lot_stock_id.id]),
                                                           ('id', '=', warehouse.lot_stock_id.id),
                                                           ('usage', '!=', 'view'),

                                                     ],)
                    locations_obj = location_obj.browse(cr, uid, locations)
                    for loc in locations_obj:
                        locations_origin.append(loc.name)

                    if move_type_id:
                        move_type = self.pool.get('df.stock.move.type') \
                                .browse(cr, uid, move_type_id)
                        if move_type.type == 'in':
                            res['domain'] = {'location_dest_id': ['|', ('location_id', 'child_of',
                                                       [warehouse.lot_stock_id.id]),
                                                       ('id', '=', warehouse.lot_stock_id.id),
                                                       ('usage', '!=', 'view'),],
                                }
                        else:
                            res['domain'] = {'location_id': ['|', ('location_id', 'child_of',
                                                       [warehouse.lot_stock_id.id]),
                                                       ('id', '=', warehouse.lot_stock_id.id),
                                                       ('usage', '!=', 'view'),],
                                }


        
        if move_type_id:
            move_type = self.pool.get('df.stock.move.type') \
                .browse(cr, uid, move_type_id)

            if move_type_id and warehouse_id:
                res['value'].update({'detail_readonly':False})
            
            if move_type.invoice_config=='requires_invoice_closed':
                res['value'].update({'detail_readonly':True})


        return res

    def onchange_move_type(self, cr, uid, ids, warehouse_id, move_type_id):
        """
        Triggers when move type has changed. It updates some fields of the 
        picking to respond that change.
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param warehouse_id: id of the new selected warehouse
        @type warehouse_id: integer
        @param move_type_id: id of the move_type
        @type move_type_id: integer
        @return: Dictionary of changed values
        @rtype: dictionary
        """
        if move_type_id:
            move_type = self.pool.get('df.stock.move.type').browse(
            cr, uid, move_type_id)
            
            user = self.pool.get('res.users').browse(cr, uid, uid, context=None)
            company_stock_opening_done = user.company_id.stock_opening_done
            read_only=True
            
            if move_type_id and warehouse_id:
                read_only=False
            
            if move_type.invoice_config=='requires_invoice_closed':
                read_only=True

            ret = {'value': {
                'detail_readonly': read_only,
                'zero_quantity': move_type.zero_quantity,
                'auto_price': move_type.auto_price,
                'type':move_type.type,
                'location_id': False,
                'location_dest_id': False,
                'requires_transporter': move_type.requires_transporter,
                'location_config': move_type.location_config,
                'invoice_config': move_type.invoice_config,
                'moves_lines': [],
                'invoice_id': False,
                'parner_id': False,
                'address_id': False,
                'requires_remote_cost_center': move_type.requires_remote_cost_center,
                'requires_remote_warehouse': move_type.requires_remote_warehouse,
                'requires_remote_company': move_type.requires_remote_company,
                'requires_deliverer': move_type.requires_deliverer,
                'requires_receiver': move_type.requires_receiver,
                'requires_transporter': move_type.requires_transporter,
                'requires_external_receiver': move_type.requires_external_receiver,
                'initial_load': False,
            }
            }
            if not move_type.requires_remote_warehouse:
                ret['value'].update({'remote_warehouse_id': False})
            if not move_type.requires_receiver:
                ret['value'].update({'receiver_id': False})
            if not move_type.requires_deliverer:
                ret['value'].update({'deliverer_id': False})
            if not move_type.requires_external_receiver:
                ret['value'].update({'external_receiver_name': False,
                                     'external_receiver_idnumber': False})

            if move_type.location_config == 'children' and move_type.type == 'in':
                ret['domain'] = {'location_id': ['|', ('location_id', 'child_of',
                                                       [move_type.location_id.id]),
                                                       ('id', '=', move_type.location_id.id),
                                                       ('usage', '!=', 'view'),
                                                       (("active","=",1),('remote_company_id', '!=', None))[move_type.requires_remote_company],
                                                       (("active","=",1),('analytic_account_id', '!=', None))[move_type.requires_remote_cost_center],
                                                 ],
                                }
            elif move_type.location_config == 'children' and move_type.type == 'out':
                ret['domain'] = {'location_dest_id': ['|', ('location_id', 'child_of',
                                                      [move_type.location_id.id]),
                                                      ('id', '=', move_type.location_id.id),
                                                      ('usage', '!=', 'view'),
                                                      (("active","=",1),('remote_company_id', '!=', None))[move_type.requires_remote_company],
                                                      (("active","=",1),('analytic_account_id', '!=', None))[move_type.requires_remote_cost_center],
                                                      ]}


            elif move_type.location_config == 'open' and move_type.type == 'in':
                ret['domain'] = {'location_id': [
                                                ('usage', '!=', 'view'),
                                                (("active","=",1),('remote_company_id', '!=', None))[move_type.requires_remote_company],
                                                (("active","=",1),('analytic_account_id', '!=', None))[move_type.requires_remote_cost_center],
                                                ],
                                 }

            elif move_type.location_config == 'open' and move_type.type == 'out':
                ret['domain'] = {'location_dest_id': [
                                                    ('usage', '!=', 'view'),
                                                    (("active","=",1),('remote_company_id', '!=', None))[move_type.requires_remote_company],
                                                    (("active","=",1),('analytic_account_id', '!=', None))[move_type.requires_remote_cost_center],
                                                    ]}



            elif move_type.location_config == 'fixed' and move_type.type == 'in':
                ret['domain'] = {'location_id':[
                                         ('id', '=', move_type.location_id.id),
                                         ('usage', '!=', 'view'),
                                         (("active","=",1),('remote_company_id', '!=', None))[move_type.requires_remote_company],
                                         (("active","=",1),('analytic_account_id', '!=', None))[move_type.requires_remote_cost_center]
                                        ],
                                 }

            elif move_type.location_config == 'fixed' and move_type.type == 'out':
                ret['domain'] = {'location_dest_id':[
                                         ('id', '=', move_type.location_id.id),
                                         (("active","=",1),('remote_company_id', '!=', None))[move_type.requires_remote_company],
                                         (("active","=",1),('analytic_account_id', '!=', None))[move_type.requires_remote_cost_center],
                                     ]}

            if move_type.type == 'out':
                ret['domain'].update({'invoice_id':[('type','=','out_invoice'),('state','!=','draft'),('processed','=',False)]})
                ret['domain'].update({'partner_id':[('customer','=',True)]})
            if move_type.type == 'in':
                ret['domain'].update({'invoice_id':[('type','=','in_invoice'),('state','!=','draft'),('processed','=',False)]})
                ret['domain'].update({'partner_id':[('supplier','=',True)]})
                
            if not company_stock_opening_done:
                ret['value'].update({'initial_load': True})
            return ret

        return {
                'value': 
                        {
                            'detail_readonly': True,
                            'type':False,
                            'zero_quantity': False,
                            'auto_price': False,
                            'location_id': False,
                            'location_dest_id': False,
                            'location_config': 'open',
                            'invoice_config': 'not_invoice',
                            'moves_lines': [],
                            'invoice_id': False,
                            'parner_id': False,
                            'address_id': False,
                            'receiver_id': False,
                            'deliverer_id': False,
                            'remote_warehouse_id': False,
                            'external_receiver_name': False,
                            'external_receiver_idnumber': False,
                            'requires_remote_cost_center': False,
                            'requires_remote_warehouse': False,
                            'requires_remote_company': False,
                            'requires_deliverer': False,
                            'requires_receiver': False,
                            'requires_transporter': False,
                            'requires_external_receiver': False,
                        },
                'domain':
                        {
                            'location_id': [('usage', '!=', 'view')],'location_dest_id': [('usage', '!=', 'view')]
                        }
            }

    def onchange_destination_location(self, cr, uid, ids, warehouse_id, invoice_id,
                              move_type_id, location_id, location_dest_id, company_id):
        """
        Triggers when destination location has changed. If the new destination 
        location is valid it calls onchange_invoice who actually do the heavy 
        processing
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param warehouse_id: id of the warehouse
        @type warehouse_id: integer
        @param invoice_id: id of the invoice
        @type invoice_id: integer
        @param move_type_id: id of the move_type
        @type move_type_id: integer
        @param location_id: id of the location
        @type location_id: integer
        @param location_dest_id: id of the new destination location
        @type location_id: integer
        @param company_id: id of the company
        @type company_id: integer
        @return: Dictionary of changed values
        @rtype: dictionary
        """
        if location_dest_id:
            return self.onchange_invoice(cr, uid, ids, warehouse_id, invoice_id,
                                         move_type_id, location_id, location_dest_id, company_id)
        return {}

    def onchange_origin_location(self, cr, uid, ids, warehouse_id, invoice_id,
                             move_type_id, location_id, location_dest_id, company_id):
        """
        Triggers when location has changed. If the new location is valid 
        it calls onchange_invoice who actually do the heavy 
        processing
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param warehouse_id: id of the warehouse
        @type warehouse_id: integer
        @param invoice_id: id of the invoice
        @type invoice_id: integer
        @param move_type_id: id of the move_type
        @type move_type_id: integer
        @param location_id: id of the new location
        @type location_id: integer
        @param location_dest_id: id of the destination location
        @type location_id: integer
        @param company_id: id of the company
        @type company_id: integer
        @return: Dictionary of changed values
        @rtype: dictionary
        """
        if location_id:
            return self.onchange_invoice(cr, uid, ids, warehouse_id, invoice_id,
                                         move_type_id, location_id, location_dest_id, company_id)
        return {}

    def onchange_invoice(self, cr, uid, ids, warehouse_id, invoice_id,
                             move_type_id, location_id,location_dest_id,company_id):
        """
        Triggers when invoice has changed. It updates some fields to respond 
        to this change.
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param warehouse_id: id of the warehouse
        @type warehouse_id: integer
        @param invoice_id: id of the invoice
        @type invoice_id: integer
        @param move_type_id: id of the move_type
        @type move_type_id: integer
        @param location_id: id of the new location
        @type location_id: integer
        @param location_dest_id: id of the destination location
        @type location_id: integer
        @param company_id: id of the company
        @type company_id: integer
        @return: Dictionary of changed values
        @rtype: dictionary
        """
        if ids:
            picking_id = ids[0]
        else:
            picking_id = 0

        move_type = self.pool.get('df.stock.move.type').browse(
            cr, uid, move_type_id)
        
        location = self.pool.get('stock.location').browse(cr, uid, location_id)
        location_dest = self.pool.get('stock.location').browse(cr, uid, location_dest_id)
        warehouse= self.pool.get('stock.warehouse').browse(cr, uid, warehouse_id)
        
        res = {
               'value': {
                         'invoice_id': None,
                         'move_lines': [],
                         'remomote_warehouse_id': None,
                         'partner_id': None,
                         'address_id': None
                         }
               }
        if not move_type:
            res['warning'] = {'title': _('Error!'),
                              'message': _('There is not a move type ' \
                                           'selected. Please select a ' \
                                           'move type.')}
            return res

        if move_type.type=='out' and not location_dest_id:
            return res
        
        if move_type.type=='in' and not location_id:
            return res
        
        if not warehouse_id:
            return res
        
        if move_type.type=='out' and location_dest:
            if move_type.location_config == 'fixed':
                if location_dest.id:
                    if move_type.location_id.id != location_dest.id:
                        raise osv.except_osv(_('Error!'),
                                            _('This location can not be selected with this move type!'))
            if move_type.location_config == 'children':
                if location_dest.id:
                    if location_dest.id not in move_type.location_id._get_sublocations():
                        raise osv.except_osv(_('Error!'),
                                            _('This location can not be selected with this move type!'))
        if move_type.type=='in' and location:
            if move_type.location_config == 'fixed':
                if location.id:
                    if move_type.location_id.id != location.id:
                        raise osv.except_osv(_('Error!'),
                                            _('This location can not be selected with this move type!'))
            if move_type.location_config == 'children':
                if location.id:
                    if location.id not in move_type.location_id._get_sublocations():
                        raise osv.except_osv(_('Error!'),
                                            _('This location can not be selected with this move type!'))

        #caso 1
        # no lleva factura
        if move_type.invoice_config=='not_invoice':
            if invoice_id:
                res['warning'] = {'title': _('Warning!'),
                                  'message': _('This move type does not ' \
                                               'requires an invoice. You must ' \
                                               'manually add lines to this picking.')}
            return res
        
        lines = []
        
        #caso 2
        # crear nuevos movimientos basado en la factura
        if move_type.invoice_config in ('requires_invoice_closed','requires_invoice_open'):
            if invoice_id:
                invoice = self.pool.get('account.invoice').browse(
                    cr, uid, invoice_id)
                if invoice.state == 'draft': #TODO: check this
                    res['warning'] = {'title': _('Error!'),
                                      'message': _("You must select a non 'draft'" \
                                                   " Invoice")}
                    return res
                invoice_line_ids = self.pool.get('account.invoice.line').search(
                    cr, uid, [('invoice_id', '=', invoice_id)])
                invoice_lines = self.pool.get('account.invoice.line').browse(
                    cr, uid, invoice_line_ids)
    
                for invoice_line in invoice_lines:
                    if invoice_line.processed:
                        continue
                    if invoice_line.product_id.store_warehouse_id.id != warehouse_id:
                        continue
    
                    product_qty = invoice_line.quantity
    
                    lines.append({
                        'id': '',
                        'partner_id': invoice.address_invoice_id.partner_id.id,
                        'address_id': invoice.address_invoice_id.id,
                        'company_id': company_id,
                        'state': 'draft',
                        'picking_id': picking_id,
                        'product_qty': product_qty,
                        'invoice_line_id': invoice_line.id,
                        'product_qty': invoice_line.quantity,
                        'price_unit': move_type.type=="in" and invoice_line.price_unit or 0,
                        'product_uom': invoice_line.uos_id.id,
                        'product_id': invoice_line.product_id.id,
                        'location_id': location_id and location_id or warehouse.lot_stock_id.id,
                        'location_dest_id': location_dest_id and location_dest_id or warehouse.lot_stock_id.id 
                    })
    
                res['value'].update({'invoice_id': invoice_id,
                                     'origin': invoice.name_get()[0][1],
                                     'move_lines': lines,
                                     'partner_id': invoice.address_invoice_id.partner_id.id,
                                     'address_id': invoice.address_invoice_id.id})

        return res

    def on_change_partner_id(self, cr, uid, id, partner_id, context={}):
        """
        Triggers when partner has changed. It updates some fields to 
        respond to this change.
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the stock pickings
        @param partner_id: id of the warehouse
        @type partner_id: integer
        @param context:  (optional) context arguments, like lang, time zone
        @type context: dictionary
        @return: Dictionary of changed values
        @rtype: dictionary
        """
        if not partner_id:
            return {'value': {'contact_id': False}}
        addr = self.pool.get('res.partner').address_get(cr, uid, [partner_id], ['invoice'])
        return {'value': {'address_id': addr.get('invoice', False)}}

    def create(self, cr, uid, vals, context=None):
        """
        Create a new record for the model.

        The values for the new record are initialized using the ``vals``
        argument, and if necessary the result of ``default_get()``.

        :param cr: database cursor
        :param user: current user id
        :type user: integer
        :param vals: field values for new record, e.g {'field_name': field_value, ...}
        :type vals: dictionary
        :param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        :type context: dictionary
        :return: id of new record created
        :raise AccessError: * if user has no create rights on the requested object
                            * if user tries to bypass access rules for create on the requested object
        :raise ValidateError: if user tries to enter invalid value for a field that is not in selection
        :raise UserError: if a loop would be created in a hierarchy of objects a result of the operation (such as setting an object as its own parent)

        **Note**: The type of field values to pass in ``vals`` for relationship fields is specific.
        Please see the description of the :py:meth:`~osv.osv.osv.write` method for details about the possible values and how
        to specify them.

        """
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang})
        
        vals['name'] = None
        if vals.get('company_id',False):
            company = self.pool.get('res.company').browse(cr, uid, vals['company_id'],context)
        else:
            warehouse=self.pool.get('stock.warehouse').browse(cr, uid, vals['warehouse_id'],context)
            company=warehouse.company_id
        
        move_type = self.pool.get('df.stock.move.type').browse(cr, uid, vals['move_type_id'],context)
        
        #chequeo de la carga inicial
        if company.stock_opening_done and move_type.initial_load:
            raise osv.except_osv(_('Error!'),
                        _("You can not use an stock move type of initial load because stock initial load period is over for this company."))
        if not company.stock_opening_done and not move_type.initial_load:
            raise osv.except_osv(_('Error!'),
                        _("You can not create stock pickings until stock finalizes its initial load period for this company."))
        
        #chequeo de la facturacion
        invoice_config=vals.get('invoice_config',False)
        if not invoice_config:
            invoice_config=move_type.invoice_config
        #if invoice_config in ('creates_manual_invoice','creates_auto_invoice'):
        #    vals['invoice_state'] = '2binvoiced'
        #elif invoice_config == 'not_invoice':
        if 'sale_id' in vals and vals['sale_id']:
            pass
        else:
            if invoice_config == 'not_invoice':
                vals['invoice_state'] = 'none'
            else:
                vals['invoice_state'] = '2binvoiced'

        ##para chequear que se use en el location de activo solo de la categoria de productos de activos
        #location_id = ''
        #if vals.get('location_dest_id',False):
        #    location_id = self.pool.get('stock.location').browse(cr, uid, vals['location_dest_id'], context)
        #if location_id:
        #    if location_id.usage == 'asset':
        #        if vals.has_key('move_lines'):
        #            for line in vals['move_lines']:
        #                product_id = self.pool.get('product.product').browse(cr, uid, line[2]['product_id'], context)
        #                if product_id.categ_id.asset == False:
        #                    raise osv.except_osv(_('Error !'),
        #                         _("Location of asset should select products of the category of asset products"))


        new_id = super(df_stock_picking, self).create(cr, uid, vals, context)
        
        return new_id

    def picking_new(self, cr, uid, ids, context=None):
        """
        Sets recently created pickings into draft state.
        
        :param cr: database cursor
        :param uid: current user id
        :type uid: integer
        :param ids: field values for new record, e.g {'field_name': field_value, ...}
        :type ids: list
        :param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        :type context: dictionary
        :return: True
        """
        self.write(cr, uid, ids, {'state': 'draft'})
        return True

    def picking_process(self, cr, uid, ids, context=None):
        """
        Does some validations and sets pickings into ready state by calling
        picking_process_in id picking type is 'IN' or picking_process_out 
        otherwise. In this process pickings will receive its final 'name'.
        
        :param cr: database cursor
        :param uid: current user id
        :type uid: integer
        :param ids: field values for new record, e.g {'field_name': field_value, ...}
        :type ids: list
        :param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        :type context: dictionary
        :return: True
        """
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang})
        
        picking = self.browse(cr, uid, ids[0])

        #validando que la carga inicial este cerrada y que no se este usando un tipo de movimiento erroneo
        company_initial_load = not picking.company_id.stock_opening_done

        if not company_initial_load and picking.move_type_id.initial_load:
            if context.get('raise-exception', True):
                raise osv.except_osv(_('Error!'),
                        _("Current company is not in stock initial load period."))
            else:
                return _("Current company is not in stock initial load period.")
        
        if company_initial_load and not picking.move_type_id.initial_load:
            if context.get('raise-exception', True):
                raise osv.except_osv(_('Error!'),
                        _("Current company is in stock initial load period."))
            else:
                return _("Current company is in stock initial load period.")

        for move in picking.move_lines:
            if picking.move_type_id in move.product_id.forbidden_move_type_ids:
                if context.get('raise-exception', True):
                    raise osv.except_osv(_('Error!'), _("Product '%s' can not be used with move type '%s' because it is forbidden for this product.") % (
                            move.product_id.name_get()[0][1], picking.move_type_id.name))
                else:
                    return _("Product '%s' can not be used with move type '%s' because it is forbidden for this product.") % (
                            move.product_id.name_get()[0][1], picking.move_type_id.name)

        if picking.invoice_config=='not_invoice' and picking.invoice_id:
            raise osv.except_osv(_('Error!'),
                                 _('This picking does not requires a backing document!'))
             


        #validando que requiera almacen y no lo tenga
        if picking.requires_remote_warehouse and picking.move_type_id.type=='in' and not \
            picking.remote_warehouse_id:
            raise osv.except_osv(_('Error!'),
                                 _('This picking requires a remote warehouse!'))
        if picking.requires_remote_warehouse and picking.move_type_id.type=='out' and not \
            picking.remote_warehouse_id:
            raise osv.except_osv(_('Error!'),
                                 _('This picking requires a remote warehouse!'))


        #validando que requiera centro de costo y no lo tenga
        if picking.requires_remote_cost_center and picking.move_type_id.type=='in' and not \
            picking.location_id.analytic_account_id:
            exception=osv.except_osv(_('Error!'),
                                 _("Location '%s' has no analytic account defined and it is mandatory for move type '%s'") %(picking.location_id.name,picking.move_type_id.name))
            if context.get('raise-exception', True):
                raise exception
            else:
                return exception
            
        if picking.requires_remote_cost_center and picking.move_type_id.type=='out' and not \
            picking.location_dest_id.analytic_account_id:
            exception=osv.except_osv(_('Error!'),
                                 _("Location '%s' has no analytic account defined and it is mandatory for move type '%s'") %(picking.location_dest_id.name,picking.move_type_id.name))
            if context.get('raise-exception', True):
                raise exception
            else:
                return exception


        #validando que requiera compania y no lo tenga
        if picking.requires_remote_company and picking.move_type_id.type=='in' and not picking.location_id.remote_company_id:
            raise osv.except_osv(_('Error!'),
                                _('This picking requires a remote company!'))

        if picking.requires_remote_company and picking.move_type_id.type=='out' and not picking.location_dest_id.remote_company_id:
            raise osv.except_osv(_('Error!'),
                                _('This picking requires a remote company!'))


        #validando que no requiera almacen y lo tenga
        if not picking.requires_remote_warehouse and picking.move_type_id.type=='in' and \
            picking.location_id.remote_warehouse_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote warehouse!'))

        if not picking.requires_remote_warehouse and picking.move_type_id.type=='out' and \
            picking.location_dest_id.remote_warehouse_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote warehouse!'))


        #validando que no requiera centro de costo y lo tenga
        if not picking.requires_remote_cost_center and picking.move_type_id.type=='in' and \
            picking.location_id.analytic_account_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote cost_center!'))

        if not picking.requires_remote_cost_center and picking.move_type_id.type=='out' and \
            picking.location_dest_id.analytic_account_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote cost_center!'))


        #validando que no requiera compania y lo tenga
        if not picking.requires_remote_company and picking.move_type_id.type=='in' and \
            picking.location_id.remote_company_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote company!'))

        if not picking.requires_remote_company and picking.move_type_id.type=='out' and \
            picking.location_dest_id.remote_company_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote company!'))


        #validando las fechas que sean mayor que la fecha inicial del periodo abierto
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        stock_opening_date = user.company_id.stock_opening_date
        if picking.date < stock_opening_date:
            raise osv.except_osv(_('Error!'),
                                 _('Emission date can not be less than the date of initial load!'))

        if picking.type == 'in':
            return self._picking_process_in(cr, uid, ids)
        else:
            return self._picking_process_out(cr, uid, ids)

    def _picking_process_in(self, cr, uid, ids, context=None):
        """
        Auxiliary function intended to by called from 'picking_process'. It 
        does some validations only for pickings with type 'IN'.
        
        :param cr: database cursor
        :param uid: current user id
        :type uid: integer
        :param ids: field values for new record, e.g {'field_name': field_value, ...}
        :type ids: list
        :param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        :type context: dictionary
        :return: True
        """
        picking = self.browse(cr,uid,ids[0])
        new_std_price = 0
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})

        if picking.state != 'draft':
            return False
        #chequear proveedor y direccion si lo requiere
        if picking.invoice_config in ('creates_manual_invoice','creates_auto_invoice'):
            if not(picking.partner_id and picking.address_id):
                raise osv.except_osv(_('Error!'),_('In order to process this picking you must supply partner and address!'))
            
        if picking.invoice_config in ('requires_invoice_closed','requires_invoice_open'):
            if not(picking.invoice_id):
                raise osv.except_osv(_('Error!'),_('In order to process this picking you must supply an invoice!')) 
        
        #buscar lineas
        move_line_ids=self.pool.get('stock.move').search(
                                cr, uid,[
                                ('picking_id','=',picking.id)])
        move_lines = self.pool.get('stock.move').browse(
                                cr, uid, move_line_ids)
        if not move_lines:
            raise osv.except_osv(_('Error!'),_('You must create some picking lines!'))

        #validaciones del tipo de movimiento
        move_type=self.pool.get('df.stock.move.type').browse(
                                    cr,uid,picking.move_type_id.id)


        #saber si usa mov de carga inicial si ya esta cerrada la carga inicial
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        company = user.company_id.stock_opening_done

        if company == True:
            if move_type.initial_load == True:
                raise osv.except_osv(_('Error!'),
                        _("Current company is not in stock initial load period."))
                return False


        #pasar a estado 'confirmed' a las lineas y la recepcion a
        #estado 'ready'
        for move_line in move_lines:
            self.pool.get('stock.move').write(
                    cr,uid,[move_line.id],
                    {
                     'state':'confirmed'
                    })

        name = self.pool.get('ir.sequence').next_by_id(cr, uid,
                            picking.move_type_id.sequence_id.id)

        self.write(cr, uid, ids, {'state':'ready','name':name })
        return True

    def _picking_process_out(self, cr, uid, ids, context=None):
        """
        Auxiliary function intended to by called from 'picking_process'. It 
        does some validations only for pickings with type 'OUT'.
        
        :param cr: database cursor
        :param uid: current user id
        :type uid: integer
        :param ids: field values for new record, e.g {'field_name': field_value, ...}
        :type ids: list
        :param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        :type context: dictionary
        :return: True
        """
        picking = self.browse(cr,uid,ids[0])

        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})

        if picking.state != 'draft':
            return False

        #validaciones del tipo de movimiento
        move_type=self.pool.get('df.stock.move.type').browse(
                                    cr,uid,picking.move_type_id.id)


        #saber si usa mov de carga inicial si ya esta cerrada la carga inicial
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        company = user.company_id.stock_opening_done

        if company == True:
            if move_type.initial_load == True:
                raise osv.except_osv(_('Error!'),
                        _("Current company is not in stock initial load period."))
                return False


        #buscar lineas
        move_line_ids=self.pool.get('stock.move').search(
                                cr, uid,[
                                ('picking_id','=',picking.id)])
        move_lines = self.pool.get('stock.move').browse(
                                cr, uid, move_line_ids)
        if not move_lines:
            raise osv.except_osv(_('Error!'),
                        _('You must create some picking lines!'))
            return False


        self.pool.get('stock.move').write(cr, uid, move_line_ids,
                                          {'state':'confirmed'})


        name = self.pool.get('ir.sequence').next_by_id(cr, uid,
                            picking.move_type_id.sequence_id.id)

        ##chequeando que no se vendan activos fijos en el almacen
        #if picking.location_dest_id.usage == 'customer':
        #    for m in move_lines:
        #        if m.product_id.categ_id.asset == True:
        #            raise osv.except_osv(_('Error!'),
        #                _('You can not sell asset!'))


        self.write(cr, uid, ids, {'state':'ready','name':name })

        return True

    def picking_cancel(self, cr, uid, ids, context=None):
        """ Cancel the picking and all moves.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: ids of the stock.pickings
        @type ids: list
        @return: True
        """
        pickings = self.browse(cr, uid, ids)
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang})

        #verificar que el movimiento no este confirmado
        for picking in pickings:
            if picking.state == 'done':
                return False

        #cancelar los movimientos de stock
        for picking in pickings:
            stock_moves_ids = self.pool.get('stock.move') \
                .search(cr, uid, [('picking_id', '=', picking.id)])

            self.pool.get('stock.move') \
                    .action_cancel(cr, uid, stock_moves_ids, context)

        self.write(cr, uid, ids, {'state': 'cancel',
                                      'date_done': time.strftime('%Y-%m-%d %H:%M:%S')})
        return True

    def picking_done(self, cr, uid, ids, context=None):
        """ Confirm the picking and all moves. Generate a journal.
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: ids of the stock.pickings
        @type ids: list
        
        @raise exception:
                            * if Current company is not in stock initial load 
                            period and picking tryies to use an 
                            stock move type only of initial load.
                            
                            * if Current company is in stock initial load 
                            period and picking tryies to use an 
                            stock move type not of initial load.
                            
                            * if some product has explicitly forbidden the 
                            usage of the stock move type of the picking.
                            
                            * if the value of invoice_id is set but this 
                            picking does not requires a backing document.
                            
                            * if the value of remote_warehouse_id is set but 
                            this picking does not requires a remote warehouse.
                            
                            * if the value of remote_warehouse_id is not set 
                            but this picking does requires a remote warehouse.
                            
                            * if the location of the picking has not defined an analitic account  
                            but this picking does requires an analytic account.
                            
                            * if the destination location of the picking has not defined an analitic account  
                            but this picking does requires an analytic account.
                            
                            * if the value of remote_company_id is set but 
                            this picking does not requires a remote company.
                            
                            * if the value of remote_company_id is not set 
                            but this picking does requires a remote company.
                            
                            * if the location of the picking has defined an analitic account  
                            but this picking does not requires an analytic account.
                            
                            * if the destination location of the picking has defined an analitic account  
                            but this picking does not requires an analytic account.
                            
                            * if Emission date of the picking is less than the date of stock initial load of the company
                            
                            * if picking is trying to sell fixed assets
                            
                            * if picking lines are empty
                            
                            * if the pickin invoice_config requieres the creation of invoices and no partnet or address is set
                            
                            * if the pickin invoice_config requieres the basement in one invoice and no invoice is set
                            
                            
        @return: True
        """
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang})

        picking = self.browse(cr, uid, ids[0])

        #validando que la carga inicial este cerrada y que no se este usando un tipo de movimiento erroneo
        company_initial_load = not picking.company_id.stock_opening_done

        if not company_initial_load and picking.move_type_id.initial_load:
            raise osv.except_osv(_('Error!'),
                        _("Current company is not in stock initial load period."))
        if company_initial_load and not picking.move_type_id.initial_load:
            raise osv.except_osv(_('Error!'),
                        _("Current company is in stock initial load period."))

        for move in picking.move_lines:
            if picking.move_type_id in move.product_id.forbidden_move_type_ids:
                raise osv.except_osv(_('Error!'), _(
                    "Product '%s' can not be used with move type '%s' because it is forbidden for this product.") % (
                                                  move.product_id.name_get()[0][1], picking.move_type_id.name))

        if picking.invoice_config=='not_invoice' and picking.invoice_id:
            raise osv.except_osv(_('Error!'),
                                 _('This picking does not requires a backing document!'))

        #validando que requiera almacen y no lo tenga
        if picking.requires_remote_warehouse and picking.move_type_id.type=='in' and not \
            picking.remote_warehouse_id:
            raise osv.except_osv(_('Error!'),
                                 _('This picking requires a remote warehouse!'))
        if picking.requires_remote_warehouse and picking.move_type_id.type=='out' and not \
            picking.remote_warehouse_id:
            raise osv.except_osv(_('Error!'),
                                 _('This picking requires a remote warehouse!'))


        #validando que requiera centro de costo y no lo tenga
        if picking.requires_remote_cost_center and picking.move_type_id.type=='in' and not \
            picking.location_id.analytic_account_id:
            raise osv.except_osv(_('Error!'),
                                 _("Location '%s' has no analytic account defined and it is mandatory for move type '%s'") %(picking.location_id.name,picking.move_type_id.name))
        if picking.requires_remote_cost_center and picking.move_type_id.type=='out' and not \
            picking.location_dest_id.analytic_account_id:
            raise osv.except_osv(_('Error!'),
                                 _("Location '%s' has no analytic account defined and it is mandatory for move type '%s'") %(picking.location_dest_id.name,picking.move_type_id.name))


        #validando que requiera compania y no lo tenga
        if picking.requires_remote_company and picking.move_type_id.type=='in' and not picking.location_id.remote_company_id:
            raise osv.except_osv(_('Error!'),
                                _('This picking requires a remote company!'))

        if picking.requires_remote_company and picking.move_type_id.type=='out' and not picking.location_dest_id.remote_company_id:
            raise osv.except_osv(_('Error!'),
                                _('This picking requires a remote company!'))


        #validando que no requiera almacen y lo tenga
        if not picking.requires_remote_warehouse and picking.move_type_id.type=='in' and \
            picking.location_id.remote_warehouse_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote warehouse!'))

        if not picking.requires_remote_warehouse and picking.move_type_id.type=='out' and \
            picking.location_dest_id.remote_warehouse_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote warehouse!'))


        #validando que no requiera centro de costo y lo tenga
        if not picking.requires_remote_cost_center and picking.move_type_id.type=='in' and \
            picking.location_id.analytic_account_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote cost_center!'))

        if not picking.requires_remote_cost_center and picking.move_type_id.type=='out' and \
            picking.location_dest_id.analytic_account_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote cost_center!'))


        #validando que no requiera compania y lo tenga
        if not picking.requires_remote_company and picking.move_type_id.type=='in' and \
            picking.location_id.remote_company_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote company!'))

        if not picking.requires_remote_company and picking.move_type_id.type=='out' and \
            picking.location_dest_id.remote_company_id:
            raise osv.except_osv(_('Error!'),
            _('This picking does not requires a remote company!'))


        #validando las fechas que sean mayor que la fecha inicial del periodo abierto
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        stock_opening_date = user.company_id.stock_opening_date
        if picking.date < stock_opening_date:
            raise osv.except_osv(_('Error!'),
                                 _('Emission date can not be less than the date of initial load!'))

        #chequeando que no se vendan activos fijos en el almacen
        if picking.location_dest_id.usage == 'customer' and picking.location_id.usage == 'asset':
                raise osv.except_osv(_('Error!'),
                        _('You can not sell asset!'))

        #todo
        if picking.state == 'draft':
            #buscar lineas
            move_line_ids=self.pool.get('stock.move').search(
                                cr, uid,[
                                ('picking_id','=',picking.id)])
            move_lines = self.pool.get('stock.move').browse(
                                cr, uid, move_line_ids,context)

            
            #chequear proveedor y direccion si lo requiere
            if picking.invoice_config in ('creates_manual_invoice','creates_auto_invoice'):
                if not(picking.partner_id and picking.address_id):
                    raise osv.except_osv(_('Error!'),_('In order to process this picking you must supply partner and address!'))
           
            if picking.invoice_config in ('requires_invoice_open','requires_invoice_closed'):
                if not picking.invoice_id:
                    raise osv.except_osv(_('Error!'),_('In order to process this picking you must supply an invoice!')) 

            if not move_lines:
                raise osv.except_osv(_('Error!'),_('You must create some picking lines!'))
            



            #pasar a estado 'confirmed' a las lineas y la recepcion a
            #estado 'ready'
            for move_line in move_lines:
                self.pool.get('stock.move').write(
                        cr,uid,[move_line.id],
                        {
                         'state':'confirmed',
                        })

            picking_name = self.pool.get('ir.sequence').next_by_id(cr, uid,
                            picking.move_type_id.sequence_id.id)

            self.write(cr, uid, ids, {'state':'ready','name':picking_name })

        if picking.state == 'cancel' or picking.state == 'done':
            return False

        product_obj = self.pool.get('product.product')
        uom_obj = self.pool.get('product.uom')
        account_moves = []
        stock_move_ids=[]
        context.update({
                        'states': ['done'],
                        'what': ['in','out'],
                        'location':[],
                        'warehouse': picking.warehouse_id.id
                    })

        reverse_move_type=picking.move_type_id.reverse_move_type_id
        reverse_lines=[]

        if reverse_move_type:
            destination_warehouse=picking.remote_warehouse_id

        for move in picking.move_lines:
            product = product_obj.browse(cr, uid, move.product_id.id)
            qty = uom_obj._compute_qty(cr, uid, move.product_uom.id, \
                                       move.product_qty, product.uom_id.id)

            if qty == 0 and not picking.move_type_id.is_adjustment:
                raise osv.except_osv(_('Error!'), _(
                    "Product '%s' quantity is zero.") % (product.name_get()[0][1]))


            if picking.move_type_id in product.forbidden_move_type_ids:
                raise osv.except_osv(_('Error!'), _(
                    "Product '%s' can not be used with move type '%s' because it is forbidden for this product.") % (
                                                  product.name_get()[0][1], picking.move_type_id.name))

            availability=product_obj.get_product_available(cr, uid, [product.id], context=context)
            product_qty_available=availability[product.id]
                        
            product_standard_price=product.price_get('standard_price', context=context)[product.id]

            #caso 1: entrada con recalculo de precio
            if picking.type == 'in' and not picking.move_type_id.auto_price:
                #caso 1-1: entrada con cantidad e importe
                if qty > 0:
                    existence = product_qty_available + qty
                    existence_move_uom = uom_obj._compute_qty(cr, uid, product.uom_id.id, existence, move.product_uom.id)
                    balance = (product_standard_price*product_qty_available) + move.amount

                    self.pool.get('stock.move').write(
                        cr, uid, [move.id], {'existence': existence_move_uom,
                                             'balance': balance
                        },context)
                    #recalculando el precio promedio
                    product_obj.write(cr, uid, [product.id], {'standard_price': (existence and balance/existence or 0.000)})

                #caso 1-2:entrada sin cantidad y solo importe
                elif qty == 0 and move.amount >= 0 and picking.move_type_id.zero_quantity:
                    if product_qty_available <= 0:
                        raise osv.except_osv(_('Error!'),
                                             _('Can not set this amount because product available quantity is null'))

                    balance = (product_standard_price*product_qty_available) + move.amount
                    existence_move_uom = uom_obj._compute_qty(cr, uid,\
                            product.uom_id.id, product_qty_available,  move.product_uom.id)
                    self.pool.get('stock.move').write(
                        cr, uid, [move.id], {
                                            'existence': existence_move_uom,
                                            'balance': balance
                                            },context)
                    #recalculando el precio promedio
                    product_obj.write(cr, uid, [product.id], {'standard_price': (balance/product_qty_available)})

            #caso 2: entrada a precio estandar
            elif picking.type == 'in' and picking.move_type_id.auto_price:
                if qty > 0:
                    price = uom_obj._compute_price(cr, uid, \
                                                   product.uom_id.id, product_standard_price,
                                                   move.product_uom.id)

                    existence = product_qty_available + qty
                    existence_move_uom = uom_obj._compute_qty(cr, uid, \
                                                              product.uom_id.id, existence, move.product_uom.id)

                    balance_precision = dp.get_precision('Account')(cr)[1]
                    balance = (product_qty_available * price) + self.round(price * move.product_qty, balance_precision)

                    self.pool.get('stock.move').write(
                        cr, uid, [move.id],
                        {
                            'price_unit': price,
                            'amount': price * move.product_qty,
                            'existence': existence_move_uom or 0,
                            'balance': balance
                        },context)
            #caso 3: salida a precio estandar
            elif picking.type == 'out' and picking.move_type_id.auto_price:
                price = 0
                #caso 3-1: salida con cantidad a precio estandar
                if qty > 0:
                    if product_qty_available < qty:
                        raise osv.except_osv(_("Error!"),
                                             _(
                                                 "The available quantity of %s stored at %s is %.3f %s. You can not extract %.3f %s") \
                                             % (  product.name_get()[0][1],
                                                  picking.warehouse_id.name_get()[0][1],
                                                  product_qty_available,
                                                  product.uom_id.name_get()[0][1],
                                                  qty,
                                                  product.uom_id.name_get()[0][1]
                                             )
                        )

                    price = uom_obj._compute_price(cr, uid, \
                                                   product.uom_id.id, product_standard_price,
                                                   move.product_uom.id)

                    existence = product_qty_available - qty
                    existence_move_uom = uom_obj._compute_qty(cr, uid, \
                                                              product.uom_id.id, existence, move.product_uom.id)

                    balance_precision = dp.get_precision('Account')(cr)[1]
                    balance = (product_qty_available*product_standard_price) - self.round(price * move.product_qty, balance_precision)

                    self.pool.get('stock.move').write(
                        cr, uid, [move.id],
                        {
                            'price_unit': price,
                            'amount': price * move.product_qty,
                            'existence': existence_move_uom or 0,
                            'balance': balance
                        },context)

                    if reverse_move_type and destination_warehouse:
                        reverse_lines.append([0, False,
                                               {
                                                   'partner_id': move.partner_id.id,
                                                   'address_id': move.address_id.id,
                                                   'product_id': move.product_id.id,
                                                   'company_id': move.company_id.id,
                                                   'product_qty': move.product_qty,
                                                   'price_unit': price,
                                                   'amount': price * move.product_qty,
                                                   'product_uom': move.product_uom.id,
                                                   'location_id': move.location_dest_id.id,
                                                   'location_dest_id': destination_warehouse.lot_stock_id.id,
                                                   'state':'draft'
                                               }])
            #caso 4: salida con recalculo de precios
            elif picking.type == 'out' and not picking.move_type_id.auto_price:
                price = 0
                #caso 4-1: salida con cantidad e importe
                if qty > 0:
                    if product_qty_available < qty:
                        raise osv.except_osv(_("Error!"),
                                             _(
                                                 "The available quantity of %s stored at %s is %.3f %s. You can not extract %.3f %s") \
                                             % (  product.name_get()[0][1],
                                                  picking.warehouse_id.name_get()[0][1],
                                                  product_qty_available,
                                                  product.uom_id.name_get()[0][1],
                                                  qty,
                                                  product.uom_id.name_get()[0][1]
                                             )
                        )

                    existence = product_qty_available - qty
                    existence_move_uom = uom_obj._compute_qty(cr, uid, \
                                                              product.uom_id.id, existence, move.product_uom.id)

                    balance = (product_qty_available*product_standard_price) - move.amount
                    self.pool.get('stock.move').write(
                        cr, uid, [move.id], {'existence': existence_move_uom,
                                             'balance': balance
                        },context)
                    #recalculando el precio promedio
                    product_obj.write(cr, uid, [product.id], {'standard_price': (existence and balance/existence or 0.000)})

                #caso 4-2: salida con solo importe
                elif qty == 0 and move.amount >= 0 and picking.move_type_id.zero_quantity:
                    if product_qty_available <= 0:
                        raise osv.except_osv(_('Error!'),
                                             _('Can not set this amount because product available quantity is null'))
                    else:
                        if ((product_qty_available*product_standard_price) < move.amount):
                            raise osv.except_osv(_('Error!'), _(
                                'Can not set this amount because product available amount is lesser'))

                    existence_move_uom = uom_obj._compute_qty(cr, uid, \
                                                              product.uom_id.id, product_qty_available, move.product_uom.id)

                    balance = (product_qty_available*product_standard_price) - move.amount

                    self.pool.get('stock.move').write(
                        cr, uid, [move.id], {'existence': existence_move_uom,
                                             'balance': balance
                        },context)
                    #recalculando el precio promedio
                    product_obj.write(cr, uid, [product.id], {'standard_price': (balance/product_qty_available)})

            #para todos los casos
            self.pool.get('stock.move').action_confirm(cr, uid, [move.id], context)
        #aqui se debe hacer no me calcula el precio del product y el amount total
        if picking.location_id.usage == 'asset' and picking.state == 'ready':
            move_line_ids=self.pool.get('stock.move').search(
                                cr, uid,[
                                ('picking_id','=',picking.id)])
            move_lines = self.pool.get('stock.move').browse(
                                cr, uid, move_line_ids,context)

            for move_line in move_lines:
                self.pool.get('stock.move').write(
                        cr,uid,[move_line.id],
                        {
                         'state':'assigned',
                        })

            picking_name = self.pool.get('ir.sequence').next_by_id(cr, uid,
                        picking.move_type_id.sequence_id.id)

            self.write(cr, uid, ids, {'state':'assigned','name':picking_name })
            return True

        self.action_move(cr, uid, [picking.id],context)
        super(df_stock_picking, self).action_done(cr, uid, [picking.id],context)
        
        #unificando los flujos contabilizando
        #agrupar los account moves para hacer un solo comprobante
        group_account_moves = []
        for move in picking.move_lines:
            stock_move_ids.append(move.id)

            account_moves=self.pool.get('stock.move')._get_product_valuation_moves(cr, uid, move, context)
            account_date=picking.date

            #TODO:
            #cambiar el periodo y la fecha
            if picking.move_type_id.initial_load:
                active_period_ids = self.pool.get('account.period').search(cr, uid,
                           [
                               ('state', '=', 'draft'),
                               ('special', '=', False),
                               ('initial', '=', True),
                               ('company_id', '=', picking.company_id.id)
                           ], order='date_start ASC')

                if len(active_period_ids) == 0:
                    active_period_ids = self.pool.get('account.period').search(cr, uid,
                           [
                               ('state', '=', 'draft'),
                               ('special', '=', False),
                               ('date_start', '<=', account_date),
                               ('date_stop', '>=', account_date),
                               ('company_id', '=', picking.company_id.id)
                           ], order='date_start ASC')

            else:

                active_period_ids = self.pool.get('account.period').search(cr, uid,
                           [
                               ('state', '=', 'draft'),
                               ('special', '=', False),
                               ('date_start', '<=', account_date),
                               ('date_stop', '>=', account_date),
                               ('company_id', '=', picking.company_id.id)
                           ], order='date_start ASC')

            active_periods = self.pool.get('account.period').browse(cr, uid, active_period_ids)
            if active_periods:
                active_period = active_periods[0]
                if picking.move_type_id.initial_load:
                    account_date=active_period.date_start
            else:
                raise osv.except_osv(_("Error!"),
                                     _("There is not an active period for this company containing date '%s'") % (account_date))

            for j_id, move_lines in account_moves:
                found=False
                for i in range(0,len(group_account_moves)):
                    if group_account_moves[i][0] == j_id:
                        found=True
                        group_account_moves[i][1].extend(move_lines)

                if not found:
                    group_account_moves.append((j_id,move_lines))


        account_date = account_date[:10]
        for j_id,move_lines in group_account_moves:
            id = self.pool.get('account.move').create(cr, uid,
                     {
                         'journal_id': j_id,
                         'module': 'df_stock',
                         'line_id': move_lines,
                         'period_id': active_period.id,
                         'date': account_date,
                         'narration': _('Accounting stock picking %s') % (picking.name or picking_name),
                         'ref': picking.name or picking_name,
                         'state': 'posted',
                     },context)

            ctx = context.copy()
            journal = self.pool.get('account.journal').browse(cr, uid, j_id)
            message = _("Account move '%s' was created in '%s' journal.") % (move.name, journal.name_get()[0][1])
            self.pool.get('account.move').log(cr, uid, id, message, context=ctx)

            #para ponerle al picking cual es el comprobante generado
            self.pool.get('stock.picking').write(cr, uid, [picking.id],{'account_move_id': id})
            accounting_done=True

            if not accounting_done:
                ctx = context.copy()
                message = _("Picking '%s' does not generate accounting entries because none of its moves has amount.") % (picking.name or picking_name)
                self.log(cr, uid, picking.id, message, context=ctx)

        #create auto invoice if it proceeds
        #if picking.invoice_config=='creates_auto_invoice' and picking.invoice_state=='2binvoiced':
        #    self.action_invoice_create(cr, uid, ids, journal_id=False, context=context)
        
        
        #create counterpart move
        #crear la entrada en el almacen de destino si procede
        if picking.move_type_id.type=="out" and picking.remote_warehouse_id:
            if reverse_move_type:
                created_id=self.pool.get('stock.picking').create(cr, uid, {
                        'warehouse_id': destination_warehouse.id,
                        'company_id':destination_warehouse.company_id.id,
                        'warehouse_chief_id': destination_warehouse.employee_id.id,
                        'location_id': picking.location_dest_id.id,
                        'location_dest_id': False,
                        'origin': picking.name or picking_name,
                        'type': 'in',
                        'remote_warehouse_id': picking.warehouse_id.id,
                        'invoice_config': reverse_move_type.invoice_config,
                        'requires_remote_warehouse': reverse_move_type.requires_remote_warehouse,
                        'requires_remote_cost_center': reverse_move_type.requires_remote_cost_center,
                        'requires_remote_company': reverse_move_type.requires_remote_company,
                        'requires_receiver': reverse_move_type.requires_receiver,
                        'requires_external_receiver': reverse_move_type.requires_external_receiver,
                        'requires_deliverer': reverse_move_type.requires_deliverer,
                        'invoice_id': False,
                        'state':'draft',
                        'move_type_id': reverse_move_type.id,
                        'partner_id': picking.partner_id.id,
                        'address_id': picking.address_id.id,
                        'move_lines':reverse_lines
                    })

                wf_service = netsvc.LocalService("workflow")

                #logear la creacion de los pickings
                ctx = context.copy()
                created_picking = self.browse(cr, uid, created_id)
                wf_service.trg_validate(uid, 'stock.picking', created_id, 'df_stock_picking_btn_process', cr)

                message = _("Picking '%s' is ready to confirm.") % created_picking.name
                ctx['form_view_ref'] = "df_stock.view_picking_form"
                self.log(cr, uid, created_id, message, context=ctx)

        return True

    def unlink(self, cr, uid, ids, context=None):
        """
        Delete pickinga with given ids

        @param cr: database cursor
        @param uid: current user id
        @param ids: id or list of ids
        @param context: (optional) context arguments, like lang, time zone
        @return: True
        
        @raise AccessError: * if user has no unlink rights on the requested object
                            * if user tries to bypass access rules for unlink on the requested object
        @raise UserError: if the record is default property for other records
        @raise UserError: if the record is in not in draft state

        """
        pickings = self.browse(cr, uid, ids)
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        for picking in pickings:
            if picking.company_id.stock_opening_done:
                if picking.state != 'draft':
                    raise osv.except_osv(_("Error!"), _('Can not delete a non draft picking'))

            super(df_stock_picking, self).unlink(cr, uid, [picking.id], context)
        return True

    def write(self, cr, uid, ids, vals, context=None):
        """
        Update records with given ids with the given field values

        :param cr: database cursor
        :param user: current user id
        :type user: integer
        :param ids: object id or list of object ids to update according to **vals**
        :param vals: field values to update, e.g {'field_name': new_field_value, ...}
        :type vals: dictionary
        :param context: (optional) context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        :type context: dictionary
        :return: True
        :raise AccessError: * if user has no write rights on the requested object
                            * if user tries to bypass access rules for write on the requested object
        :raise ValidateError: if user tries to enter invalid value for a field that is not in selection
        :raise UserError: if a loop would be created in a hierarchy of objects a result of the operation (such as setting an object as its own parent)

        """
        if context is None:
            context = {}
        for _id in ids:
            if vals.has_key('move_lines'):
                to_save_lines = vals.get('move_lines', [])
                #si hay cambio en las lineas
                #eliminar las que no vengan en la lista
                picking = self.browse(cr, uid, _id, context)
                saved_lines = picking.move_lines
                to_delete_lines = []

                for sl in saved_lines:
                    found = False
                    for tsl in to_save_lines:
                        if sl.id == tsl[1]:
                            found = True
                            break

                    if not found:
                        to_delete_lines.append(sl.id)

                if to_delete_lines:
                    self.pool.get('stock.move').unlink(cr, uid, to_delete_lines,context)

        result = super(df_stock_picking, self).write(cr, uid, ids,
                                                     vals, context=context)
        return result

    def create_from_invoice(self, cr, uid, ids, invoice_id, context=None):
        """ Creates out stock pickings from an invoice
        @return: list
        """
        created_ids = []
        to_create = []
        if not invoice_id:
            return []

        if not context:
            context = {}

        invoice = self.pool.get('account.invoice').browse(cr, uid, invoice_id)
        if invoice:
            #if invoice.state=='draft':
            #    return []
            if invoice.state == 'cancel':
                return []

            for invoice_line in invoice.invoice_line_ids:
                processed = False
                for stock_move in invoice_line.stock_move_ids:
                    if stock_move.state == 'cancel':
                        processed = False
                    else:
                        processed = True

                if not processed and invoice_line.product_id.type == 'product':
                    warehouse = invoice_line.product_id.store_warehouse_id
                    warehouse_id = invoice_line.product_id.store_warehouse_id.id
                    company_id = invoice_line.product_id.store_warehouse_id.company_id.id

                    if invoice_line.product_id.type != 'product':
                        pass

                    if not invoice_line.product_id.store_warehouse_id:
                        raise osv.except_osv(_("Error!"), _('Product %s' \
                                                            'has not defined a warehouse') \
                                                          % invoice_line.product_id.name_get()[0][1])

                    found = False
                    for data in to_create:
                        if data['warehouse_id'] == warehouse_id:
                            if invoice.type == 'in_invoice' or \
                                            invoice.type == 'in_refound':
                                data['move_lines'].append([0, False,
                                                           {
                                                               'partner_id': invoice.address_invoice_id.partner_id.id,
                                                               'address_id': invoice.address_invoice_id.id,
                                                               'product_id': invoice_line.product_id.id,
                                                               'company_id': company_id,
                                                               'product_qty': invoice_line.quantity,
                                                               'price_unit': invoice_line.price_unit,
                                                               'amount': invoice_line.quantity * invoice_line.price_unit,
                                                               'product_uom': invoice_line.uos_id.id,
                                                               'product_id': invoice_line.product_id.id,
                                                               'invoice_line_id': invoice_line.id,
                                                               'location_id': data['location_id'],
                                                               'location_dest_id': \
                                                                   invoice_line.product_id.store_warehouse_id.lot_stock_id.id,
                                                               'state': 'draft'
                                                           }])
                            else:
                                data['move_lines'].append([0, False,
                                                           {
                                                               'partner_id': invoice.address_invoice_id.partner_id.id,
                                                               'address_id': invoice.address_invoice_id.id,
                                                               'product_id': invoice_line.product_id.id,
                                                               'company_id': company_id,
                                                               'product_qty': invoice_line.quantity,
                                                               'price_unit': 0,
                                                               'amount': 0,
                                                               'product_uom': invoice_line.uos_id.id,
                                                               'product_id': invoice_line.product_id.id,
                                                               'invoice_line_id': invoice_line.id,
                                                               'location_dest_id': data['location_dest_id'],
                                                               'location_id': \
                                                                   invoice_line.product_id.store_warehouse_id.lot_stock_id.id,
                                                               'state': 'draft'
                                                           }])
                            found = True

                    if not found:
                        if invoice.type == 'in_invoice' or \
                                        invoice.type == 'in_refound':
                            move_type_ids = self.pool.get('df.stock.move.type'). \
                                search(cr, uid, [('type', '=', 'in'),
                                                 ('invoice_config', '!=', 'not_invoice')])
                            move_types = self.pool.get('df.stock.move.type'). \
                                browse(cr, uid, move_type_ids)
                            if not move_types:
                                raise osv.except_osv(_("Error!"), _('Can not find any ' \
                                                                    'incoming move type requiring backing document'))
                            move_type = move_types[0]

                            to_create.append({
                                'warehouse_id': warehouse_id,
                                'company_id': company_id,
                                'warehouse_chief_id': warehouse.employee_id.id,
                                'location_id': move_type.location_id.id,
                                'location_dest_id': False,
                                'origin': invoice.name_get()[0][1],
                                'invoice_id': invoice.id,
                                'partner_id': invoice.partner_id.id,
                                'address_id': invoice.address_invoice_id.id,
                                'type': 'in',
                                'invoice_config': move_type.invoice_config,
                                'requires_remote_warehouse': move_type.requires_remote_warehouse,
                                'requires_remote_cost_center': move_type.requires_remote_cost_center,
                                'requires_remote_company': move_type.requires_remote_company,
                                'requires_receiver': move_type.requires_receiver,
                                'requires_external_receiver': move_type.requires_external_receiver,
                                'requires_deliverer': move_type.requires_deliverer,
                                'move_type_id': move_type.id,
                                'purchase_id': context.get('order_id', None),
                                'invoice_state': 'invoiced',
                                'move_lines': [
                                    [0, False, {
                                        'partner_id': invoice.address_invoice_id.partner_id.id,
                                        'address_id': invoice.address_invoice_id.id,
                                        'product_id': invoice_line.product_id.id,
                                        'company_id': company_id,
                                        'product_qty': 0,
                                        'amount': 0,
                                        'price_unit': invoice_line.price_unit,
                                        'product_uom': invoice_line.uos_id.id,
                                        'product_id': invoice_line.product_id.id,
                                        'invoice_line_id': invoice_line.id,
                                        'location_id': move_type.location_id.id,
                                        'location_dest_id': invoice_line.product_id.store_warehouse_id.lot_stock_id.id,
                                        'state': 'draft',
                                    }
                                    ]]
                            })
                        else:
                            move_type_ids = self.pool.get('df.stock.move.type'). \
                                search(cr, uid, [('type', '=', 'out'),
                                                 ('invoice_config', '!=', 'not_invoice')])
                            move_types = self.pool.get('df.stock.move.type'). \
                                browse(cr, uid, move_type_ids)
                            if not move_types:
                                raise osv.except_osv(_("Error!"), _('Can not find any ' \
                                                                    'outgoing move type requiring backing document'))
                            move_type = move_types[0]

                            to_create.append({
                                'warehouse_id': warehouse_id,
                                'company_id': company_id,
                                'warehouse_chief_id': warehouse.employee_id.id,
                                'location_id': False,
                                'location_dest_id': move_type.location_id.id,
                                'origin': invoice.name_get()[0][1],
                                'type': 'out',
                                'invoice_config': move_type.invoice_config,
                                'requires_remote_warehouse': move_type.requires_remote_warehouse,
                                'requires_remote_cost_center': move_type.requires_remote_cost_center,
                                'requires_remote_company': move_type.requires_remote_company,
                                'requires_receiver': move_type.requires_receiver,
                                'requires_external_receiver': move_type.requires_external_receiver,
                                'requires_deliverer': move_type.requires_deliverer,
                                'invoice_id': invoice.id,
                                'move_type_id': move_type.id,
                                'partner_id': invoice.partner_id.id,
                                'address_id': invoice.address_invoice_id.id,
                                'sale_id': context.get('order_id', None),
                                'invoice_state': 'invoiced',
                                'move_lines': [[0, False,
                                                {
                                                    'partner_id': invoice.address_invoice_id.partner_id.id,
                                                    'address_id': invoice.address_invoice_id.id,
                                                    'company_id': company_id,
                                                    'product_id': invoice_line.product_id.id,
                                                    'product_qty': invoice_line.quantity,
                                                    'price_unit': invoice_line.price_unit,
                                                    'amount': invoice_line.quantity * invoice_line.price_unit,
                                                    'product_uom': invoice_line.uos_id.id,
                                                    'invoice_line_id': invoice_line.id,
                                                    'product_id': invoice_line.product_id.id,
                                                    'location_id': invoice_line.product_id.store_warehouse_id.lot_stock_id.id,
                                                    'location_dest_id': move_type.location_id.id,
                                                    'state': 'draft',
                                                }
                                               ]]
                            })

        wf_service = netsvc.LocalService("workflow")

        for data in to_create:
            _id = self.pool.get('stock.picking').create(cr, uid, data)
            created_ids.append(_id)

            #logear la creacion de los pickings
            ctx = context.copy()
            picking = self.browse(cr, uid, _id)
            picking.write({'invoice_id': invoice_id})
            if not picking.move_lines:
                raise osv.except_osv(_('Error !'), _('You can not process picking without stock moves'))

            wf_service.trg_validate(uid, 'stock.picking', _id, 'df_stock_picking_btn_process', cr)

            
            message = _("Picking '%s' is ready to confirm.") % picking.name
            ctx['form_view_ref'] = "df_stock.view_picking_form"

            self.log(cr, uid, _id, message, context=ctx)

        return created_ids

    #----------------------------------------------------------------------------
    # Para generar las facturas desde los informes de recepcion
    #----------------------------------------------------------------------------

    def _get_partner_to_invoice(self, cr, uid, picking, context=None):
        """ Gets the partner that will be invoiced
            Note that this function is inherited in the sale module
            @param picking: object of the picking for which we are selecting the partner to invoice
            @return: object of the partner to invoice
        """
        return picking.address_id and picking.address_id.partner_id

    def _get_comment_invoice(self, cr, uid, picking):
        """
        @return: comment string for invoice
        """
        return picking.note or ''

    def _get_price_unit_invoice(self, cr, uid, move_line, type, context=None):
        """ Gets price unit for invoice
        @param move_line: Stock move lines
        @param type: Type of invoice
        @return: The price unit for the move line
        """
        if context is None:
            context = {}

        if type in ('in_invoice', 'in_refund'):
            return move_line.price_unit
        else:
            if move_line.product_id.type in ['consu','service']:
                if move_line.price_unit != move_line.product_id.list_price:
                    return move_line.price_unit
                else:
                    return move_line.product_id.list_price

            elif move_line.sale_line_id and move_line.sale_line_id.product_id.id == move_line.product_id.id:
                if move_line.sale_line_id.price_unit != move_line.product_id.list_price:
                    return move_line.sale_line_id.price_unit
                else:
                    return move_line.product_id.list_price
            else:
                return move_line.product_id.list_price

    def _prepare_invoice(self, cr, uid, picking, partner, inv_type, journal_id, context=None):
        """ Builds the dict containing the values for the invoice
            @param picking: picking object
            @param partner: object of the partner to invoice
            @param inv_type: type of the invoice ('out_invoice', 'in_invoice', ...)
            @param journal_id: ID of the accounting journal
            @return: dict that will be used to create the invoice object
        """
        if inv_type in ('out_invoice', 'out_refund'):
            account_id = partner.property_account_receivable.id
        else:
            account_id = partner.property_account_payable.id
        address_contact_id, address_invoice_id = \
            self.pool.get('res.partner').address_get(cr, uid, [partner.id],
                                                     ['contact', 'invoice']).values()
        comment = self._get_comment_invoice(cr, uid, picking)
        
        contract_id=False
        payment_instrument_id = False
        if picking.purchase_id:
            purchase_obj = self.pool.get('purchase.order').browse(cr,uid,picking.purchase_id.id)
            contract = purchase_obj.fields_get('contract_id')
            if contract.has_key('contract_id'):
                contract_id=picking.purchase_id.contract_id.id
                try:
                    payment_instrument_id = picking.purchase_id.contract_id.payment_instrument.id

                except:
                    payment_instrument_id = picking.purchase_id.contract_id.payment_instrument

        if picking.sale_id:
            sale_obj = self.pool.get('sale.order').browse(cr,uid,picking.sale_id.id)
            contract = sale_obj.fields_get('contract_id')
            if contract.has_key('contract_id'):
                contract_id=picking.sale_id.contract_id.id
                try:
                    payment_instrument_id = picking.sale_id.contract_id.payment_instrument.id

                except:
                    payment_instrument_id = picking.sale_id.contract_id.payment_instrument

        invoice_vals = {
            'name': picking.name,
            'origin': (picking.name or '') + (picking.origin and (':' + picking.origin) or ''),
            'type': inv_type,
            'account_id': account_id,
            'partner_id': partner.id,
            'address_invoice_id': address_invoice_id,
            'address_contact_id': address_contact_id,
            'comment': comment,
            'payment_term': partner.property_payment_term and partner.property_payment_term.id or False,
            'fiscal_position': partner.property_account_position.id,
            'date_invoice': context.get('date_inv', False),
            'company_id': picking.company_id.id,
            'user_id': uid,
            'purchase_order_id':picking.purchase_id and picking.purchase_id.id or False,
            'contract_id':contract_id, 
            'sale_order_id':picking.sale_id and picking.sale_id.id or False,
            'warehouse_id': picking.warehouse_id.id,
            'reference_number': context.get('reference_number', False),
            'payment_instrument': payment_instrument_id,
        }
        cur_id = self.get_currency_id(cr, uid, picking)
        if cur_id:
            invoice_vals['currency_id'] = cur_id
        if journal_id:
            invoice_vals['journal_id'] = journal_id
        return invoice_vals

    def _prepare_invoice_line(self, cr, uid, group, picking, move_line, invoice_id,
                              invoice_vals, context=None):
        """ Builds the dict containing the values for the invoice line
            @param group: True or False
            @param picking: picking object
            @param: move_line: move_line object
            @param: invoice_id: ID of the related invoice
            @param: invoice_vals: dict used to created the invoice
            @return: dict that will be used to create the invoice line
        """
        if group:
            name = (picking.name or '') + '-' + move_line.name
        else:
            name = move_line.name
        origin = picking.name or ''
        if picking.origin:
            origin += ':' + picking.origin

        if invoice_vals['type'] in ('out_invoice', 'out_refund'):
            account_id = move_line.product_id.product_tmpl_id. \
                property_account_income.id
            if not account_id:
                account_id = move_line.product_id.categ_id. \
                    property_account_income_categ.id
        else:
            account_id = move_line.product_id.product_tmpl_id. \
                property_stock_account_input.id
            if not account_id:
                account_id = move_line.product_id.categ_id.property_stock_account_input_categ.id

            if not account_id:
                account_id = move_line.location_id.valuation_out_account_id.id


        if account_id == False:
            raise osv.except_osv(_('Error, no account !'),
                                 _('Please configure your product income account.'))

        if invoice_vals['fiscal_position']:
            fp_obj = self.pool.get('account.fiscal.position')
            fiscal_position = fp_obj.browse(cr, uid, invoice_vals['fiscal_position'], context=context)
            account_id = fp_obj.map_account(cr, uid, fiscal_position, account_id)



        # set UoS if it's a sale and the picking doesn't have one
        uos_id = move_line.product_uos and move_line.product_uos.id or False
        if not uos_id and invoice_vals['type'] in ('out_invoice', 'out_refund'):
            uos_id = move_line.product_uom.id
        else:
            uos_id = move_line.product_uom.id

        if move_line.product_id.type in ['consu','service']:
            prod_qty = move_line.product_uos_qty
        else:
            prod_qty = move_line.product_qty or move_line.product_uos_qty

        return {
            'name': name,
            'origin': origin,
            'invoice_id': invoice_id,
            'uos_id': uos_id,
            'product_id': move_line.product_id.id,
            'account_id': account_id,
            'price_unit': self._get_price_unit_invoice(cr, uid, move_line, invoice_vals['type']),
            'discount': self._get_discount_invoice(cr, uid, move_line),
            'quantity': prod_qty,
            'invoice_line_tax_id': [(6, 0, self._get_taxes_invoice(cr, uid, move_line, invoice_vals['type']))],
            'account_analytic_id': self._get_account_analytic_invoice(cr, uid, picking, move_line),
            'from_picking': True,
        }

    def _invoice_line_hook(self, cr, uid, move_line, invoice_line_id):
        invoice_line_obj = self.pool.get('account.invoice.line')
        if move_line._table_name == 'stock.move':
            invoice_line_obj.write(cr, uid, [invoice_line_id], {
                    'stock_move_ids': [(4, move_line.id)],
                })
            
        return
    
    def action_invoice_create(self, cr, uid, ids, journal_id=False,
                              group=False, type=False, reference_number=False, context=None):
        """ Creates invoice based on the invoice state selected for picking.
        @param journal_id: Id of journal
        @param group: Whether to create a group invoice or not
        @param type: Type invoice to be created
        @return: Ids of created invoices for the pickings
        """
        if context is None:
            context = {}

        invoice_obj = self.pool.get('account.invoice')
        invoice_line_obj = self.pool.get('account.invoice.line')
        invoices_group = {}
        res = {}
        inv_type = type
        context.update({
                        'reference_number': reference_number,
                    })
        for picking in self.browse(cr, uid, ids, context=context):
            if picking.invoice_state != '2binvoiced':
                continue
            if picking.state == 'draft' or picking.state == 'cancel':
                continue

            partner = self._get_partner_to_invoice(cr, uid, picking, context=context)
            if not partner:
                raise osv.except_osv(_('Error, no partner !'),
                                     _('Please put a partner on the picking list if you want to generate invoice.'))

            if not inv_type:
                inv_type = self._get_invoice_type(picking)

            if group and partner.id in invoices_group:
                invoice_id = invoices_group[partner.id]
                invoice = invoice_obj.browse(cr, uid, invoice_id)
                invoice_vals_group = self._prepare_invoice_group(cr, uid, picking, partner, invoice, context=context)
                invoice_obj.write(cr, uid, [invoice_id], invoice_vals_group, context=context)
            else:
                invoice_vals = self._prepare_invoice(cr, uid, picking, partner, inv_type, journal_id, context=context)
                invoice_id = invoice_obj.create(cr, uid, invoice_vals, context=context)
                invoices_group[partner.id] = invoice_id
            res[picking.id] = invoice_id

            for move_line in picking.move_lines:
                if move_line.state == 'cancel':
                    continue
                vals = self._prepare_invoice_line(cr, uid, group, picking, move_line,
                                                  invoice_id, invoice_vals, context=context)
                if vals:
                    invoice_line_id = invoice_line_obj.create(cr, uid, vals, context=context)
                    self._invoice_line_hook(cr, uid, move_line, invoice_line_id)


            if picking.sale_id.order_line:
                for order_line in picking.sale_id.order_line:
                    if order_line.product_id.type in ['consu','service']:

                        vals = self._prepare_invoice_line(cr, uid, group, picking, order_line,
                                                      invoice_id, invoice_vals, context=context)
                        if vals:
                            invoice_line_id = invoice_line_obj.create(cr, uid, vals, context=context)
                            self._invoice_line_hook(cr, uid, order_line, invoice_line_id)

            invoice_obj.button_compute(cr, uid, [invoice_id], context=context,
                                       set_total=(inv_type in ('in_invoice', 'in_refund')))
            self.write(cr, uid, [picking.id],{'invoice_state': 'invoiced','invoice_id': invoice_id}, context=context)
            self._invoice_hook(cr, uid, picking, invoice_id)
        
        self.write(cr, uid, res.keys(), {'invoice_state': 'invoiced'}, context=context)
        return True


df_stock_picking()
#----------------------------------------------------------------------------



#----------------------------------------------------------------------------
# Stock Move
#----------------------------------------------------------------------------
class df_stock_move(osv.osv):
    _name = "stock.move"
    _inherit = "stock.move"
    _description = "Stock Move"
    _log_create = False
    
    def action_confirm(self, cr, uid, ids, context=None):
        """ Confirms stock move.
        @return: List of ids.
        """
        moves = self.browse(cr, uid, ids, context=context)
        self.write(cr, uid, ids, {'state': 'confirmed','date':time.strftime('%Y-%m-%d %H:%M:%S')})
        self.create_chained_picking(cr, uid, moves, context)
        return []
    
    def action_cancel(self, cr, uid, ids, context=None):
        """ Cancels the moves and if all moves are canceled it cancels the picking.
        @return: True
        """
        self.write(cr, uid, ids, {'state': 'cancel', 'move_dest_id': False})
        return True

    def _create_account_move_line(self, cr, uid, move, src_account_id, dest_account_id, reference_amount,
                                  reference_currency_id, origin_cost_center_id, destination_cost_center_id,
                                  cost_subelement_id, context=None):
        """
        Generate the account.move.line values to post to track the stock valuation difference due to the
        processing of the given stock move.
        """
        # prepare default values considering that the destination accounts have the reference_currency_id as their main currency

        #TODO:
        #quitar esto cuando contabilidad diga cuales son las cuentas con analisis
        account = self.pool.get('account.account').browse(cr, uid, dest_account_id)

        _ccd = destination_cost_center_id
        _cco = origin_cost_center_id
        _cse = cost_subelement_id

        partner_id = (
                     move.picking_id.address_id and move.picking_id.address_id.partner_id and move.picking_id.address_id.partner_id.id) or False
        debit_line_vals = {
            'name': move.name,
            'product_id': move.product_id and move.product_id.id or False,
            'quantity': move.product_qty,
            'product_uom_id': move.product_uom and move.product_uom.id or False,
            'ref': move.picking_id and move.picking_id.name or False,
            'date': move.date,
            'partner_id': partner_id,
            'debit': reference_amount,
            'account_id': dest_account_id,
            'analytic_account_id': _ccd or _cco,#TODO: siempre el mismo centro de costo?
            'indicator_id': _cse
        }

        #TODO:
        #quitar esto cuando contabilidad diga cuales son las cuentas con analisis
        account = self.pool.get('account.account').browse(cr, uid, src_account_id)

        
        credit_line_vals = {
            'name': move.name,
            'product_id': move.product_id and move.product_id.id or False,
            'quantity': move.product_qty,
            'product_uom_id': move.product_uom and move.product_uom.id or False,
            'ref': move.picking_id and move.picking_id.name or False,
            'date': move.date,
            'partner_id': partner_id,
            'credit': reference_amount,
            'account_id': src_account_id,
            'analytic_account_id': _cco or _ccd, #TODO: siempre el mismo centro de costo?
            'indicator_id': _cse
        }

        # if we are posting to accounts in a different currency, provide correct values in both currencies correctly
        # when compatible with the optional secondary currency on the account.
        # Financial Accounts only accept amounts in secondary currencies if there's no secondary currency on the account
        # or if it's the same as that of the secondary amount being posted.
        account_obj = self.pool.get('account.account')
        src_acct, dest_acct = account_obj.browse(cr, uid, [src_account_id, dest_account_id], context=context)
        src_main_currency_id = src_acct.company_id.currency_id.id
        dest_main_currency_id = dest_acct.company_id.currency_id.id
        cur_obj = self.pool.get('res.currency')
        if reference_currency_id != src_main_currency_id:
            # fix credit line:
            credit_line_vals['credit'] = cur_obj.compute(cr, uid, reference_currency_id, src_main_currency_id,
                                                         reference_amount, context=context)
            if (not src_acct.currency_id) or src_acct.currency_id.id == reference_currency_id:
                credit_line_vals.update(currency_id=reference_currency_id, amount_currency=reference_amount)
        if reference_currency_id != dest_main_currency_id:
            # fix debit line:
            debit_line_vals['debit'] = cur_obj.compute(cr, uid, reference_currency_id, dest_main_currency_id,
                                                       reference_amount, context=context)
            if (not dest_acct.currency_id) or dest_acct.currency_id.id == reference_currency_id:
                debit_line_vals.update(currency_id=reference_currency_id, amount_currency=reference_amount)

        return [(0, 0, credit_line_vals), (0, 0, debit_line_vals)]

    def create(self, cr, user, vals, context=None):
        if ('name' not in vals) or (vals.get('name') == '/'):
            seq_obj_name = 'df.stock.move.seq'
            vals['name'] = self.pool.get('ir.sequence').get(
                cr, user, seq_obj_name)
        vals['state'] = 'draft'
        if not vals.has_key('amount'):
            if vals.has_key('price_unit') and vals.has_key('product_qty'):
                vals['amount'] = vals['product_qty'] * vals['price_unit']
            else:
                vals['amount'] = 0
        new_id = super(df_stock_move, self).create(
            cr, user, vals, context)
        return new_id

    def _real_time_existence_calc(self, cr, uid, ids, name, arg, context):
        res = {}
        product_obj = self.pool.get('product.product')
        product_tmpl_obj = self.pool.get('product.template')
        precision = dp.get_precision('Product UoM')(cr)[1]

        for line in self.browse(cr, uid, ids):
            availability=product_obj.get_product_available(cr, uid, [line.product_id.id], context=context)
            product_qty_available=availability[line.product_id.id]

            res[line.id] = str(self.round(product_qty_available, precision)) + " " + line.product_uom.name

        return res

    def round(self, number, digits=0):
        x = pow(10, digits)
        return round(number * x) / x

    def _get_amount(self, cr, uid, ids, prop, unknow_none, unknow_dict):
        res = {}
        #cur_obj = self.pool.get('res.currency')
        for line in self.browse(cr, uid, ids):
            res[line.id] = line.price_unit * line.product_qty
            #cur = line.additional_price_currency_id
            #res[line.id] = cur_obj.round(cr, uid, cur, res[line.id])
        return res

    def update_amount(self, cr, uid, ids, product_qty, price_unit,
                      amount, context=None):
        if context.get('zero_quantity', False):
            new_amount = amount
        else:
            precision = dp.get_precision('Account')(cr)[1]

            calculed_amount = self.round(product_qty * price_unit, precision)
            if calculed_amount == amount:
                new_amount = amount
            else:
                new_amount = calculed_amount

        res = {'value': {'price_unit': price_unit,
                         'amount': new_amount,
                         'product_qty': product_qty}}

        return res

    def update_price(self, cr, uid, ids, product_qty, price_unit, amount,context=None):
        amount_precision = dp.get_precision('Account')(cr)[1]
        price_precision = dp.get_precision('Internal Price')(cr)[1]

        if product_qty:
            calculed_amount = self.round(product_qty * price_unit, amount_precision)
            if calculed_amount == amount:
                new_price_unit = price_unit
            else:
                new_price_unit = self.round((float(amount)) / (float(product_qty)), price_precision)
        else:
            new_price_unit = 0

        res = {'value': {'price_unit': new_price_unit,
                         'amount': amount,
        }}

        return res

    def _zero_quantity_calc(self, cr, uid, ids, name, arg, context):
        res = {}
        value = context.get('zero_quantity', False)
        for _id in ids:
            res[_id] = value

        return res

    def _auto_price_calc(self, cr, uid, ids, name, arg, context):
        res = {}
        value = context.get('auto_price', False)
        for _id in ids:
            res[_id] = value

        return res


    _columns = {
        'type': fields.related('picking_id', 'type', type='selection', relation='stock.picking'),
        'partner_id':fields.related('picking_id',
                                       'partner_id',
                                       type='many2one',
                                       relation="res.partner",
                                       string="Partner",
                                       store=True,
                                       select=True,
                                       readonly=True),
        'picking_id': fields.many2one('stock.picking',
                                      'Stock Picking',
                                      required=True, select=1,
                                      readonly=False,
                                      ondelete='cascade'),
        'warehouse_id': fields.related('picking_id',
                                       'warehouse_id',
                                       type='many2one',
                                       relation="stock.warehouse",
                                       string="Warehouse",
                                       store=True,
                                       select=True,
                                       readonly=True),
        'price_unit': fields.float('Unit Price',
                                   digits_compute=dp.get_precision('Internal Price'),
                                   help="Technical field used to record the product cost set by the user during a picking confirmation (when average price costing method is used)"
        ),
        'zero_quantity': fields.function(
            _zero_quantity_calc,
            type='boolean',
            method=True,
            store=False,
            multi=False,
            arg=None,
            fnct_inv=None,
            fnct_inv_arg=None,
            fnct_search=None,
            obj=None),
        'auto_price': fields.function(
            _auto_price_calc,
            type='boolean',
            method=True,
            store=False,
            multi=False,
            arg=None,
            fnct_inv=None,
            fnct_inv_arg=None,
            fnct_search=None,
            obj=None),
        'invoice_line_id': fields.many2one('account.invoice.line',
                                           'Invoice Line',
                                           required=False,
                                           ondelete='set null'),
        'existence': fields.float('Existence',
                                  digits_compute=dp.get_precision('Product UoM'),
                                  required=False,
                                  readonly=True,
                                  help="Actual product existence at confirming moment, it remains in zero until document confirmation"
                                  ),
        'real_time_existence': fields.function(
            _real_time_existence_calc,
            type='char',
            string='Real Time Existence',
            method=True,
            store=False,
            multi=False,
            arg=None,
            fnct_inv=None,
            fnct_inv_arg=None,
            fnct_search=None,
            help="Existence at now",
            obj=None),
        'balance': fields.float('Balance',
                                digits_compute=dp.get_precision('Account'),
                                required=False,
                                readonly=True,
                                help="Actual product balance at confirming moment, it remains in zero until document confirmation"
                                ),
        'amount': fields.float('Amount',
                               digits_compute=dp.get_precision('Account')),
        'state': fields.selection([
                                      ('draft', 'New'),
                                      ('waiting', 'Waiting'),
                                      ('ready', 'Ready'),
                                      ('confirmed', 'Confirmed'),
                                      ('assigned', 'Available'),
                                      ('done', 'Done'),
                                      ('cancel', 'Canceled')], 'State'),

    }

    def name_get(self, cr, uid, ids, context=None):
        res = []
        for line in self.browse(cr, uid, ids, context=context):
            res.append((
            line.id, (line.product_id.name or '/') + ': ' + line.location_id.name + ' > ' + line.location_dest_id.name))
        return res

    def _check_location(self, cr, uid, ids, context=None):
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang})
        for record in self.browse(cr, uid, ids, context=context):
            if (record.state == 'done') and (
                    record.location_dest_id.usage == 'view' or record.location_id.usage == 'view'):
                return False
        return True

    def _check_tracking(self, cr, uid, ids, context=None):
        """ Checks if production lot is assigned to stock move or not.
        @return: True or False
        """
        for move in self.browse(cr, uid, ids, context=context):
            if not move.prodlot_id and \
                    ((move.state == 'done' or move.state == 'confirmed' \
                          or move.state == 'ready') and \
                         ( \
                                         (
                                             move.product_id.track_production and move.location_id.usage == 'production') or \
                                         (
                                             move.product_id.track_production and move.location_dest_id.usage == 'production') or \
                                     (move.product_id.track_incoming and move.location_id.usage == 'supplier') or \
                                 (move.product_id.track_outgoing and move.location_dest_id.usage == 'customer') \
                             )):
                return False
        return True

    def _check_product_lot(self, cr, uid, ids, context=None):
        """ Checks whether move is done or not and production lot is assigned to that move.
        @return: True or False
        """
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang})
        for move in self.browse(cr, uid, ids, context=context):
            if move.prodlot_id and (move.state == 'done' or \
                                            move.state == 'confirmed' or move.state == 'ready') \
                and (move.prodlot_id.product_id.id != move.product_id.id):
                return False
        return True
    
#    def _check_product_qty(self, cr, uid, ids, context=None):
#        """ Checks product qty is 0 and it is not authorized.
#        @return: True or False
#        """
#        for move in self.browse(cr, uid, ids, context=context):
#            if not move.picking_id.move_type_id.zero_quantity and \
#                (move.state == 'done' or move.state == 'confirmed' or move.state == 'ready') and \
#                not move.product_qty:
#                return False
#        
#        return True
    
    def _check_product_price(self, cr, uid, ids, context=None):
        """ Checks product price is 0 and it is not authorized.
        @return: True or False
        """
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang})
        for move in self.browse(cr, uid, ids, context=context):
            if move.picking_id.move_type_id.zero_quantity:
                return True
            if not move.picking_id.move_type_id.auto_price:
                if (move.state == 'done' or move.state == 'confirmed' or move.state == 'ready'):
                    if not move.price_unit:
                        return False
        
        return True

    _constraints = [
        (_check_tracking,'You must assign a production lot for this product',['prodlot_id']),
        #(_check_product_qty,'Product quantity can not be 0',['product_qty','state']),
        (_check_product_price,'Product price can not be 0',['price_unit','state']),
        (_check_location, 'You can not move products from or to a location of the type view.',['location_id', 'location_dest_id']),
        (_check_product_lot,'You try to assign a lot which is not from the same product',['prodlot_id'])]

    def _default_company_id(self, cr, uid, context=None):
        company_id = self.pool.get('res.company')._company_default_get(cr, uid, 'stock.move', context=context)
        return context.get('company_id', company_id)

    def _default_location_source(self, cr, uid, context=None):
        """ Gets default address of partner for source location
        @return: Address id or False
        """
        #        mod_obj = self.pool.get('ir.model.data')
        #        picking_type = context.get('picking_type')
        #        location_id = False
        #
        #        if context is None:
        #            context = {}
        #        if context.get('move_line', []):
        #            try:
        #                location_id = context['move_line'][0][2]['location_id']
        #            except:
        #                pass
        #        elif context.get('address_in_id', False):
        #            part_obj_add = self.pool.get('res.partner.address').browse(cr, uid, context['address_in_id'], context=context)
        #            if part_obj_add.partner_id:
        #                location_id = part_obj_add.partner_id.property_stock_supplier.id
        #        else:
        #            location_xml_id = False
        #            if picking_type == 'in':
        #                location_xml_id = 'stock_location_suppliers'
        #            elif picking_type == 'out':
        #                location_xml_id = 'stock_location_stock'
        #            if location_xml_id:
        #                location_model, location_id = mod_obj.get_object_reference(cr, uid, 'stock', location_xml_id)
        #
        if context.get('location_id', False):
            location_id = context['location_id']
        else:
            location_id = False

        return location_id

    def _default_location_destination(self, cr, uid, context=None):
        """ Gets default address of partner for destination location
        @return: Address id or False
        """
        #        mod_obj = self.pool.get('ir.model.data')
        #        picking_type = context.get('picking_type')
        #        location_id = False
        #
        #        if context is None:
        #            context = {}
        #        if context.get('move_line', []):
        #            if context['move_line'][0]:
        #                if isinstance(context['move_line'][0], (tuple, list)):
        #                    location_id = context['move_line'][0][2] and context['move_line'][0][2].get('location_dest_id',False)
        #                else:
        #                    move_list = self.pool.get('stock.move').read(cr, uid, context['move_line'][0], ['location_dest_id'])
        #                    location_id = move_list and move_list['location_dest_id'][0] or False
        #        elif context.get('address_out_id', False):
        #            property_out = self.pool.get('res.partner.address').browse(cr, uid, context['address_out_id'], context).partner_id.property_stock_customer
        #            location_id = property_out and property_out.id or False
        #        else:
        #            location_xml_id = False
        #            if picking_type == 'in':
        #                location_xml_id = 'stock_location_stock'
        #            elif picking_type == 'out':
        #                location_xml_id = 'stock_location_customers'
        #            if location_xml_id:
        #                location_model, location_id = mod_obj.get_object_reference(cr, uid, 'stock', location_xml_id)
        #

        if context.get('location_dest_id', False):
            location_id = context['location_dest_id']
        else:
            location_id = False
        return location_id




    _defaults = {
        'name': lambda self, cr, uid, context: '/',
        'state': 'draft',
        'zero_quantity': lambda self, cr, uid, c: c.get('zero_quantity', False),
        'product_qty': lambda self, cr, uid, c: (1.0, 0.0)[c.get('zero_quantity', False)],
        'auto_price': lambda self, cr, uid, c: c.get('auto_price', False),
        'existence': 0.0,
        'scrapped': False,
        'date': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S'),
        'company_id': _default_company_id,
        'location_id': _default_location_source,
        'location_dest_id': _default_location_destination,
    }

    def _get_accounting_data_for_valuation(self, cr, uid, move, context=None):
        """
        Return the accounts and journal to use to post Journal Entries for the real-time
        valuation of the move.

        :param context: context dictionary that can explicitly mention the company to consider via the 'force_company' key
        :raise: osv.except_osv() is any mandatory account or journal is not defined.
        """
        product_obj = self.pool.get('product.product')
        location_obj = self.pool.get('stock.location')
        accounts = product_obj.get_product_accounts(cr, uid, move.product_id.id, context)

        acc_src = move.location_id.valuation_out_account_id and move.location_id.valuation_out_account_id.id or False
        acc_dest = move.location_dest_id.valuation_in_account_id and move.location_dest_id.valuation_in_account_id.id or False
        acc_valuation = accounts.get('property_stock_valuation_account_id', False)
        journal_id = accounts['stock_journal']

        if not acc_valuation:
            raise osv.except_osv(_('Error!'), _(
                "There is no inventory Valuation account defined on the product category: '%s'") % move.product_id.categ_id.name)

        if not acc_src and not move.location_id.usage=='internal':
            location_name=_(location_obj.name_get(cr, uid, [move.location_id.id], context)[0][1])
            raise osv.except_osv(_('Error!'), _("There is no stock output account defined for location: '%s'") % location_name)

        if not acc_dest and not move.location_dest_id.usage=='internal':
            location_dest_name=_(location_obj.name_get(cr, uid, [move.location_dest_id.id], context)[0][1])
            raise osv.except_osv(_('Error!'), _("There is no stock input account defined for location: '%s'") % location_dest_name)

        if acc_src == acc_valuation and not move.location_id.usage=='internal':
            location_name=_(location_obj.name_get(cr, uid, [move.location_id.id], context)[0][1])
            raise osv.except_osv(_('Error!'), _(
                "Output Account defined for location '%s' and Valuation account on product category '%s' are the same.") %(location_name,move.product_id.categ_id.name))

        if acc_dest == acc_valuation and not move.location_dest_id.usage=='internal':
            location_dest_name=_(location_obj.name_get(cr, uid, [move.location_dest_id.id], context)[0][1])
            raise osv.except_osv(_('Error!'), _(
                "Input Account defined for location '%s' and Valuation account on product category '%s' are the same.") %(location_dest_name,move.product_id.categ_id.name))


        if not journal_id:
            raise osv.except_osv(_('Error!'), _("There is no journal defined on the product category: '%s'") % move.product_id.categ_id.name)

        destination_cost_center = move.location_dest_id.analytic_account_id and move.location_dest_id.analytic_account_id.id or False
        origin_cost_center = move.location_id.analytic_account_id and move.location_id.analytic_account_id.id or False

        cost_subelement = accounts.get('cost_subelement', False)

        return journal_id, acc_src, acc_dest, acc_valuation, origin_cost_center, destination_cost_center, cost_subelement

    def _get_product_valuation_moves(self, cr, uid, move, context=None):
        """
        Generate the appropriate accounting moves if the product being moves is subject
        to real_time valuation tracking, and the source or destination location is
        a transit location or is outside of the company.
        """
        if move.product_id.valuation == 'real_time': # FIXME: product valuation should perhaps be a property?
            if context is None:
                context = {}
            src_company_ctx = dict(context, force_company=move.location_id.company_id.id)
            dest_company_ctx = dict(context, force_company=move.location_dest_id.company_id.id)
            account_moves = []
            # Outgoing moves (or cross-company output part)
            if move.location_id.company_id \
                and (move.location_id.usage == 'internal' and move.location_dest_id.usage != 'internal' \
                         or move.location_id.company_id != move.location_dest_id.company_id):
                journal_id, acc_src, acc_dest, acc_valuation, origin_cost_center, destination_cost_center, cost_subelement = self._get_accounting_data_for_valuation(
                    cr, uid, move, src_company_ctx)
                reference_amount, reference_currency_id = self._get_reference_accounting_values_for_valuation(cr, uid, move, src_company_ctx)
                if reference_amount: #solo si tiene importe
                    account_moves += [(journal_id, self._create_account_move_line(cr, uid, move, acc_valuation, acc_dest,
                                                                              reference_amount, reference_currency_id,
                                                                              origin_cost_center,
                                                                              destination_cost_center, cost_subelement,
                                                                              context))]

            # Incoming moves (or cross-company input part)
            if move.location_dest_id.company_id \
                and (move.location_id.usage != 'internal' and move.location_dest_id.usage in ['internal','asset'] \
                         or move.location_id.company_id != move.location_dest_id.company_id):
                journal_id, acc_src, acc_dest, acc_valuation, origin_cost_center, destination_cost_center, cost_subelement = self._get_accounting_data_for_valuation(
                    cr, uid, move, dest_company_ctx)
                reference_amount, reference_currency_id = self._get_reference_accounting_values_for_valuation(cr, uid, move, src_company_ctx)
                if reference_amount: #solo si tiene importe
                    account_moves += [(journal_id, self._create_account_move_line(cr, uid, move, acc_src, acc_valuation,
                                                                              reference_amount, reference_currency_id,
                                                                              origin_cost_center,
                                                                              destination_cost_center, cost_subelement,
                                                                              context))]

            return account_moves

    def _get_reference_accounting_values_for_valuation(self, cr, uid, move, context=None):
        """
        Return the reference amount and reference currency representing the inventory valuation for this move.
        These reference values should possibly be converted before being posted in Journals to adapt to the primary
        and secondary currencies of the relevant accounts.
        """
        product_uom_obj = self.pool.get('product.uom')

        # by default the reference currency is that of the move's company
        reference_currency_id = move.company_id.currency_id.id

        default_uom = move.product_id.uom_id.id
        qty = product_uom_obj._compute_qty(cr, uid, move.product_uom.id, move.product_qty, default_uom)

        # if product is set to average price and a specific value was entered in the picking wizard,
        # we use it
        if move.amount:
            reference_amount = move.amount
            reference_currency_id = move.price_currency_id.id or reference_currency_id
        elif move.product_id.cost_method == 'average' and move.price_unit:
            reference_amount = qty * move.price_unit
            reference_currency_id = move.price_currency_id.id or reference_currency_id
        elif not move.picking_id.move_type_id.auto_price and not move.price_unit and not move.amount:
            reference_amount = 0
        # Otherwise we default to the company's valuation price type, considering that the values of the
        # valuation field are expressed in the default currency of the move's company.
        else:
            if context is None:
                context = {}
            currency_ctx = dict(context, currency_id=move.company_id.currency_id.id)
            amount_unit = move.product_id.price_get('standard_price', context=currency_ctx)[move.product_id.id]
            reference_amount = amount_unit * qty

        return reference_amount, reference_currency_id

    def action_done(self, cr, uid, ids, context=None):
        """ Makes the move done and if all moves are done, it will finish the picking.
        @return:
        """
        picking_ids = []
        move_ids = []
        wf_service = netsvc.LocalService("workflow")
        if context is None:
            context = {}

        todo = []
        for move in self.browse(cr, uid, ids, context=context):
            if move.state == "draft":
                todo.append(move.id)
        if todo:
            self.action_confirm(cr, uid, todo, context=context)
            todo = []

        for move in self.browse(cr, uid, ids, context=context):
            if move.state in ['done', 'cancel']:
                continue
            move_ids.append(move.id)

            if move.picking_id:
                picking_ids.append(move.picking_id.id)
            if move.move_dest_id.id and (move.state != 'done'):
                self.write(cr, uid, [move.id], {'move_history_ids': [(4, move.move_dest_id.id)]})
                if move.move_dest_id.state in ('waiting', 'confirmed'):
                    self.force_assign(cr, uid, [move.move_dest_id.id], context=context)
                    if move.move_dest_id.picking_id:
                        wf_service.trg_write(uid, 'stock.picking', move.move_dest_id.picking_id.id, cr)
                    if move.move_dest_id.auto_validate:
                        self.action_done(cr, uid, [move.move_dest_id.id], context=context)

            if move.state not in ('confirmed', 'done', 'assigned'):
                todo.append(move.id)

        if todo:
            self.action_confirm(cr, uid, todo, context=context)

        self.write(cr, uid, move_ids, {'state': 'done', 'date': time.strftime('%Y-%m-%d %H:%M:%S')}, context=context)
        for _id in move_ids:
            wf_service.trg_trigger(uid, 'stock.move', _id, cr)

        for pick_id in picking_ids:
            wf_service.trg_write(uid, 'stock.picking', pick_id, cr)

        return True

    def onchange_product(self, cr, uid, ids,
                             product_id, product_uom=False,
                             location_id=False, location_dest_id=False, warehouse_id=False, context=None):
        if context is None:
            context = {}

        warehouse = self.pool.get('stock.warehouse').browse(cr, uid, warehouse_id)
        res = {'value': {'product_uom': product_uom or False,
                         'price_unit': False,
                         'location_id': False,
                         'real_time_existence': '',
                         'location_dest_id': False}}
        if not product_id:
            return res

        product = self.pool.get('product.product') \
            .browse(cr, uid, product_id)

        uom_obj = self.pool.get('product.uom')
        context.update({
                        'states': ['done'],
                        'what': ['in','out'],
                        'location': [warehouse.lot_stock_id.id]
                    })
        if not location_id:
            location_id=warehouse.lot_stock_id.id
        if not location_dest_id:
            location_dest_id=warehouse.lot_stock_id.id

        product_qty_available=self.pool.get('product.product').get_product_available(cr, uid, [product.id], context=context)[product.id]

        existence_move_uom = uom_obj._compute_qty(cr, uid, \
                                                  product.uom_id.id, product_qty_available, product.uom_id.id)

        precision = dp.get_precision('Product UoM')(cr)[1]
        existence_move_uom = self.round(existence_move_uom, precision)

        if product.uom_id:
            res['value'] = {'product_uom': product.uom_id.id,
                            'location_id': location_id,
                            'real_time_existence': str(existence_move_uom) + " " + product.uom_id.name,
                            'location_dest_id': location_dest_id}
            res['domain'] = {'product_uom':
                                 [('category_id', '=', product.uom_id.category_id.id)]}
        else:
            res['value'] = {'product_uom': False,
                            'location_id': location_id,
                            'real_time_existence': '',
                            'location_dest_id': location_dest_id}
        return res

    def unlink(self, cr, uid, ids, context=None):
        moves = self.browse(cr, uid, ids)
        for move in moves:
            if move.picking_id.company_id.stock_opening_done:
                if move.state == 'done':
                    raise osv.except_osv(_("Error!"), _('Can not delete a ' \
                                                        'done stock move'))
            super(osv.osv, self).unlink(
                cr, uid, [move.id])
        return True


df_stock_move()
#----------------------------------------------------------------------------
