# -*- coding: utf-8 -*-
#
#
from osv import osv, fields

class df_hr_p4_wzd(osv.osv_memory):
	_name = 'df_hr.p4.wzd'
	_description = 'Plantilla de personal (P4)'

	_columns = {
		'contract_type': fields.many2one('hr.contract.type', 'Contract Type', required=True),
		'department_id': fields.many2one('hr.department', 'Department', help="Leave empty to get report from all departments")
	}

	def check_report(self, cr, uid, ids, context=None):
		if context is None:
			context = {}
		data = self.read(cr, uid, ids, context=context)[0]
		datas = {
             'ids': context.get('active_ids',[]),
             'model': 'hr.contract',
             'form': data
		}
		return {
			'type': 'ir.actions.report.xml',
			'report_name': 'p4',
			'datas': datas,
		}

df_hr_p4_wzd()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
