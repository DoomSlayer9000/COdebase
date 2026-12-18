'''
Created on July 10, 2012

@author: soporte
'''
import tools

from osv import osv, fields


class df_internal_control_responsible_process(osv.osv):
    """Responsible for Process"""
    _name = "df.internal.control.responsible.process"
    _description = "Responsible for Process"
    _auto = False
    _columns = {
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
        tools.drop_view_if_exists(cr, 'df_internal_control_responsible_process')
        cr.execute("""
             create or replace view df_internal_control_responsible_process as (
                  select unitprores.id as id,
                     process.id as process_id,
                     orgunit.id as organizationunit_id,
                     respon.id as responsible_id,
                     comp.id as company_id
                 from df_internal_control_process as process
                 inner join df_internal_control_unit_process_responsible as unitprores on (process.id=unitprores.process_id)
                 inner join df_internal_control_organizational_unit as orgunit on (orgunit.id=unitprores.organizational_unit_id)
                 inner join hr_employee as respon on (respon.id=unitprores.responsible_id)
                 left join res_company as comp on (orgunit.company_id=comp.id)

         )""")
        
df_internal_control_responsible_process()
