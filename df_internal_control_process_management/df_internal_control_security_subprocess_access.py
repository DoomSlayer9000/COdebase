'''
Created on Sep 18, 2013

@author: adre
'''

from osv import osv, fields


class df_internal_control_security_subprocess_access(osv.osv):
    _name = 'df.internal.control.security.subprocess.access'
    _description = 'Subprocess Access'
    _order = 'user_id'

    def _function_get_subprocess_names(self, cr, uid, ids, field_name=None,
                                                    args=None, context=None):
        if not len(ids):
            return {}

        res = {}
        for idx in ids:
            subprocess_ids = self.read(cr, uid, idx, ['subprocess_ids'])['subprocess_ids']
            subprocess_list = []
            subprocess_ids_names_list = self.pool.\
                        get('df.internal.control.subprocess').\
                            read(cr, uid, subprocess_ids, ['name'])
            subprocess_name = [item['name'] for item in subprocess_ids_names_list]
            subprocess_list = ", ".join(subprocess_name)
            res[idx] = subprocess_list
        return res

    _columns = {
        'user_id':
            fields.many2one('res.users', 'User', required=True),
        'organizational_unit_id':
            fields.many2one('df.internal.control.organizational.unit',
                            'Organizational Unit', required=True),
        'subprocess_ids':
            fields.one2many('df.internal.control.subprocess',
                            'security_subprocess_access_id', 'Subprocesses'),
        'subprocess_names':
            fields.function(_function_get_subprocess_names, type='char',
                            string='Subprocesses Name')
    }

    def onchange_subprocess_domain(self, cr, uid,
                                   ids, organizational_unit_id, context=None):
        values = {}
        if organizational_unit_id:
            unit_subprocess_ids = self.pool.\
                            get('df.internal.control.organizational.unit').\
                                browse(cr, uid, organizational_unit_id).unit_subprocess_responsible_ids

            values = {
                'domain': {
                    'subprocess_ids':
                        [('unit_subprocess_responsible_ids', 'in',
                                    [iter.id for iter in unit_subprocess_ids])]
                },
                'value': {
                    'subprocess_ids': None
                }

            }
        return values

    def _check_subprocess_empty(self, cr, uid, ids):
    # TODO : check condition and return boolean accordingly
        empty = bool(len(self.browse(cr, uid, ids)[0].subprocess_ids))
        return empty

    _constraints = [(_check_subprocess_empty,
                     'Error: Subprocess fields not have any records',
                     ['subprocess_ids']),
                    ]

    _sql_constraints = [('user_org_uniq',
                         'unique (user_id, organizational_unit_id)',
                         'The User must be related by one Organizational Unit !')]

df_internal_control_security_subprocess_access()
