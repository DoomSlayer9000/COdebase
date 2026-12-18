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
from df_hr_payroll_move import get_other_payments

class df_hr_contract_annexes_rpt(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(df_hr_contract_annexes_rpt, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({'datetime': datetime,
                                  'cr': cr,
                                  'uid': uid,
                                  'get_other_payments': get_other_payments
                                  })

report_sxw.report_sxw('report.contract_annexes', 'df.hr.payroll.movement', 'addons/df_hr/report/df_hr_contract_annexes.rml', parser=df_hr_contract_annexes_rpt, header=False)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

