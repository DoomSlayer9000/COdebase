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
import netsvc
import time
from datetime import datetime
import decimal_precision as dp
from lxml import etree
from string import join

class account_asset_category(osv.osv):
    '''
    Solution of the Company 'Desoft' to extension the category the asset class through \
    the inheritance extension to the original class whit name account.asset.category \
    developed in 'OpenERP'.Is added an important attribute to the sale the asset.

    The added fields: \
        -- account_income_sale_id: The field with name "Account income of sale asset" \
         is the relation many2one with class account.account for specify the \
         income account when this is carried the movement low sale of asset \
         if this is performed for a higher price that current value.
        -- account_expense_sale_id:The field with name "Account expense of sale asset" \
         is the relation many2one with class account.account for specify the \
         expense account when this is carried the movement low sale of asset \
         if this is performed for a lower price that current value.
        -- account_provisions_id: The field with name "Account provisions for investment" \
         is the relation many2one with class account.account for specify the account \
         used in the sale of assets, which affect the current value of the asset.
        -- income_indicator_id: The field with name "Income indicator" \
         is the relation many2one with class df.indicator for specify \
         the income indication when this is carried the movement low sale of asset \
         if this is performed for a higher price that current value.
        -- outcome_indicator_id: The field with name "Outcome indicator " \
         is the relation many2one with class df.indicator for specify \
         the outcome indication when this is carried the movement low sale of asset \
         if this is performed for a lower price that current value.
    '''
    _name = "account.asset.category"
    _description = "Asset category"
    _inherit = 'account.asset.category'
    _columns = {
        'account_income_sale_id': fields.many2one('account.account', 'Account income of sale asset',
                                               domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'account_provisions_id': fields.many2one('account.account', 'Account provisions for investments',
                                               domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]",
                                               help='If the product has not configured this account this is for the sale of assets will be used. Generally you should put the Lease provisions account for investment, but if the sale is not planned or budgeted to be made ​​by a company must use the account Obligations with the state budget.'),
        'account_expense_sale_id': fields.many2one('account.account', 'Account expense of sale asset',
                                               domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]"),
        'income_indicator_id': fields.many2one('df.indicator', \
                                        'Income indicator',
                                        help='Indicator that was affected for income in the sale asset', \
                                        domain="[('income','=',True),('type','=','normal')]"),
        'outcome_indicator_id': fields.many2one('df.indicator', \
                                        'Outcome indicator',
                                        help='Indicator that was affected for expense in the sale asset', \
                                        domain="[('outcome','=',True),('type','=','normal')]"),
    }

account_asset_category()

class product_product(osv.osv):

    '''
    Solution of the Company 'Desoft' to extension the category the asset class through \
    the inheritance extension to the original class whit name account.asset.category \
    developed in 'OpenERP'.Is added an important attribute to the sale the asset.

    The added fields: \
        -- account_provisions_id: The field with name "Account provisions for investment" \
         is the relation many2one with class account.account for specify the account \
         used in the sale of assets, which affect the current value of the asset.
        -- income_indicator_id: The field with name "Income indicator" \
         is the relation many2one with class df.indicator for specify \
         the income indication when this is carried the movement low sale of asset \
         if this is performed for a higher price that current value.
        -- outcome_indicator_id: The field with name "Outcome indicator " \
         is the relation many2one with class df.indicator for specify \
         the outcome indication when this is carried the movement low sale of asset \
         if this is performed for a lower price that current value.
    '''
    _name = 'product.product'
    _inherit = 'product.product'
    _description = "Product"

    _columns = {
        'asset_income_indicator_id': fields.many2one('df.indicator', \
                                        'Income indicator',
                                        help='Indicator that was affected for income in the sale asset', \
                                        domain="[('income','=',True),('type','=','normal')]"),
        'asset_outcome_indicator_id': fields.many2one('df.indicator', \
                                        'Outcome indicator',
                                        help='Indicator that was affected for expense in the sale asset', \
                                        domain="[('outcome','=',True),('type','=','normal')]"),
        'account_provisions_id': fields.many2one('account.account', 'Account provisions for investments',
                                               domain="[('type', 'not in', ('view','receivable','payable','liquidity','result')),('company_id', '=',company_id)]",
                                               help='This account is used in the sale of assets generally must put the account of Lease provisions for investment, but if the sale is not planned or to be performed by a budgeted company should use account Obligations to the state budget.'),
    }

product_product()

class df_asset_move(osv.osv):
    '''
     Solution for extend the movement class of asset through \
     of inheritance extension the original class with name \
     df.asset.move developed in the module df_asset. Is \
     added an important attribute to the sale the asset.

     The added fields:
        -- invoice_state: Is the selection attribute to control the status \
        this movement low sale, which specifies whether billed and \
        pay the low for sale. The allowed values are: \
        Not Applicable to other types of movement,\
        To Be Invoiced for when you are waiting for the billing,\
        Invoiced to when billed,\
        Invoiced Cancel when the invoice is canceled and\
        Paid for and when the invoice is paid.
    '''
    _name = 'df.asset.move'
    _inherit = 'df.asset.move'
    _description = "Asset Move"
    _log_create = False

    _columns = {
        'invoice_state': fields.selection([
            ("invoiced_cancel", "Invoiced Cancel"),
            ("paid", "Paid"),
            ("invoiced", "Invoiced"),
            ("2binvoiced", "To Be Invoiced"),
            ("none", "Not Applicable")], "Invoice Control",
            select=True, readonly=True),
    }
    _defaults = {
        'invoice_state': 'none',
    }

    def operation_sale(self, cr, uid, ids, context=None):
        '''
        This function operation_sale: Is used to extend the operation_sale method \
        of the parent class and add the To Be Invoiced status\
        to movements low sale of assets.
          low movements from the sale.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of object ID,
        @param context: context arguments, like lang, time zone
        @return:  returns a list that contains the ids the movements.
        '''

        created_move_ids = super(df_asset_move, self).operation_sale(cr, uid, ids, context)
        for move in self.browse(cr, uid, ids, context=context):
            self.write(cr, uid, move.id, {'invoice_state':'2binvoiced'}, context)
        return created_move_ids

    def fields_view_get(self, cr, uid, view_id=None, view_type=False,
                        context=None, toolbar=False, submenu=False):
        '''
        This function fields_view_get: Is used to extend base method \
        fields_view_get of OpenERP, with purpose to show a message \
        in the view the model df.asset.move when has not been invoiced \
        a movement low sale.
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
        if context is None:
            context = {}
        context['view_mode'] = True
        res = super(df_asset_move, self).fields_view_get(cr, uid,
                                                              view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
        # Get all the movements low sale uninvoiced,
        # if there are then the message will be shown in the view.
        asset_move_id = self.search(cr, uid, [('invoice_state','=','2binvoiced')])
        if asset_move_id:
            ctx = context.copy()
            message = _("Existen movimientos de venta de activos sin facturar.")
            self.log(cr, uid, asset_move_id[0], message, context=ctx)
        return res
df_asset_move()





