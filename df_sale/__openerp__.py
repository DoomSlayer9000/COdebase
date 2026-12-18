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
	 'name'        : 'Comercial - Sale',
	 'version'     : '1.0',
	 'category'    : 'Comercial',
	 'description' : """ The base module to manage quotations and sales orders. """,
	 'author'      : 'Desoft',
	 'maintainer'  : '',
	 'website'     : 'http://www.desoft.cu',
	 'license'     : '',
	 'installable' : True,
	 'active'      : False,
	 'depends': [
		'sale',
		'df_base',
		'df_invoice',
		'df_stock',
		'df_procurement',
     ],
    'images': [
     ],
	 'init_xml': [
     ],
	 'update_xml': [
			'view/df_res_partner_view.xml',
			'view/df_sale_view.xml',
			'workflow/df_sale_workflow.xml',
			'view/df_account_invoice_view.xml',
			'wizard/df_sale_invoice_advance_view.xml',
        	'view/df_sale_board_view.xml',
        	'wizard/df_sale_invoice_view.xml',
        	'wizard/df_sale_order_report_wizard.xml',
#        	'security/ir.model.access.csv',
#        	'security/df_sale_security.xml',
			'report/report_plan_sale_view.xml',
			'report/sale_report.xml',
			'data/df_sale_order_sequence.xml',
            'security/ir.model.access.csv'
#        	'demo/df_sale_demo.xml',
     ],
	 'demo_xml': [
     ],
	 'test': [
     ],
     'application': True,
     
}
