'''
Created on July 10, 2012

@author: soporte
'''
import tools

from osv import osv, fields


class df_internal_control_responsible_subprocess(osv.osv):
    """Responsible for Subprocess"""
    _name = "df.internal.control.responsible.subprocess"
    _description = "Responsible for Subprocess"
    _auto = False
    _columns = {
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess', 'Subprocess',
                            readonly=True),
        'process_id':
            fields.many2one('df.internal.control.process', 'Process',
                            readonly=True),
        'organizationunit_id':
            fields.many2one('df.internal.control.organizational.unit', 'Organizational Unit',
                            readonly=True),
        'responsible_id':
            fields.many2one('hr.employee', 'Responsible',
                            readonly=True),
        'company_id':
            fields.many2one('res.company', 'Company',
                            readonly=True),
    }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_internal_control_responsible_subprocess')
        cr.execute("""
            create or replace view df_internal_control_responsible_subprocess as (
                  select unitsubprores.id as id,
                     subprocess.id as subprocess_id,
                     process.id as process_id,
                     orgunit.id as organizationunit_id,
                     respon.id as responsible_id,
                     comp.id as company_id
                 from df_internal_control_subprocess as subprocess
                 inner join df_internal_control_process as process on (process.id=subprocess.process_id)
                 inner join df_internal_control_unit_subprocess_responsible as unitsubprores on (subprocess.id=unitsubprores.subprocess_id)
                 inner join df_internal_control_organizational_unit as orgunit on (orgunit.id=unitsubprores.organizational_unit_id)
                 inner join hr_employee as respon on (respon.id=unitsubprores.responsible_id)
                 left join res_company as comp on (orgunit.company_id=comp.id)

         )""")

df_internal_control_responsible_subprocess()
