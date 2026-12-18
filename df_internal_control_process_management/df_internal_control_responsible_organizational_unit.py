'''
Created on July 10, 2012

@author: soporte
'''
import tools

from osv import osv, fields


class df_internal_control_responsible_organizational_unit(osv.osv):
    """Responsible for Organizational Unit"""
    _name = "df.internal.control.responsible.organizational.unit"
    _description = "Responsible for Organizational Unit"
    _auto = False
    _columns = {
        'name':
            fields.char('Organizational Unit', size=100, readonly=True),
        'company_id':
            fields.many2one('res.company', 'Company',
                            readonly=True),
        'responsible_id':
            fields.many2one('hr.employee', 'Responsible', readonly=True),
        }

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'df_internal_control_responsible_organizational_unit')
        cr.execute("""
             create or replace view df_internal_control_responsible_organizational_unit as (
                  select orgaunit.id as id,
                     orgaunit.name as name,
                     orgaunit.company_id as company_id,
                     orgaunit.responsible_id as responsible_id
                 from df_internal_control_organizational_unit as orgaunit
                 left join res_company as comp on (orgaunit.company_id=comp.id)
                 left join hr_employee as respon on (orgaunit.responsible_id=respon.id)
         )""")

df_internal_control_responsible_organizational_unit()
