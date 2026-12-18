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
	 'name'        : 'Comercial - CRM-Sale',
	 'version'     : '1.0',
	 'category'    : 'Comercial',
	 'description' : """ The base module to manage quotations and sales orders. """,
	 'author'      : 'Desoft',
	 'maintainer'  : '',
	 'website'     : 'http://www.desoft.cu',
	 'license'     : '',
	 'installable' : True,
	 'active'      : True,
	 'depends': [
		'df_sale',
		'df_crm',
     ],
    'images': [
     ],
	 'init_xml': [
     ],
	 'update_xml': [
		'view/df_sale_crm_view.xml',
		'wizard/df_crm_make_sale_view.xml',
     ],
	 'demo_xml': [
     ],
	 'test': [
     ],
     'auto_install': True,
     'application': False,
     
}

