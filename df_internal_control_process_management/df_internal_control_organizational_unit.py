'''
Created on Jul 12, 2012

@author: adre
'''

from osv import osv, fields


class df_internal_control_organizational_unit(osv.osv):
    """Unit"""
    _name = 'df.internal.control.organizational.unit'
    _description = 'Organizational Unit'

    def _function_get_process(self, cr, uid, ids, field_name, args, context=None):
        if not ids:
            return {}

        res = {}
        reads = self.read(cr, uid, ids, ['activity_ids'])
        for read in reads:
            res[read['id']] = True if read['activity_ids'] else False
        return res

    _columns = {
        'name':
            fields.char('Name', size=300, required=True),
        'description':
            fields.text('Description'),
        'unit_process_responsible_ids':
            fields.one2many('df.internal.control.unit.process.responsible',
                            'organizational_unit_id', 'Processes'),
        'unit_subprocess_responsible_ids':
            fields.one2many('df.internal.control.unit.subprocess.responsible',
                            'organizational_unit_id', 'Subprocesses'),
        'activity_ids':
            fields.many2many('df.internal.control.activity',
                             'df_internal_control_organizational_unit_activity_rel',
                             'organizational_unit_id', 'activity_id', 'Activities'),
        'responsible_id':
            fields.many2one('hr.employee', 'Responsible', required=True,
                             domain="[('company_id', '=', company_id)]"),
        'company_id':
            fields.many2one('res.company', 'Company', required=True),
        'risk_id':
            fields.many2one('df.internal.control.risk', 'Risk'),
        'process_state':
            fields.function(_function_get_process, string='Process State', type='boolean', store={}),
    }

    def onchange_responsible(self, cr, uid, ids, company_id, context=None):
        values = {}
        if company_id:
            values = {
                'value': {
                    'responsible_id': None
                }
            }
        return values

    _sql_constraints = [('name_uniq', 'unique (name, company_id)', \
                         'The Organizational Unit must be unique per Company !'), ]

df_internal_control_organizational_unit()
