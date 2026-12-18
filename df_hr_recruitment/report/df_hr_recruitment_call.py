# -*- coding: utf-8 -*-
##############################################################################
#
#    Desoft OpenERP, Open Source Management Solution for Cuban Enterprise
#    Copyright (C) 2013- Desoft Hlg
#
#    This file is part of the df_hr_recruitment module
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
import datetime
from report import report_sxw

class df_hr_recruitment_call_rpt(report_sxw.rml_parse):
    """ Report of recruitment call """

    def __init__(self, cr, uid, name, context):
        super(df_hr_recruitment_call_rpt, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({'time': time,
                                  'get_function_list':self.get_function_list})

    def get_function_list(self,cr, uid,lista_funct=[]):
        str_list=""
        for fun in lista_funct:
            str_list+="-"+fun.name+"\n"

        if str_list == "":
            str_list="""_________________________________________
                        _________________________________________
                        _________________________________________ """

        return str_list

report_sxw.report_sxw('report.recruitment.call',
                      'df.hr.recruitment.call',
                      'df_hr_recruitment/report/df_hr_recruitment_call.rml',
                      parser=df_hr_recruitment_call_rpt)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
