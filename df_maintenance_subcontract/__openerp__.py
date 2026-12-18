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
    'name' : 'Maintenance Subcontract',
    'version': '1.0',
    "category"    : 'Maintenance',
    'description': """
    Module to manage maintenance of equipment and locations. You can manage:
    * Maintenance Object Types 
    * Maintenance Object Categories
    * Maintenance Object information
    """,
    'author': 'OpenERP SA',
    'website': 'http://www.openerp.com',
    'depends': ['df_maintenance','df_contract'],
    'init_xml': [],
    'update_xml': [
           # 'security/ir.model.access.csv',  
           # 'report/view/df_maintenance_preventive_report.xml',      
           # 'wizard/view/df_maintenance_preventive_programming_view.xml',
            #'wizard/view/df_maintenance_preventive_make_do_programming_view.xml',            
            #'view/df_maintenance_preventive_template_view.xml',                                     
            'view/df_maintenance_work_order_view.xml',
           # 'view/df_res_partner_view.xml',
            'view/df_maintenance_subcontract_evaluate_supplier_view.xml',
            #'view/df_maintenance_preventive_main_menu.xml', 
            #'view/df_maintenance_preventive_board_view.xml',  
            #'wizard/view/df_maintenance_preventive_generate_order_view.xml'
    ],
   'demo_xml': [
        #   'demo/df_maintenance_preventive_demo.xml'
    ],
    'test': [
          #'test/initialize_schedule.yml',    
    ],
    'installable': True,
    'active': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
