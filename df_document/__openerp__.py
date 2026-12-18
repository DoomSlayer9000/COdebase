# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public Licebnse as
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
    'name': 'Documental Management',
    'version': '1.0',
    'category': 'Documental',
    'description': """
    Module to management documents.
    ================================================

    Main features:
    -------------
    
    """,
    'author': 'Desoft Ciego de Avila',
    'maintainer': 'Desoft',
    'website': 'www.cav.desoft.cu',
    'license': 'AGPL-3',
    'installable': True,
    'active': False,
    'application': True,
    'depends': [
                "df_base_web",
                "df_base",
                "document_ftp",
                "df_dynamic_model"],
    'init_xml': [],
    'update_xml': [
        #Security
        'security/ir.model.access.csv',
        'security/df_document_security.xml',
        'data/df_document_file_data.xml',
        #'wizard/view/df_document_wizard_view.xml',
        'df_document_nomenclators/view/df_document_nomenclators_view.xml',
        'df_document_nomenclators/view/df_document_nomenclators_main_menu.xml',
        'df_document_dashboard/view/df_board_documents_view.xml',
        'df_document_dashboard/view/df_dashboard_view.xml',
        'df_document_users/view/df_document_users_view.xml',
        'df_document_users/view/df_document_users_main_menu.xml',
        'view/df_document_file_view.xml', 
        'view/df_document_file_main_menu.xml',
        'report/df_document_report_view.xml',
        'workflow/ir_attachment_workflow.xml',
        ],
    'js': [
           #'static/lib/*.js',
           'static/src/js/jquery.alerts-1.1/*.js',
           'static/src/js/*.js'],
    'css': ['static/src/js/jquery.alerts-1.1/jquery.alerts.css', 
            'static/lib/themes/apple/style.css',
            'static/src/css/web_example.css'],
    'qweb': [
             'static/src/xml/template_attachment_support.xml',
             'static/src/xml/web_example.xml'],
    'demo_xml': [],
    'test': []
}
