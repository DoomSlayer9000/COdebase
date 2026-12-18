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


class df_product_template(osv.osv):
    """
    Class purpose:
        - Solution accounting class product template of the Company 'Desoft',
          by extension class that inherits from the class of original bills 'OpenERP'.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Product Template of OpenERP.

    Inherited model:
        - product.template

    Model Fields:
        - property_account_income: { type: (property), help: (This account will be used for invoices instead of the
                                                             default one to value sales for the current product) }
        
        - property_account_expense: { type: (property), help: (This account will be used for invoices instead of the
                                                               default one to value expenses for the current product) }

    Restrictions:
        - none

    Related Views:
        - df_account_product_template_form_view_inherit1: {type : (form), inherit_id : (account.product_template_form_view), redefinition_type: (replace) }

    """
    _name = 'product.template'
    _inherit = 'product.template'
    _description = "Desoft product template solution for Cuba companies"
    _columns = {
        'property_account_income': fields.property('account.account',
            type='many2one', relation='account.account',
            string="Income Account", view_load=True,
            domain=[('type', '=', 'income')],
            help="This account will be used for invoices instead of the "
            "default one to value sales for the current product"),
        'property_account_expense': fields.property('account.account',
            type='many2one', relation='account.account',
            string="Expense Account", view_load=True,
            domain=[('type', '=', 'expense')],
            help="This account will be used for invoices instead of the "
            "default one to value expenses for the current product")
                }

df_product_template()


class df_product_category(osv.osv):
    """
    Class purpose:
        - Solution accounting class product category of the Company 'Desoft',
          by extension class that inherits from the class of original bills 'OpenERP'.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Product Category of OpenERP.

    Inherited model:
        - product.category

    Model Fields:
        - property_account_income_categ: { type: (property), help: (This account will be used for invoices to value sales for
                                                                    the current product category) }
        
        - property_account_expense_categ: { type: (property), help: (This account will be used for invoices to value expenses
                                                                    for the current product category) }

    Restrictions:
        - none

    Related Views:
        - df_account_view_category_property_form_inherit1: {type : (form), inherit_id : (account.view_category_property_form), redefinition_type: (replace) }

    """
    _name = 'product.category'
    _inherit = 'product.category'
    _description = "Desoft product category solution for Cuba companies"
    _columns = {
        'property_account_income_categ': fields.property('account.account',
            type='many2one', relation='account.account',
            string="Income Account",view_load=True,
            domain=[('type', '=', 'income')],
            help="This account will be used for invoices to value sales for "
            "the current product category"),
        'property_account_expense_categ': fields.property('account.account',
            type='many2one', relation='account.account',
            string="Expense Account",view_load=True,
            domain=[('type', '=', 'expense')],
            help="This account will be used for invoices to value expenses "
            "for the current product category")
                }

df_product_category()
