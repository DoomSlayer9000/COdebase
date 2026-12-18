# -*- coding: utf-8 -*-
##############################################################################
# @author: irabaza
#

import time
from report import report_sxw
from df_hr_p2 import is_inserted
from df_hr_p4 import get_other_payments
from datetime import datetime


class df_hr_p4_total(report_sxw.rml_parse):
	def __init__(self, cr, uid, name, context):
		super(df_hr_p4_total, self).__init__(cr, uid, name, context=context)
		self.localcontext.update({
            'time': time,
            'get_data': self.get_data
		})
		self.logo = False

	def get_data(self, form):
		department_id = form['department_id'] and form['department_id'][0] or False
		contract_obj = self.pool.get('hr.contract')
		pos_ids = self.pool.get('df.hr.position').search(self.cr, self.uid, [('is_training','=',False)])
		if not department_id:
			contract_ids = contract_obj.search(self.cr, self.uid, [('state','=','approved'),('position_id','in',pos_ids)])
		else:
			contract_ids = contract_obj.search(self.cr, self.uid, [('state','=','approved'),('position_id','in',pos_ids),('department_id','=',department_id)])

		result = []
		for contract in contract_obj.browse(self.cr, self.uid, contract_ids):
			other_payments = get_other_payments(contract)
			pos_dpto = is_inserted(contract.department_id.id, result)
			if pos_dpto == -1:
				result.append({ 'id': contract.department_id.id,
								'name': contract.department_id.name,
								'contracts': [{	'id': contract.id,
												'codigo': contract.employee_id and contract.employee_id.code or '',
												'nombre': contract.employee_id and contract.employee_id.full_name or '',
												'exp': contract.employee_id and contract.employee_id.identification_id or '',
												'nivel': contract.scholarly_level_id and contract.scholarly_level_id.code.upper() or '',
												'cargo': contract.position_id and contract.position_id.name or '',
												'categ': contract.occupational_cat_id and contract.occupational_cat_id.code or '',
												'salario': contract.wage,
												'cies_cla': other_payments.get('cies', 0.0) + other_payments.get('cla', 0.0),
												'maes_antig': other_payments.get('maes_doc', 0.0) + other_payments.get('antig', 0.0),
												'pe_tec': other_payments.get('pe', 0.0) + other_payments.get('tec', 0.0),
												'up_otros': other_payments.get('up', 0.0) + other_payments.get('otros', 0.0),
												'total': contract.total_salary,
												'alta': contract.date_start and datetime.strptime(contract.date_start,'%Y-%m-%d').strftime('%d/%m/%Y') or ''
												}]
								})
			else:
				result[pos_dpto]['contracts'].append({	'id': contract.id,
														'codigo': contract.employee_id and contract.employee_id.code or '',
														'nombre': contract.employee_id and contract.employee_id.full_name or '',
														'exp': contract.employee_id and contract.employee_id.identification_id or '',
														'nivel': contract.scholarly_level_id and contract.scholarly_level_id.code.upper() or '',
														'cargo': contract.position_id and contract.position_id.name or '',
														'categ': contract.occupational_cat_id and contract.occupational_cat_id.code or '',
														'salario': contract.wage,
														'cies_cla': other_payments.get('cies', 0.0) + other_payments.get('cla', 0.0),
														'maes_antig': other_payments.get('maes_doc', 0.0) + other_payments.get('antig', 0.0),
														'pe_tec': other_payments.get('pe', 0.0) + other_payments.get('tec', 0.0),
														'up_otros': other_payments.get('up', 0.0) + other_payments.get('otros', 0.0),
														'total': contract.total_salary,
														'alta': contract.date_start and datetime.strptime(contract.date_start,'%Y-%m-%d').strftime('%d/%m/%Y') or ''
												})
		return result


report_sxw.report_sxw('report.p4_total', 'hr.contract', 'addons/df_hr/report/df_hr_p4_total.rml', parser=df_hr_p4_total, header='internal landscape')

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
