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
    "name" : "Human Resources modules installer",
    "version" : "1.0",
    "author" : "Desoft Hlg",
    'website' : '',
    "category" : "Human Resources",
    "description": 	"""
							This module is created from a decision taken 
							at the workshop held in October 2013
					""",
    "license" : "GPL-3",
    "depends" : [
                'df_hr_base',
                'df_hr',
                'df_hr_recruitment', 
				'df_hr_selection',  					
				'df_hr_job_training',
                'df_hr_holidays',
				'df_hr_subsidy',
                'df_hr_evaluation',
                'df_hr_timesheet',
                'df_hr_prepayroll',
                #estos que siguen se deben eliminar porque son modulos de integracion
                'df_hr_holidays_subsidy',
                'df_hr_holidays_timesheet',
                'df_hr_subsidy_timesheet',
                'df_payroll',
				],
    "init_xml" : [],
    "demo_xml" : [],
    "update_xml" : [
    ],
    "auto_install": False,
    "installable": True
}

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
