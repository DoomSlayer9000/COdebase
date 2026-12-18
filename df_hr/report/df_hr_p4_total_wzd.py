# -*- coding: utf-8 -*-
#
#
from osv import osv, fields

class df_hr_p4_total_wzd(osv.osv_memory):
	_name = 'df_hr.p4.total.wzd'
	_description = 'Plantilla de personal (P4) (Total)'

	_columns = {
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
			'report_name': 'p4_total',
			'datas': datas,
		}

df_hr_p4_total_wzd()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
