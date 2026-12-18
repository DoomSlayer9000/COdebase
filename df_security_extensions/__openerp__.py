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
    'name': 'df_security_extensions',
    'version': '1.0',
    'author': 'desoft',
    'category': 'Hidden',
    "website": "http://www.desoft.cu",
    "depends": ['df_base_tools'],
    "description": """ Module to extend users access control capabilities """,
    'auto_install': True,
    'js': [
        'static/src/js/boot.js',
        'static/src/js/core.js',
        'static/src/js/chrome.js',
        'static/src/js/views.js',
        'static/src/js/admin.js'
    ],
    'css': [
        'static/src/css/styles.css'
    ],
    'qweb': ['static/src/xml/template.xml'
    ]    
}
