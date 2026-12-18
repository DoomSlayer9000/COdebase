# -*- coding: utf-8 -*-
##############################################################################
# @author: irabaza
#

import time
from report import report_sxw
from df_hr_p2 import is_inserted
from datetime import datetime

def get_other_payments(contract):
	result = {'otros': 0.0}
	for record in contract.other_payment_ids:
		if record.concept_id.code == "1":
			result['cies'] = record.amount
		elif record.concept_id.code == "3":
			result['tec'] = record.amount
		elif record.concept_id.code == "4" or record.concept_id.code == "5":
			result['maes_doc'] = record.amount
		elif record.concept_id.code == "6":
			result['pe'] = record.amount
		elif record.concept_id.code == "7":
			result['cla'] = record.amount
		elif record.concept_id.code == "8":
			result['up'] = record.amount
		elif record.concept_id.code == "9":
			result['antig'] = record.amount
		else:
			result['otros'] += record.amount
	return result

class df_hr_p4(report_sxw.rml_parse):
	def __init__(self, cr, uid, name, context):
		super(df_hr_p4, self).__init__(cr, uid, name, context=context)
		self.localcontext.update({
            'time': time,
            'get_data': self.get_data
		})
		self.logo = False

	def get_data(self, form):
		contract_type_id = form['contract_type'][0]
		department_id = form['department_id'] and form['department_id'][0] or False
		contract_obj = self.pool.get('hr.contract')
		if not department_id:
			contract_ids = contract_obj.search(self.cr, self.uid, [('type_id','=',contract_type_id),('state','=','approved')])
		else:
			contract_ids = contract_obj.search(self.cr, self.uid, [('type_id','=',contract_type_id),('state','=','approved'),('department_id','=',department_id)])

		result = []
		for contract in contract_obj.browse(self.cr, self.uid, contract_ids):
			other_payments = get_other_payments(contract)
			pos_dpto = is_inserted(contract.department_id.id, result)
			if pos_dpto == -1:
				result.append({ 'id': contract.department_id.id,
								'name': contract.department_id.name,
								'contracts': [{	'id': contract.id,
												'nombre_trab': contract.employee_id and contract.employee_id.full_name or '',
												'exp_lab': contract.employee_id and contract.employee_id.identification_id or '',
												'niv_esc': contract.scholarly_level_id and contract.scholarly_level_id.code.upper() or '',
												'cargo': contract.position_id and contract.position_id.name or '',
												'categ_ocup': contract.occupational_cat_id and contract.occupational_cat_id.code or '',
												'grupo': contract.salarial_group_id and contract.salarial_group_id.name or '',
												'salario_total': contract.total_salary,
												'escala': contract.wage,
												'cies': other_payments.get('cies', 0.0),
												'cla': other_payments.get('cla', 0.0),
												'maes_doc': other_payments.get('maes_doc', 0.0),
												'antig': other_payments.get('antig', 0.0),
												'pe': other_payments.get('pe', 0.0),
												'tec': other_payments.get('tec', 0.0),
												'up': other_payments.get('up', 0.0),
												'otros': other_payments.get('otros', 0.0),
												'alta': contract.date_start and datetime.strptime(contract.date_start,'%Y-%m-%d').strftime('%d/%m/%Y') or '',
												'baja': contract.date_end and datetime.strptime(contract.date_end,'%Y-%m-%d').strftime('%d/%m/%Y') or '',
												'mot': '' #?
												}]
								})
			else:
				result[pos_dpto]['contracts'].append({	'id': contract.id,
												'nombre_trab': contract.employee_id and contract.employee_id.full_name or '',
												'exp_lab': contract.employee_id and contract.employee_id.identification_id or '',
												'niv_esc': contract.scholarly_level_id and contract.scholarly_level_id.code.upper() or '',
												'cargo': contract.position_id and contract.position_id.name or '',
												'categ_ocup': contract.occupational_cat_id and contract.occupational_cat_id.code or '',
												'grupo': contract.salarial_group_id and contract.salarial_group_id.name or '',
												'salario_total': contract.total_salary,
												'escala': contract.wage,
												'cies': other_payments.get('cies', 0.0),
												'cla': other_payments.get('cla', 0.0),
												'maes_doc': other_payments.get('maes_doc', 0.0),
												'antig': other_payments.get('antig', 0.0),
												'pe': other_payments.get('pe', 0.0),
												'tec': other_payments.get('tec', 0.0),
												'up': other_payments.get('up', 0.0),
												'otros': other_payments.get('otros', 0.0),
												'alta': contract.date_start and datetime.strptime(contract.date_start,'%Y-%m-%d').strftime('%d/%m/%Y') or '',
												'baja': contract.date_end and datetime.strptime(contract.date_end,'%Y-%m-%d').strftime('%d/%m/%Y') or '',
												'mot': '' #?
												})
		if result:
			result[len(result)-1]['last'] = True  # Marcando el ultimo elemento de la lista. Para ser usado en el rml
		return result


report_sxw.report_sxw('report.p4', 'hr.contract', 'addons/df_hr/report/df_hr_p4.rml', parser=df_hr_p4, header=False)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
