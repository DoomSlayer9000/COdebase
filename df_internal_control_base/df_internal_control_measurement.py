'''
Created on July 10, 2012

@author: soporte
'''

import time
import datetime

from osv import osv, fields
from tools.translate import _


class df_internal_control_measurement(osv.osv):
    """Measurement"""

    _name = 'df.internal.control.measurement'
    _description = 'Measurement'

    def _function_get_accomplishment_date(self, cr, uid, ids, field_name, arg, context=None):
        if not len(ids):
            return {}

        res = {}
        reads = self.read(cr, uid, ids, ['date'])
        for read in reads:
            res_days = -1
            if read['date']:
                now = datetime.date.today()
                year, month, day = read['date'].split('-')
                measurement_date = datetime.date(int(year), int(month), int(day))
                res_days = (measurement_date - now).days

            if res_days > 0:
                res[read['id']] = {
                    'accomplishment_date': _('Time will over %d days') % (res_days,),
                    'rest_days': res_days
                }
            else:
                res[read['id']] = {
                    'accomplishment_date': _('Time over %d days ago') % abs(res_days,),
                    'rest_days': res_days
                }
        return res

    def _function_compute_type(self, cr, uid, ids, field_name, arg, context=None):
        if not len(ids):
            return {}

        res = dict.fromkeys(ids, False)
        reads = self.read(cr, uid, ids, ['date', 'evaluation_measurement_id'])
        for read in reads:
            res[read['id']] = self.pool.get('df.internal.control.evaluation.measurement').\
                                browse(cr, uid, read['evaluation_measurement_id'][0]).state
        return res

    def _function_get_users(self, cr, uid, ids, fields_name, arg, context=None):
        if not len(ids):
            return {}

        res = {}
        perm_read = self.perm_read(cr, uid, ids)
        for read in perm_read:
            res[read['id']] = read['create_uid'][0]
        return res

    def _function_state_measurement(self, cr, uid, ids, context=None):
        if not len(ids):
            return []
        reads = self.read(cr, uid, ids, ['date', 'evaluation_measurement_id'])
        res = []
        for read in reads:
            if read['evaluation_measurement_id']:
                eval_measu = self.pool.get('df.internal.control.evaluation.measurement').\
                                    browse(cr, uid, read['evaluation_measurement_id'][0])
                now = datetime.date.today()
                year, month, day = read['date'].split('-')
                measurement_date = datetime.date(int(year), int(month), int(day))
                if eval_measu.state == 'draft':
                    if now < measurement_date:
                        state_measurement_id = self.pool.get('df.internal.control.state.measurement').\
                                search(cr, uid, [('name', '=', 'En Proceso')])
                        res.append((read['id'], state_measurement_id[0]))
                    else:
                        state_measurement_id = self.pool.get('df.internal.control.state.measurement').\
                                search(cr, uid, [('name', '=', 'Incumplida')])
                        res.append((read['id'], state_measurement_id[0]))
                elif eval_measu.state == 'open':
                    if now < measurement_date:
                        state_measurement_id = self.pool.get('df.internal.control.state.measurement').\
                                search(cr, uid, [('name', '=', 'En Proceso')])
                        res.append((read['id'], state_measurement_id[0]))
                    else:
                        state_measurement_id = self.pool.get('df.internal.control.state.measurement').\
                                search(cr, uid, [('name', '=', 'Incumplida')])
                        res.append((read['id'], state_measurement_id[0]))
                elif eval_measu.state == 'back_to':
                    if now < measurement_date:
                        state_measurement_id = self.pool.get('df.internal.control.state.measurement').\
                                search(cr, uid, [('name', '=', 'En Proceso')])
                        res.append((read['id'], state_measurement_id[0]))
                    else:
                        state_measurement_id = self.pool.get('df.internal.control.state.measurement').\
                                search(cr, uid, [('name', '=', 'Incumplida')])
                        res.append((read['id'], state_measurement_id[0]))
                elif eval_measu.state == 'close':
                    if now < measurement_date:
                        state_measurement_id = self.pool.get('df.internal.control.state.measurement').\
                                search(cr, uid, [('name', '=', 'Cumplida')])
                        res.append((read['id'], state_measurement_id[0]))
                    else:
                        state_measurement_id = self.pool.get('df.internal.control.state.measurement').\
                                search(cr, uid, [('name', '=', 'Incumplida')])
                        res.append((read['id'], state_measurement_id[0]))
                else:
                    if now < measurement_date:
                        state_measurement_id = self.pool.get('df.internal.control.state.measurement').\
                                search(cr, uid, [('name', '=', 'Incumplida')])
                        res.append((read['id'], state_measurement_id[0]))
                    else:
                        state_measurement_id = self.pool.get('df.internal.control.state.measurement').\
                                search(cr, uid, [('name', '=', 'Incumplida')])
                        res.append((read['id'], state_measurement_id[0]))
        return res

    def _function_get_state_measurement(self, cr, uid, ids, field_name=None, arg=None, context=None):
        res = dict(self._function_state_measurement(cr, uid, ids, context=context))
        return res

    _columns = {
        'name':
            fields.char('Name', size=200, required=True),
        'description':
            fields.text('Description'),
        'date_creation':
            fields.date('Creation Date', select=True,
                        states={
                                'open': [('readonly', True)],
                                'close': [('readonly', True)],
                                'cancel': [('readonly', True)],
                                'hang': [('readonly', True)]}),
        'date':
            fields.date('Compliance Date', select=True,
                        states={
                                'open': [('readonly', True)],
                                'close': [('readonly', True)],
                                'cancel': [('readonly', True)],
                                'hang': [('readonly', True)]}),
        'responsible_id':
            fields.many2one('hr.employee', 'Responsible of Measurement',
                            states={
                                    'open': [('readonly', True)],
                                    'close': [('readonly', True)],
                                    'cancel': [('readonly', True)],
                                    'hang': [('readonly', True)]}, required=True),
        'executor_id':
            fields.many2one('hr.employee', 'Executor of Measurement',
                            states={
                                    'open': [('readonly', True)],
                                    'close': [('readonly', True)],
                                    'cancel': [('readonly', True)],
                                    'hang': [('readonly', True)]}, required=True),
        'measurement_state':
             fields.selection([('create', 'Create'),
                               ('nocreate', 'No Create')], 'Measurement State', readonly=True),
        'evaluation_measurement_id':
             fields.many2one('df.internal.control.evaluation.measurement',
                             'Evaluation Measurement', domain="[('id', '=', False)]"),
        'state':
            fields.function(_function_compute_type, string='Evaluation State',
                            type='selection',
                            selection=[('draft', 'New'),
                                       ('open', 'In process'),
                                       ('close', 'Complete'),
                                       ('cancel', 'Failed'),
                                       ('hang', 'Hanging'), ]),
        'user_id':
            fields.function(_function_get_users, string='Measurement Creator',
                            type='many2one', relation='res.users', store=True),
        'accomplishment_date':
            fields.function(_function_get_accomplishment_date,
                            string='Accomplishment Date', type='char',
                            multi='var_day'),
        'rest_days':
            fields.function(_function_get_accomplishment_date, string='Rest Days', type='integer',
                            multi='var_day'),
        'state_measurement_id':
            fields.function(_function_get_state_measurement, type='many2one', store=True,
                            string='State Measurement', relation='df.internal.control.state.measurement'),
        'nbr': fields.integer('# of Cases', readonly=True),
    }

    _defaults = {
        'date': lambda *a: time.strftime('%Y-%m-%d'),
        'date_creation': lambda *a: time.strftime('%Y-%m-%d'),
        'measurement_state': lambda *a: 'nocreate',
        'nbr': lambda *a: 1,
    }

    def onchange_same_employee(self, cr, uid, ids, responsible_id, executor_id, context=None):
        values = {}
        if responsible_id == executor_id:
            values['warning'] = {
                 'title': _('Warning'),
                 'message': _('The responsible and executor are the same person')
            }

        return values

    def create(self, cr, uid, vals, context=None):
        measure_id = super(df_internal_control_measurement, self).create(cr, uid, vals, context=context)

        if not vals.get('evaluation_measurement_id', False):
            values = {}
            values['measurement_name'] = vals['name']
            values['state'] = 'draft'
            type_rule_evaluation_id = self.pool.\
                get('df.internal.control.type.rule.evaluation').search(cr, uid, [])
            values['type_rule_evaluation_id'] = type_rule_evaluation_id[0]
            if self.__dict__['_table'] == 'df_internal_control_measurement_evaluation_subprocess':
                values['type_rule_evaluation_id'] = type_rule_evaluation_id[1]

            evaluation_id = self.pool.get('df.internal.control.evaluation.measurement').\
                                create(cr, uid, values, context=context)
            self.write(cr, uid, [measure_id], {
                                    'evaluation_measurement_id': evaluation_id,
                                    'measurement_state': 'create'}, context=context)
        return measure_id

    def write(self, cr, uid, ids, vals, context=None):
        values = vals
        values['measurement_state'] = 'create'

        res_id = super(df_internal_control_measurement, self).write(cr, uid, ids, values, context=context)
        if vals.get('name', False):
            obj_eval_id = self.browse(cr, uid, ids[0]).evaluation_measurement_id.id
            self.pool.get('df.internal.control.evaluation.measurement').write(cr,
                uid, obj_eval_id, {'measurement_name': vals['name']}, context=context)
        return res_id

    def unlink(self, cr, uid, ids, context=None):
        if len(ids):
            eval_obj = self.pool.get('df.internal.control.evaluation.measurement')
            revision_obj = self.pool.get('df.internal.control.revision.comment')

            for measurement_id in self.browse(cr, uid, ids):
                unlink_eval_id = measurement_id.evaluation_measurement_id.id
                unlink_revision_id = eval_obj.read(cr, uid, [unlink_eval_id], ['revision_comment_ids'])
                revision_obj.unlink(cr, uid, unlink_revision_id[0]['revision_comment_ids'])
                eval_obj.unlink(cr, uid, unlink_eval_id)
        return super(df_internal_control_measurement, self).unlink(cr, uid, ids, context=context)

df_internal_control_measurement()
