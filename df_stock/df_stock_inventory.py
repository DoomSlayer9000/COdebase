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
import warning
import time
import math
import decimal_precision as dp

#--------------------------------------------------------
# Account
#--------------------------------------------------------
class df_stock_account_account(osv.osv):
    """
    Class intended to extends an account to include information about if it 
    is an stock account.
    
    Model Fields:
        - stock_account:  Boolean function that returns if the account is an 
                          stock account. Allowed return values: True or False
    
    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Account of OpenERP.

    Inherited model:
        - account.account

    Restrictions: None

    Related views: None
    
    Workflow: None
    """
    _name = 'account.account'
    _inherit = 'account.account'
    
    def _stock_account_calc(self,cr,uid,ids,name,arg,context):
        """
        Tests if an account is used as stock account

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the accounts to test
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and True or False values in each case
        """
        category_ids=self.pool.get('product.category').\
                search(cr,uid,[('id','!=',0)])
        categories=self.pool.get('product.category').\
                browse(cr,uid,category_ids)
                
        res = {}        
        for account in self.browse(cr, uid,ids):
            res[account.id] = False
            for category in categories:
                if category.property_stock_valuation_account_id.id==account.id:
                    res[account.id] = True
            
        return res
    
    def initial_balance_at(self,cr,uid,ids,date=False,context=None):
        """
        Calculates the initial balance of an account at a given date
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: id of the account to test
        @param date: date to calculates balance
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: value of balance of at that date as float
        """
        if not ids:
            return 0
        if not date:
            date=time.strftime('%Y-%m-%d')
        for account in self.browse(cr,uid,ids):
            cr.execute("SELECT sum(line.debit),\
                        sum(line.credit)\
                        FROM account_move_line AS line \
                        WHERE line.account_id="+str(account.id)+" \
                        and line.date <'"+date+"'")
            
            for debit,credit in cr.fetchall():
                if debit and credit:
                    return (debit-credit)
                elif debit:
                    return debit
                elif credit:
                    return credit
                else:
                    return 0 
            
    def final_balance_at(self,cr,uid,ids,date=False,context=None):
        """
        Calculates the final balance of an account at a given date
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: id of the account to test
        @param date: date to calculates balance
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: value of balance of at that date as float
        """
        if not ids:
            return 0
        if not date:
            date=time.strftime('%Y-%m-%d')
        for account in self.browse(cr,uid,ids):
            cr.execute("SELECT sum(line.debit),\
                        sum(line.credit)\
                        FROM account_move_line AS line \
                        WHERE line.account_id="+str(account.id)+" \
                        and line.date <='"+date+"'")
            
            for debit,credit in cr.fetchall():
                if debit and credit:
                    return (debit-credit)
                elif debit:
                    return debit
                elif credit:
                    return credit
                else:
                    return 0 
    
    def _stock_account_search(self,cr,uid,ids,name,arg,context):
        """
        Searchs for all stock accounts  
        
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the model calling the function
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: list of tuples of ids of all stock account
        """
        account_ids=self.pool.get('account.account').\
                search(cr,uid,[('id','!=',0)])
                
        accounts=self.pool.get('account.account').\
                browse(cr,uid,account_ids)
                
        category_ids=self.pool.get('product.category').\
                search(cr,uid,[('id','!=',0)])
                
        categories=self.pool.get('product.category').\
                browse(cr,uid,category_ids)
                
        used_accounts=[]
   
        for account in accounts:
            for category in categories:
                if category.property_stock_valuation_account_id.id==account.id:
                    used_accounts.append(account.id)
               
        if not used_accounts:
            return [('id', '=', 0)]
        return [('id', 'in', [x for x in used_accounts])]
    
    _columns = {
        'stock_account':
            fields.function(
                             _stock_account_calc,
                              type='boolean',
                              method=True,
                              store=False,
                              multi=False,
                              arg=None,
                              fnct_inv=None,
                              fnct_inv_arg=None,
                              fnct_search=_stock_account_search,
                              obj=None
                            )
    }
    
df_stock_account_account()
#--------------------------------------------------------


#--------------------------------------------------------
# Stock Inventory
#--------------------------------------------------------
class df_stock_inventory(osv.osv):
    """
    Class intended to extends an stock.inventory to include information 
    about lacking and surplus in real time.
    
    Model Fields:
        - warehouse_id:  many2one('stock.warehouse') Reference to the warehouse
            of the inventory.
            
        - warehouse_chief_id: related('warehouse_id','employee_id') Reference 
            to the employee who is chief of the warehouse.
            
        - employee_id: many2one('hr.employee', 'Inventories Chief') Reference 
            to the employee who is the inventories chief responsible to approve
            the inventory.
            
        - note: text('Notes') Allows to describe the inventory.
        
        - state: selection('draft','confirm','done','cancel') State of the 
            inventory for workflow purposes.
            
        - total_expected_qty: Function that sums the expected quantity of 
            each line of the inventory to get the total expected quantity.
            
        - total_mismatch_expected_qty: Function that sums the expected 
            quantity of each line that has lacking or surplus of the inventory
            to get the total mismatch expected quantity.
            
        - total_mismatch_expected_amount: Function that sums the expected 
            amount of each line that has lacking or surplus of the inventory
            to get the total mismatch expected amount.
            
        - total_counted_qty: Function that sums the counted quantity of 
            each line of the inventory to get the total counted quantity.
            
        - total_mismatch_counted_qty: Function that sums the counted 
            quantity of each line that has lacking or surplus of the inventory
            to get the total mismatch counted quantity.
            
        - total_mismatch_counted_amount: Function that sums the counted 
            amount of each line that has lacking or surplus of the inventory
            to get the total mismatch counted amount.
            
        - total_difference_qty: Function that sums the lacking or surplus 
            quantity of each line of the inventory to get the total 
            difference quantity.
         
        - total_expected_amount: Function that sums the expected amount of 
            each line of the inventory to get the total expected amount.
            
        - total_counted_amount: Function that sums the counted amount of 
            each line of the inventory to get the total counted amount.
            
        - total_difference_amount: Function that sums the lacking or surplus 
            amount of each line of the inventory to get the total 
            difference amount.
        
        - total_price_unit: Function that sums the unit price of 
            each line of the inventory to get the total unit price.
            
        - total_mismatch_price_unit: Function that sums the unit price of 
            each line that has lacking or surplus of the inventory to get 
            the total mismatch unit price.
            
            
            
    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Inventory of OpenERP.

    Inherited model:
        - stock.inventory

    Restrictions: None

    Related views:
      View:
        Name: view_inventory_tree
        Type: tree
        Redefines: stock.view_inventory_tree
        Type redefinition: replace
      View:
        Name: view_inventory_form
        Type: form
        Redefines: stock.view_inventory_form
        Type redefinition: replace
      View:
        Name: view_inventory_filter
        Type: search
        Redefines: stock.view_inventory_filter
        Type redefinition: replace
    Workflow: None
    """
    _name = "stock.inventory"
    _inherit="stock.inventory"
    _description = "Inventory"
    
    def _total_expected_quantity_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total expected quantity of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total expected quantity in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            qty=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                qty+=line.product_expected_qty
        
            res[inventory.id] = float(qty)
        return res
    
    def _total_mismatch_expected_quantity_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total mismatch expected quantity of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total mismatch expected quantity in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            qty=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                if line.product_qty-line.product_expected_qty:
                    qty+=line.product_expected_qty
        
            res[inventory.id] = float(qty)
        return res
    
    def _total_mismatch_expected_amount_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total mismatch expected amount of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total mismatch expected amount in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            qty=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                if line.product_qty-line.product_expected_qty:
                    qty+=line.product_expected_qty*line.price_unit
        
            res[inventory.id] = float(qty)
        return res
    
    def _total_expected_amount_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total expected amount of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total expected amount in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            amount=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                amount+=line.product_expected_qty*line.price_unit
        
            res[inventory.id] = float(amount)
        return res
    
    def _total_counted_quantity_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total counted quantity of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total counted quantity in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            qty=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                qty+=line.product_qty
        
            res[inventory.id] = float(qty)
        return res
    
    def _total_mismatch_counted_quantity_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total mismatch counted quantity of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total mismatch counted quantity in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            qty=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                if line.product_qty-line.product_expected_qty:
                    qty+=line.product_qty
        
            res[inventory.id] = float(qty)
        return res
    
    def _total_mismatch_counted_amount_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total mismatch counted amount of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total mismatch counted amount in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            qty=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                if line.product_qty-line.product_expected_qty:
                    qty+=line.product_qty*line.price_unit
        
            res[inventory.id] = float(qty)
        return res
    
    def _total_counted_amount_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total counted amount of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total counted amount in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            amount=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                amount+=line.product_qty*line.price_unit
        
            res[inventory.id] = float(amount)
        return res
    
    def _total_diff_quantity_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total difference quantity of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total difference quantity in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            qty=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                qty+=line.product_qty-line.product_expected_qty
        
            res[inventory.id] = float(qty)
        return res
    
    def _total_diff_amount_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total difference amount of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total difference amount in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            amount=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                amount+=(line.price_unit)*(line.product_qty-line.product_expected_qty)
        
            res[inventory.id] = float(amount)
        return res
    
    def _total_price_unit_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total unit price of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total unit price in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            price=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                price+=(line.price_unit)
        
            res[inventory.id] = float(price)
        return res
    
    def _total_mismatch_price_unit_calc(self,cr, uid, ids, name, arg, context):
        """
        Calculates the total mismatch unit price of an inventory based on its lines

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the value of total mismatch unit price in each case
        """
        res = {}
        for inventory in self.browse(cr, uid,ids):
            price=0
            line_ids = self.pool.get('stock.inventory.line').search(
                cr,uid,[('inventory_id','=',inventory.id)])
            lines = self.pool.get('stock.inventory.line').browse(
                                        cr,uid,line_ids)
            for line in lines:
                if line.product_qty-line.product_expected_qty:
                    price+=(line.price_unit)
        
            res[inventory.id] = float(price)
        return res
    
    _columns = {        
        'warehouse_id': fields.many2one('stock.warehouse', 'Warehouse',
                    required=True,
                    select=True,
                    readonly=True,
                    states={'draft':[('readonly',False)]}),
        'warehouse_chief_id': fields.related('warehouse_id',
                                         'employee_id',
                                         type='many2one',
                                         relation="hr.employee",
                                         string="Warehouse Chief",
                                         store=True,
                                         select=True,
                                         readonly=True),
        'employee_id': fields.many2one('hr.employee', 'Inventories Chief',
                    required=False,
                    select=True,
                    readonly=True,
                    states={'draft':[('readonly',False)],
                            'confirm':[('readonly',False)]},),
        'note': fields.text('Notes'),
        'state': fields.selection( (('draft', 'Draft'), ('confirm','Confirmed'), ('done', 'Done'), ('cancel','Cancelled')), 'State', readonly=True, select=True),
        'total_expected_qty': fields.function(
                                              _total_expected_quantity_calc,
                                              type='float',
                                              method=True,
                                              store=False,
                                              multi=False,
                                              arg=None,
                                              fnct_inv=None,
                                              fnct_inv_arg=None,
                                              fnct_search=None,
                                              obj=None),
        'total_mismatch_expected_qty': fields.function(
                                              _total_mismatch_expected_quantity_calc,
                                              type='float',
                                              method=True,
                                              store=False,
                                              multi=False,
                                              arg=None,
                                              fnct_inv=None,
                                              fnct_inv_arg=None,
                                              fnct_search=None,
                                              obj=None),
         'total_mismatch_expected_amount': fields.function(
                                              _total_mismatch_expected_amount_calc,
                                              type='float',
                                              method=True,
                                              store=False,
                                              multi=False,
                                              arg=None,
                                              fnct_inv=None,
                                              fnct_inv_arg=None,
                                              fnct_search=None,
                                              obj=None),
        'total_counted_qty': fields.function(
                                              _total_counted_quantity_calc,
                                              type='float',
                                              method=True,
                                              store=False,
                                              multi=False,
                                              arg=None,
                                              fnct_inv=None,
                                              fnct_inv_arg=None,
                                              fnct_search=None,
                                              obj=None),
        'total_mismatch_counted_qty': fields.function(
                                              _total_mismatch_counted_quantity_calc,
                                              type='float',
                                              method=True,
                                              store=False,
                                              multi=False,
                                              arg=None,
                                              fnct_inv=None,
                                              fnct_inv_arg=None,
                                              fnct_search=None,
                                              obj=None),
        'total_mismatch_counted_amount': fields.function(
                                              _total_mismatch_counted_amount_calc,
                                              type='float',
                                              method=True,
                                              store=False,
                                              multi=False,
                                              arg=None,
                                              fnct_inv=None,
                                              fnct_inv_arg=None,
                                              fnct_search=None,
                                              obj=None),

        'total_difference_qty': fields.function(
                                              _total_diff_quantity_calc,
                                              type='float',
                                              method=True,
                                              store=False,
                                              multi=False,
                                              arg=None,
                                              fnct_inv=None,
                                              fnct_inv_arg=None,
                                              fnct_search=None,
                                              obj=None),
        'total_expected_amount': fields.function(
                                              _total_expected_amount_calc,
                                              type='float',
                                              method=True,
                                              store=False,
                                              multi=False,
                                              arg=None,
                                              fnct_inv=None,
                                              fnct_inv_arg=None,
                                              fnct_search=None,
                                              obj=None),
        'total_counted_amount': fields.function(
                                              _total_counted_amount_calc,
                                              type='float',
                                              method=True,
                                              store=False,
                                              multi=False,
                                              arg=None,
                                              fnct_inv=None,
                                              fnct_inv_arg=None,
                                              fnct_search=None,
                                              obj=None),
        'total_difference_amount': fields.function(
                                              _total_diff_amount_calc,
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
        'total_mismatch_price_unit': fields.function(
                                              _total_mismatch_price_unit_calc,
                                              type='float',
                                              method=True,
                                              store=False,
                                              multi=False,
                                              arg=None,
                                              fnct_inv=None,
                                              fnct_inv_arg=None,
                                              fnct_search=None,
                                              obj=None),

    }
    _defaults = {
        'name':'/',
        'date': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S'),
        'state': 'draft',
        'company_id': lambda self,cr,uid,c: self.pool.get('res.company').\
                _company_default_get(cr, uid,'df.stock.inventory',context=c)
    }
    def create(self, cr, user, vals, context=None):
        """
        Create a new record for the inventory setting its name with the proper sequence.

        The values for the new record are initialized using the ``vals``
        argument, and if necessary the result of ``default_get()``.

        @param cr: database cursor
        @param user: current user id
        @type user: integer
        @param vals: field values for new record, e.g {'field_name': field_value, ...}
        @type vals: dictionary
        @param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: id of new record created
        @raise AccessError: * if user has no create rights on the requested object
                            * if user tries to bypass access rules for create on the requested object
        @raise ValidateError: if user tries to enter invalid value for a field that is not in selection
        @raise UserError: if a loop would be created in a hierarchy of objects a result of the operation (such as setting an object as its own parent)

        **Note**: The type of field values to pass in ``vals`` for relationship fields is specific.
        Please see the description of the :py:meth:`~osv.osv.osv.write` method for details about the possible values and how
        to specify them.

        """
        if ('name' not in vals) or (vals.get('name')=='/'):
            seq_obj_name =  'df.stock.inventory.seq'
            vals['name'] = 'INV'+self.pool.get('ir.sequence').get(
                                                cr, user, seq_obj_name)
        
        new_id = super(df_stock_inventory, self).create(
                                            cr, user, vals, context)
        return new_id
    
    def onchange_company(self,cr,uid,ids,company_id,warehouse_id,
                         date,lines):
        """ Rebuild all lines if company_id changes.
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param company_id: Company id
        @param warehouse_id: Warehouse id
        @param date: Date of the inventory
        @param lines: Lines of the inventory
        @return:  Dictionary of changed values
        """
        if warehouse_id:
            warehouse=self.pool.get('stock.warehouse').browse(
                                                        cr,uid,warehouse_id)
            if warehouse.company_id.id!=company_id:
                warehouse_id=0 
        return self.rebuild_lines(cr,uid,ids,warehouse_id,date,lines)
    
    def rebuild_lines(self,cr,uid,ids,
                    warehouse_id,date,lines,context=None):
        """ Rebuild all lines of the inventory, changing expected quantities 
            of products based on new warehouse_id and date. It must be called
            automatically to update data of lines if company, warehouse or 
            date changes to ensure data consistence of the inventory.
            
        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventories
        @param warehouse_id: Warehouse id
        @param date: Date of the inventory
        @param lines: Lines of the inventory
        @return:  Dictionary of changed values
        """
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang,'states': ['done'],'what': ['in','out'],'warehouse': warehouse_id})
        if date:
            context.update({'to_date': date})
                
        warehouse_chief_id=None
            
        res = {'value':{
                        'warehouse_id':warehouse_id,
                        'warehouse_chief_id': warehouse_chief_id,
                        'inventory_lines':lines
                       }
               }
        
        if warehouse_id:
            warehouse=self.pool.get('stock.warehouse')\
                .browse(cr, uid,warehouse_id)
                        
            if warehouse.employee_id:
                warehouse_chief_id=warehouse.employee_id.id
        
        if warehouse_id:
            for line in lines:
                line_data=line[2];
                product_id=line_data['product_id'];
                product_obj=self.pool.get('product.product')
                product=product_obj.browse(cr, uid,product_id)
        
                availability=product_obj.get_product_available(cr, uid, [product.id], context=context)
                product_qty_available=availability[product.id]

                product_standard_price=product.price_get('standard_price', context=context)[product.id]
        
                line_data.update({'product_expected_qty':product_qty_available,
                              'location_id':warehouse.lot_stock_id.id,
                              'price_unit':product_standard_price,
                              'product_qty':product_qty_available})

        res['value'].update(
                            {
                             'warehouse_id':warehouse_id,
                             'warehouse_chief_id':warehouse_chief_id,
                             'inventory_line_id':lines
                            })
        
        return res
    
    def copy(self, cr, uid, id, default=None, context=None):
        """
        Duplicate inventory with given id updating it with default values and setting lines to empty list and date_done to False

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
        default.update({'move_ids': [], 'date_done': False})
        return super(df_stock_inventory, self).copy(cr, uid, id, default, context=context)

    def action_done(self, cr, uid, ids, context=None):
        """ Finish the inventory
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: ids of the inventories
        @type ids: list
        @param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: True
        """
        
        if context is None:
            context = {}
        
        for inv in self.browse(cr, uid, ids, context=context):
            #verificar que exista el jefe de inventarios
            if not inv.employee_id:
                raise osv.except_osv(_("Error!"),_('Can not finish a '\
                                        'physical inventory without an '\
                                        'Inventories Chief'))
            
            date_done=time.strftime('%Y-%m-%d %H:%M:%S')
            self.write(cr, uid, [inv.id],
                       {'state':'done', 'date_done': date_done}, context=context)
            message = _("Inventory '%s' is done.") %(inv.name)
            self.log(cr, uid, inv.id, message)
            
        return True

    def action_confirm(self, cr, uid, ids, context=None):
        """ Confirm the inventory and writes its finished date
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: ids of the inventories
        @type ids: list
        @param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: True       
        """
        self.write(cr, uid, ids, {'state': 'confirm'})
            
        return True

    def action_cancel_inventory(self, cr, uid, ids, context=None):
        """ Cancels inventory
        @param cr: database cursor
        @param uid: current user id
        @type uid: integer
        @param ids: ids of the inventories
        @type ids: list
        @param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        @type context: dictionary
        @return: True       
        """
        self.write(cr, uid, ids, {'state': 'cancel'}, context=context)
        return True
    
    def unlink(self,cr,uid,ids,context=None):
        """
        Delete inventories with given ids

        @param cr: database cursor
        @param uid: current user id
        @param ids: id or list of ids
        @param context: (optional) context arguments, like lang, time zone
        @return: True
        @raise AccessError: * if user has no unlink rights on the requested object
                            * if user tries to bypass access rules for unlink on the requested object
        @raise UserError: if the record is default property for other records
        @raise UserError: if the record is in done state

        """
        inventories=self.browse(cr,uid,ids)
        for inventory in inventories:
            if inventory.state=='done':
                raise osv.except_osv(_("Error!"),_('Can not delete a '\
                                        'done physical inventory'))
            super(df_stock_inventory,self).unlink(
                            cr, uid, [inventory.id], context)
        return True
df_stock_inventory()
#--------------------------------------------------------

#--------------------------------------------------------
# Stock Inventory Line
#--------------------------------------------------------
class df_stock_inventory_line(osv.osv):
    """
    Class intended to extends an stock.inventory.line to include information 
    about lacking and surplus in real time.
    
    Model Fields:
        - auto: boolean('Autoadded') Determines if an inventory line has been
            automatically added to an inventory using a wizard, in that case 
            this field must be set on True but if it was added manually it 
            must be set on False.
            
        - account_id:  many2one('account.account') Reference to the stock 
            account of the inventory line.
            
        - product_expected_qty: float('Expected Quantity') Expected quantity 
            of the product of the inventory line, read only. 
                            
        - price_unit: float('Unit Price') Unit price of the product of the 
            inventory line, read only.
            
        - surplus: Function that returns the surplus (counted-expected > 0),
             if exists, of an inventory line.
            
        - lacking: Function that returns the lacking (counted-expected < 0),
             if exists, of an inventory line.
            
        - mismatch: Function that returns if an inventory line has lacking or
            surplus as a boolena value.
            
    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Inventory of OpenERP.

    Inherited model:
        - stock.inventory.line

    Restrictions: 
        Restiction:
            name: unique_product_location_inventory
            description: This constraint avoids repeating the same product 
            and location in two lines in the same inventory.

    Related views: None
     
    Workflow: None
    """
    _name = "stock.inventory.line"
    _inherit = "stock.inventory.line"
    _description = "Inventory Line"
    _rec_name = "inventory_id"
    
    def _surplus_calc(self,cr, uid, ids, name, arg, context):
        """
        Computes the surplus of an inventory line

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventory lines to compute
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the values of surplus in each case
        """
        res = {}
        lines = self.browse(cr,uid,ids)
        for line in lines:
            qty=line.product_qty-line.product_expected_qty
            if qty > 0:
                res[line.id] = float(qty)
            else:
                res[line.id] = 0.0
        
        return res
    
    def _lacking_calc(self,cr, uid, ids, name, arg, context):
        """
        Computes the lacking of an inventory line

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventory lines to compute
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and the values of lacking in each case
        """
        res = {}
        lines = self.browse(cr,uid,ids)
        for line in lines:
            qty=line.product_qty-line.product_expected_qty
            if qty < 0:
                res[line.id] = float(qty)
            else:
                res[line.id] = 0.0
        
        return res
    
    def _mismatch_calc(self,cr, uid, ids, name, arg, context):
        """
        Computes if an inventory line has mismatches  

        @param cr: database cursor
        @param uid: current user id
        @param ids: ids of the inventory lines to compute
        @param name: name of the function
        @param arg: argument of the function
        @param context: context arguments, like lang, time zone
        @type context: dictionary
        @return: dictionary containing all the ids as keys and True or False if there are mismatches in each case
        """
        res = {}
        lines = self.browse(cr,uid,ids)
        for line in lines:
            res[line.id] = (line.product_qty!=line.product_expected_qty)
        
        return res
    
    _columns = {
        'auto':fields.boolean('Autoadded'),
        'account_id': fields.many2one('account.account', 'Stock Account',
                    required=False,
                    select=True,
                    readonly=True,
                    states={'draft':[('readonly',False)]}),
        'product_expected_qty': fields.float('Expected Quantity',
                            digits_compute=dp.get_precision('Product UoM'),
                            readonly=True),
        'price_unit':fields.float('Unit Price',
                            digits_compute=dp.get_precision('Internal Price'),
                            readonly=True),
        'surplus': fields.function(_surplus_calc,
                                           type='float',
                                           method=True,
                                           store=False,
                                           multi=False,
                                           arg=None,
                                           fnct_inv=None,
                                           fnct_inv_arg=None,
                                           fnct_search=None,
                                           obj=None),
        'lacking': fields.function(_lacking_calc,
                                           type='float',
                                           method=True,
                                           store=False,
                                           multi=False,
                                           arg=None,
                                           fnct_inv=None,
                                           fnct_inv_arg=None,
                                           fnct_search=None,
                                           obj=None),
        'mismatch': fields.function(_mismatch_calc,
                                           type='boolean',
                                           method=True,
                                           store=False,
                                           multi=False,
                                           arg=None,
                                           fnct_inv=None,
                                           fnct_inv_arg=None,
                                           fnct_search=None,
                                           obj=None)
    }
    _defaults = {
        'auto':False
        }
    _sql_constraints = [('unique_product_location_inventory', 'unique(inventory_id,product_id,location_id)',
                         'Products can only appears once per physical inventory!')]
    
    def on_change_product_id(self,cr,uid,ids,warehouse_id,
                             product_id,to_date=False,context=None):
        """ Changes UoM and name if product_id changes.
        @param location_id: Location id
        @param product: Changed product_id
        @param uom: UoM product
        @return:  Dictionary of changed values
        """
        user = self.pool.get('res.users').browse(cr, uid, uid)
        if not context:
            context = {}
        context.update({'lang': user.context_lang,'states': ['done'],'what': ['in','out'],'warehouse': warehouse_id})
        if to_date:
            context.update({'to_date': to_date})
        
        if not warehouse_id:
            raise osv.except_osv(_('Error!'),
                    _("""In order to add lines to this inventory, 
                    you must first select a warehouse."""))
       
        if not product_id:
            return {'value': {
                              'product_id': False,
                              'location_id':False,
                              'product_expected_qty': 0.0,
                              'product_qty': 0.0,
                              'price_unit': 0.0,
                              'product_uom': False
                              }
                    }
            
        #find if product actually have properly settings
        product_obj=self.pool.get('product.product')
        product=product_obj.browse(cr, uid,product_id)
        warehouse=self.pool.get('stock.warehouse').browse(cr, uid,warehouse_id)
        availability=product_obj.get_product_available(cr, uid, [product.id], context=context)
        product_qty_available=availability[product.id]

        product_standard_price=product.price_get('standard_price', context=context)[product.id]
        
        result={
                    'product_qty':product_qty_available,
                    'location_id':warehouse.lot_stock_id.id,
                    'account_id': product.categ_id.property_stock_valuation_account_id.id,
                    'product_expected_qty':product_qty_available,
                    'price_unit':product_standard_price,
                    'product_uom': product.uom_id.id
                }
        
        return {'value': result}

df_stock_inventory_line()
#--------------------------------------------------------