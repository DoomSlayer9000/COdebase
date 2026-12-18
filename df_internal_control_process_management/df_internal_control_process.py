'''
Created on July 10, 2012

@author: soporte
'''
from osv import osv, fields

from ..df_internal_control_base.df_upper_tools import upper


class df_internal_control_process(osv.osv):
    """Process"""
    _name = 'df.internal.control.process'
    _description = 'Process'

    STATES = [
          ('vacancy', 'Vacancy'),
          ('occupied', 'Occupied'),
    ]

    def _function_get_subprocess_total(self, cr, uid, ids, field_name, arg, context=None):
        if not len(ids):
            return {}

        res = {}
        reads = self.read(cr, uid, ids, ['subprocess_ids'])
        for read in reads:
            res[read['id']] = len(read['subprocess_ids'])
        return res

    def _function_get_state(self, cr, uid, ids, field_name=None, arg=None, context=None):
        res = {}
        for process in self.browse(cr, uid, ids):
            key_ids = self.pool.get('df.internal.control.key.process').\
                            search(cr, uid, [('process_id', '=', process.id)])
            res[process.id] = 'occupied' if key_ids else 'vacancy'
        return res

    def _function_get_key_process_state(self, cr, uid, ids, context=None):
        res = []
        for key_process in self.pool.get('df.internal.control.key.process').browse(cr, uid, ids):
            if key_process.process_id:
                res.append(key_process.process_id.id)
        return res

    def _function_get_subprocess(self, cr, uid, ids, field_name, args, context=None):
        if not ids:
            return {}

        res = {}
        reads = self.read(cr, uid, ids, ['subprocess_ids'])
        for read in reads:
            res[read['id']] = True if read['subprocess_ids'] else False
        return res

    def _function_subprocess_get(self, cr, uid, ids, context=None):
        res = {}
        subprocesses = self.pool.get('df.internal.control.subprocess').browse(cr, uid, ids)
        for subprocess in subprocesses:
            res[subprocess.process_id.id] = True
        return res.keys()

    _columns = {
        'name':
            fields.char('Name', size=200, required=True),
        'other_name':
            fields.related('name', type='char', size=200, string='Processes', store=True),
        'description':
            fields.text('Description'),
        'subprocess_ids':
            fields.one2many('df.internal.control.subprocess', 'process_id', 'Subprocess'),
        'subprocess_total':
            fields.function(_function_get_subprocess_total, string="Subprocess Total", type="integer"),
        'unit_process_responsible_ids':
            fields.one2many('df.internal.control.unit.process.responsible',
                            'process_id', 'Unit and Responsible'),
        'state_change':
            fields.boolean('State Change'),
        'state':
            fields.function(_function_get_state, type='selection', selection=STATES, string='State',
                            store={
                                   'df.internal.control.key.process':
                                   (_function_get_key_process_state, ['process_id'], 10),
                                   'df.internal.control.process':
                                   (lambda self, cr, uid, ids, context=None: ids, ['state_change'], 10)}),
        'subprocess_state':
            fields.function(_function_get_subprocess, string='Subprocess State', type='boolean',
                            store={
                                   'df.internal.control.subprocess':
                                   (_function_subprocess_get, [], 20),
                                   'df.internal.control.process':
                                   (lambda self, cr, uid, ids, context=None: ids, ['subprocess_ids'], 10)
                            })
    }

    _defaults = {
        'state': 'vacancy',
        'state_change': False
    }

    _constraints = [(upper._check_unique_insesitive, 'The name of the Process must be unique !', ['name'])]

df_internal_control_process()
