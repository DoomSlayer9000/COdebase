# -*- coding: utf-8 -*-
from osv import fields, osv
import time
import datetime
from df_hr_prepayroll import df_hr_prepayroll

class df_hr_init_config(osv.osv_memory):
    _inherit = 'df.hr.init.config'

    def _update_contracts(self, cr, uid, *args):
        contract_ids = self.pool.get('hr.contract').search(cr,uid,[])
        reads = self.pool.get('hr.contract').read(cr,uid,contract_ids,['method_pay','schedule_pay'])
        for read in reads:
            if read['method_pay']:
                schedule_pay = read['schedule_pay']
                if read['method_pay'] == 'salaried':
                    struct_id = self.pool.get('hr.payroll.structure').search(cr,uid,[('code','=','sueldista')])[0]
                else:
                    struct_id = self.pool.get('hr.payroll.structure').search(cr,uid,[('code','=','tarifa_horaria')])[0]
                if struct_id and schedule_pay:
                    cr.execute("UPDATE hr_contract SET struct_id = %s, schedule_pay= %s  WHERE id = %s",(str(struct_id),str(schedule_pay),str(read['id']),))

    def execute(self, cr, uid, ids, context=None):
        result = super(df_hr_init_config, self).execute(cr, uid, ids, context=context)
        #Generating the current period pay
        df_hr_prepayroll.generate_current_period_pay(self, cr , uid, context=context)
        return result



df_hr_init_config()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
