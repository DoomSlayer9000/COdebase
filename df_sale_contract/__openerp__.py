# -*- coding: utf-8 -*-
{
	 'name'        : 'Comercial - Sale-Contract',
	 'version'     : '1.0',
	 'category'    : 'Comercial',
	 'description' : """ The base module to manage contracts and sales. """,
	 'author'      : 'Desoft',
	 'maintainer'  : '',
	 'website'     : 'http://www.desoft.cu',
	 'license'     : '',
	 'depends': [
		'df_sale',
		'df_contract',
     ],
    'images': [
     ],
	 'init_xml': [
     ],
	 'update_xml': [
		'view/df_sale_contract_view.xml',
		'view/df_invoice_contract_view.xml',
		'wizard/df_sale_make_contract_view.xml',
		'wizard/df_contract_make_sale_view.xml',
		'report/report_plan_contract_sale_view.xml'
     ],
	 'demo_xml': [
     ],
	 'test': [
     ],
     'installable' : True,
     'auto_install': True,
     'application': False,
	 'active': True,
}
