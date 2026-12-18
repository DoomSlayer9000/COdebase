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


{
    'name': 'Structure Module',
    'version': '1.0',
    'author': 'desoft',
    'category': 'Structure',
    "website": "http://www.desoft.cu",
    "depends": ['base', 'base_tools', 'base_calendar', 'product', 'resource', 'df_base_web', 'df_base_tools', 'email_template'],
    "description": """ Modules for structure administration """,
    "init_xml": [
        'data/monedas_data.xml',
        'data/provincias_municipios_data.xml',
        'data/company_categories_data.xml',
        'data/partner_categories_data.xml',
        'data/company_config_data.xml',
        'data/purchase_data.xml',
        'data/product_pricelist_data.xml',
        'data/product_uom_data.xml',
    ],
    "update_xml": [
         'security/df_base_security.xml',
         'security/ir.model.access.csv',
         'view/df_currency_view.xml',
         'view/df_structure_view.xml',
         'view/df_address_view.xml',
         'view/df_resource_view.xml',
         'view/df_bank_agency_view.xml',
         'view/df_bank_account_category_view.xml',
         'view/df_bank_account_view.xml',
         'view/df_base_menu_view.xml',
         'view/df_ir_attachment_view.xml',
         'view/df_ir_traslation_view.xml',
         'view/df_user_view.xml',
         'view/df_mail.xml',
         'view/df_product_view.xml',
         'view/df_report_xml_transformation.xml',
        ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'active': False,
    'application': False,
}
