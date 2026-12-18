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

import time
from datetime import datetime, date, time
from report import report_sxw


class exp_bajas_rct(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(exp_bajas_rct, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({ 
                                  })
        
     
report_sxw.report_sxw('report.exp_bajas_rct',                    #nombre del reporte
                      'hr.employee',                 #model de la cual se toman los datos del reporte 
                      'df_hr/report/df_hr_exp_bajas_rct.rml',    #direccion del reporte .rml
                      parser=exp_bajas_rct, header='internal landscape') #

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

