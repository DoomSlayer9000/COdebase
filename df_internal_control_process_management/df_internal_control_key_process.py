'''
Created on July 10, 2012

@author: soporte
'''

from osv import osv, fields
from tools.translate import _


class df_internal_control_key_process_value(osv.osv):
    _name = 'df.internal.control.key.process.value'
    _columns = {
        'value':
            fields.float('Value',
                         help="Minimum limit to value processes and subprocesses keys"),
    }

df_internal_control_key_process_value()


class df_internal_control_key_process(osv.osv):
    """Key Process"""

    _name = 'df.internal.control.key.process'
    _description = 'Key Process'

    def _function_result_total(self, cr, uid, ids, context=None):
        if not len(ids):
            return []

        res = []
        reads = self.read(cr, uid, ids, ['key_subprocess_ids'])
        for read in reads:
            key_subp_ids = read['key_subprocess_ids']
            key_result_total = 0
            for eval_key_subp in self.pool.get('df.internal.control.key.subprocess').\
                                                    browse(cr, uid, key_subp_ids):
                key_result_total += eval_key_subp.result_total
            res.append((read['id'], key_result_total))
        return res

    def _function_get_result_total(self, cr, uid, ids, field_name, arg=False, context=None):
        res = self._function_result_total(cr, uid, ids, context=context)
        return dict(res)

    def _function_result_sum_impact(self, cr, uid, ids, context=None):
        if not len(ids):
            return []

        res = []
        reads = self.read(cr, uid, ids, ['key_subprocess_ids'])
        for read in reads:
            key_subp_ids = read['key_subprocess_ids']
            key_result_sum = 0
            for eval_key_subp in self.pool.get('df.internal.control.key.subprocess').\
                                                browse(cr, uid, key_subp_ids):
                key_result_sum += eval_key_subp.result_sum_impact
            res.append((read['id'], key_result_sum))
        return res

    def _function_get_result_sum_impact(self, cr, uid, ids, field_name, arg, context=None):
        res = self._function_result_sum_impact(cr, uid, ids, context=context)
        return dict(res)

    def _function_result_porcent_impact(self, cr, uid, ids, context=None):
        if not len(ids):
            return []

        res = []
        result_total = self._function_result_total(cr, uid, ids, context=context)
        result_sum = self._function_result_sum_impact(cr, uid, ids, context=context)

        if result_total[0][1]:
            res.append((result_sum[0][0], result_sum[0][1] / result_total[0][1] * 100))
        return res

    def _function_get_result_porcent_impact(self, cr, uid, ids, field_name, arg, context=None):
        res = self._function_result_porcent_impact(cr, uid, ids, context=context)
        return dict(res)

    def _function_get_percent(self, cr, uid, ids, context=None):
        res = {}
        key_subprocess_objs = self.pool.\
                                get('df.internal.control.key.subprocess').\
                                    browse(cr, uid, ids, context=context)
        for key_obj in key_subprocess_objs:
            res[key_obj.key_process_id.id] = True
        return res.keys()

    def _function_get_key_process_value(self, cr, uid, ids, field_name,
                                                            arg, context=None):
        res = {}
        percent_impact = 0.0
        key_process_value_id = self.pool.get('df.internal.control.key.process.value').search(cr, uid, [])[0]
        key_process_value = self.pool.get('df.internal.control.key.process.value').\
                                        browse(cr, uid, key_process_value_id).value
        reads = self.read(cr, uid, ids, ['result_porcent_impact'], context=context)

        for read in reads:
            percent_impact = read['result_porcent_impact']
            res[read['id']] = True if percent_impact >= key_process_value else False
        return res

    _columns = {
        'process_id':
            fields.many2one('df.internal.control.process', 'Process',
                            states={'create': [('readonly', True)]}, required=True),
        'key_subprocess_ids':
            fields.one2many('df.internal.control.key.subprocess',
                            'key_process_id',
                            'Key Subprocesses'),
        'is_key_process':
            fields.function(_function_get_key_process_value,
                            string='Is Key Process', type='boolean'),
        'result_total':
            fields.function(_function_get_result_total, type='float',
                            string='Total of Points',
                            store={
                                'df.internal.control.key.subprocess':
                                    (_function_get_percent, [], 20),
                                'df.internal.control.key.process':
                                    (lambda self, cr, uid, ids, context=None: ids,
                                     ['key_subprocess_ids'], 10)
                            }),
        'result_sum_impact':
            fields.function(_function_get_result_sum_impact, type='float',
                            string='Sum',
                            store={
                                'df.internal.control.key.subprocess':
                                    (_function_get_percent, [], 20),
                                'df.internal.control.key.process':
                                    (lambda self, cr, uid, ids, context=None: ids,
                                     ['key_subprocess_ids'], 10)
                            }),
        'result_porcent_impact':
            fields.function(_function_get_result_porcent_impact, type='float',
                            string='Percent (%)',
                            store={
                                'df.internal.control.key.subprocess':
                                    (_function_get_percent, [], 20),
                                'df.internal.control.key.process':
                                    (lambda self, cr, uid, ids, context=None: ids,
                                     ['key_subprocess_ids'], 10)
                            }),
        'name':
            fields.related('process_id', 'name', type='string',
                           string='Process'),
        'state':
             fields.selection([('create', 'Create'),
                               ('nocreate', 'No Create')],
                              'State', readonly=True),
    }

    _defaults = {
        'state': lambda *a: 'nocreate',
    }

    def create(self, cr, uid, vals, context=None):
        vals.update({'state': 'create'})
        res_id = super(df_internal_control_key_process, self).create(cr, uid, vals, context=context)

        if vals.get('process_id'):
            process_obj = self.pool.get('df.internal.control.process').browse(cr, uid, vals['process_id'])

            if not process_obj.subprocess_ids:
                raise osv.except_osv(_('Error'),
                                     _('The process %s not have any subprocess associated')
                                     % (process_obj.name))

            key_subprocess_obj = self.pool.get('df.internal.control.key.subprocess')
            key_subprocess_strategic_obj = self.pool.get('df.internal.control.key.subprocess.strategic')
            strategic_objectives_ids = self.pool.get('df.internal.control.objective.strategic').\
                                                        search(cr, uid, [])

            for subprocess_id in process_obj.subprocess_ids:
                key_subprocess_id = key_subprocess_obj.create(cr, uid, {'subprocess_id': subprocess_id.id,
                                                                        'key_process_id': res_id})
                for strategic_objectives_id in strategic_objectives_ids:
                    key_subprocess_strategic_obj.create(cr, uid, {
                             'objectivestrategic_id': strategic_objectives_id,
                             'key_subprocess_id': key_subprocess_id})
        return res_id

    def unlink(self, cr, uid, ids, context=None):
        reads = self.read(cr, uid, ids, ['process_id'])
        res = super(df_internal_control_key_process, self).unlink(cr, uid, ids, context=context)
        process_obj = self.pool.get('df.internal.control.process')
        for read in reads:
            state_change = process_obj.browse(cr, uid, read['process_id'][0]).state_change
            process_obj.write(cr, uid, read['process_id'][0], {'state_change': not state_change})
        return res

    _sql_constraints = [('process_uniq', 'unique (process_id)', 'The Process must be unique !')]

df_internal_control_key_process()
