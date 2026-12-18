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
    'name': 'Audit Trail Module',
    'version': '1.0',
    'category': 'Tools',
    'description': """
This module lets administrator track every user operation on all the objects of the system.
===========================================================================================

This module lets associate the same rule to various objects.
    """,
    'author': 'Desoft SA',
    "website": "http://www.desoft.cu",
    'depends': ['audittrail'],
    'init_xml': [],
    'update_xml': [                   
        'view/df_audittrail_log_view.xml',
        'wizard/df_audittrail_wizard_view.xml',     
        'wizard/df_audittrail_delete_register_wizard_view.xml',         
    ],
    'installable': True,
    'active': False,
    'application': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
