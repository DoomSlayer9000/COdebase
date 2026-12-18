# -*- coding: utf-8 -*-
#
#
from osv import osv, fields

class df_hr_p1_wzd(osv.osv_memory):
	_name = 'df_hr.p1.wzd'
	_description = 'Propuesta de plantilla (P1)'

	def check_report(self, cr, uid, ids, context=None):
		return {
			'type': 'ir.actions.report.xml',
			'report_name': 'p1'
		}

df_hr_p1_wzd()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
