# -*- coding: utf-8 -*-
#
#
from osv import osv, fields

class df_hr_p2_wzd(osv.osv_memory):
	_name = 'df_hr.p2.wzd'
	_description = 'Plantilla de cargos u ocupaciones (P2)'

	def check_report(self, cr, uid, ids, context=None):
		if context is None:
			context = {}
		data = self.read(cr, uid, ids, context=context)[0]
		return {
			'type': 'ir.actions.report.xml',
			'report_name': 'df_hr.p2',
			'datas': data,
		}

df_hr_p2_wzd()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
