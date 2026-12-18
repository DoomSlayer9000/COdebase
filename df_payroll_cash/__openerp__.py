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
	'name': 'Desoft ERP Payroll- Cash',
	'version': '1.0.0',
	'author': 'Desoft',
	'maintainer': 'Desoft',
	'website': 'www.desoft.cu',
	'category': 'Human Resources/Cash',
	'description': 'Module integration to confirm salary paid.',
	'depends': [
				'df_payroll',
				'df_cash',
				'df_payment_order_treasury',
     ],
	 'init_xml': [
     ],
	 'update_xml': [
		'view/df_payroll_cash_view.xml',
		'view/df_payroll_cash_res_company_view.xml',
        'wizard/df_payroll2cash_view.xml',
        'wizard/df_finance_document_line_update1.xml'
     ],
	 'demo_xml': [
     ],
	 'test': [
     ],
	 'installable': True,
	 'active': False,
	 'auto_install': True,
	 'license': '',
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
