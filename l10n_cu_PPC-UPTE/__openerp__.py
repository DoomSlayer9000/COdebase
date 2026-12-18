# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (c) 2008-2010 Zikzakmedia S.L. (http://zikzakmedia.com) All Rights Reserved.
#                            Jordi Esteve <jesteve@zikzakmedia.com>
#    $Id$
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

{
    "name" : "Cuban-Accounting for Budgeted Units Special Treatment (2013)",
    "version" : "1.0",
    "author" : "Cuban Localization Team",
    'website' : '',
    "category" : "Localization/Account Charts",
    "description": """
Cuban Charts of Accounts RES-426.
=======================================

* Defines the following chart of account templates:
    * Cuban General Chart of Accounts.
* Defines templates for format accounts.
""",
    "license" : "GPL-3",
    "depends" : [],
    "init_xml" : [
		"PPC-UPTE.xml",
        "l10n_es_wizard.xml",
        "PPC-UPTE_Financial_Report.xml"
    ],
    "demo_xml" : [],
    "update_xml" : [],
    "auto_install": False,
    "installable": True,
    'images': ['images/config_chart_l10n_es.jpeg','images/l10n_es_chart.jpeg'],
}

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
