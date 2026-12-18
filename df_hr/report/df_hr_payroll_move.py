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
import datetime
from report import report_sxw

def get_other_payments(other_pay_ids):
    res = {'CIES':0.0,'MAESTRIA':0.0,'PE':0.0,'UP':0.0,'HI':0.0,'CLA':0.0,'ANTIGUEDAD':0.0,'TECNICO':0.0,'OTROS':0.0}
    for pay in other_pay_ids:
        if pay.concept_id.code == "1":
            res['CIES'] += pay.amount
        elif pay.concept_id.code == "2":
            res['HI'] += pay.amount
        elif pay.concept_id.code == "3":
            res['TECNICO'] += pay.amount
        elif pay.concept_id.code == "4" or pay.concept_id.code == "5":
            res['MAESTRIA'] += pay.amount
        elif pay.concept_id.code == "6":
            res['PE'] += pay.amount
        elif pay.concept_id.code == "7":
            res['CLA'] += pay.amount
        elif pay.concept_id.code == "8":
            res['UP'] += pay.amount
        elif pay.concept_id.code == "9":
            res['ANTIGUEDAD'] += pay.amount
        else:
            res['OTROS'] += pay.amount
    return res

class df_hr_payroll_move_rpt(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(df_hr_payroll_move_rpt, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({'time': time,
                                  'cr':cr,
                                  'uid':uid,
                                  'get_other_payments': get_other_payments,
                                  'get_next_move': self.get_next_move })
        self.logo = False # To prevent error in Windows

    def get_next_move(self, cr, uid, contract_id, move_id, context=None):
        res = {}
        payroll_mov_obj = self.pool.get('df.hr.payroll.movement')
        move_ids = payroll_mov_obj.search(cr, uid, [('contract_id','=',contract_id.id)], order='id')
        next_move = move_ids[move_ids.index(move_id)+1] if len(move_ids) > move_ids.index(move_id)+1 else None
        if next_move:
            obj = payroll_mov_obj.browse(cr, uid, next_move)
            res['PTO'] = obj.position_id
            res['DEP'] = obj.department_id
            res['HOR'] = obj.working_hours_id
            res['SCl'] = obj.salary_scale_id
            res['GRP'] = obj.salarial_group_id
            res['CAT'] = obj.occupational_cat_id
            res['SAL'] = obj.basic_salary
            res.update(get_other_payments(obj.other_payment_ids))

        return res


report_sxw.report_sxw('report.payroll.move', 'df.hr.payroll.movement', 'df_hr/report/df_hr_payroll_move.rml', parser=df_hr_payroll_move_rpt)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

