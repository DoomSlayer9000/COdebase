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
    'name': 'Desoft Report Admin',
    'version': '1.0',
    'category': 'Reporting Tools',
    'description': """This module allows you to do administrative 
    tasks hover the existing reports.""",
    'author': 'Desoft',
    'maintainer': 'Desoft',
    'website': 'wwww.desoft.cu',
    'depends': ['df_report_base'],
    'init_xml': [],
    'update_xml': ['security/report_admin_security.xml',
                    'security/ir.model.access.csv',
                    'view/df_report_admin_view.xml',
                    'view/df_notify_config_view.xml',
                    'view/df_notify_options_view.xml',
                    'view/df_report_admin_view.xml',
                    'view/main_menu.xml',
                    'view/df_report_admin_menu.xml',
                   ],
    'demo_xml': [],
    'test': [],
    'installable': True,
    'active': False,
    'auto_install': False,
    'application': True,
    'license': '',
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
