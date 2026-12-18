#!/usr/bin/env python 
# -*- coding: utf-8 -*-
'''
Created on July 10, 2012

@author: soporte
'''
from osv import osv, fields
from tools.translate import _

from ..df_internal_control_base.df_upper_tools import upper


class df_internal_control_evaluation_subprocess(osv.osv):
    """Evaluation Subprocess"""
    _name = 'df.internal.control.evaluation.subprocess'
    _inherit = 'df.internal.control.evaluation.subprocess'
    _description = 'Subprocess Evaluation'

    def _function_result(self, cr, uid, ids, context=None):
        if not len(ids):
            return []

        res = []
        reads = self.read(cr, uid, ids, ['evaluation_ids', 'invalidated_id'])
        for read in reads:
            if not read['invalidated_id']:
                eval_ids = read['evaluation_ids']
                eval_result_sum = 0
                for _eval in self.pool.get('df.internal.control.evaluation').browse(cr, uid, eval_ids):
                    eval_result_sum += _eval.evaluation_result
                res.append((read['id'], eval_result_sum))
            else:
                res.append((read['id'], 0))
        return res

    def _function_get_result(self, cr, uid, ids, field_name, arg, context=None):
        res = self._function_result(cr, uid, ids, context=context)
        return dict(res)

    def _function_total_result(self, cr, uid, ids, context=None):
        if not len(ids):
            return []

        res_result = self._function_result(cr, uid, ids, context=context)
        res = []
        reads = self.read(cr, uid, ids, ['weighting', 'invalidated_id'])
        for read in reads:
            if not read['invalidated_id']:
                weighting = read['weighting']
                eval_result_total_mult = weighting * res_result[0][1]
                res.append((read['id'], eval_result_total_mult))
            else:
                res.append((read['id'], 0))
        return res

    def _function_get_total_result(self, cr, uid, ids, field_name, arg, context=None):
        res = self._function_total_result(cr, uid, ids, context=context)
        return dict(res)

    def _function_get_type_evaluation(self, cr, uid, ids, field_name, arg, context=None):
        res = {}
        result_values = self._function_get_result(cr, uid, ids, field_name, arg, context=context)
        for id_result in result_values:
            type_eval_id = self.pool.get('df.internal.control.typeevaluation').\
                         search(cr, uid, [
                               ('low_rank', '<=', result_values[id_result]),
                               ('high_rank', '>=', result_values[id_result])])
            res[id_result] = type_eval_id[0]
        return res

    def _function_compute_selection(self, cr, uid, ids, field_name, arg, context=None):
        if not len(ids):
            return {}

        res = {}
        reads = self.read(cr, uid, ids, ['evaluation_ids'])
        for read in reads:
            if not len(read['evaluation_ids']):
                res[read['id']] = 'nocreate'
            else:
                res[read['id']] = 'create'
        return res

    _columns = {
        'evaluation_plan_id':
            fields.many2one('df.internal.control.evaluation.plan',
                            'Evaluation Plan', required=True),
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess', 'Subprocess',
                            domain="[('evaluation_plan_ids', '=', evaluation_plan_id)]", required=True),
        'evaluation_ids':
            fields.one2many('df.internal.control.evaluation',
                            'evaluation_subprocess_id', 'Evaluations',
                            required=True),
        'invalidated_id':
            fields.many2one('df.internal.control.invalidated', 'Invalidated'),
        'result':
            fields.function(_function_get_result, type='float',
                            string='Subprocess Evaluation Result', store=True,
                            method=True),
        'type_evaluation':
            fields.function(_function_get_type_evaluation, type='many2one',
                            store=True, string='Type Evaluation',
                            relation='df.internal.control.typeevaluation'),
        'type_evaluation_index':
            fields.related('type_evaluation', 'index', type='integer',
                           string='Index'),
        'state':
             fields.function(_function_compute_selection, type='selection',
                              selection=[('create', 'Create'),
                               ('nocreate', 'No Create')],
                              string='State', readonly=True),
        'weighting':
            fields.float('Weighting', required=True,
                         help='The weighting must be less than 100.'),
        'result_total':
            fields.function(_function_get_total_result, type='float',
                            string='total result', store=True,
                            method=True),
    }

    _defaults = {
         'state': lambda *a: 'nocreate',
         'type_evaluation':
                lambda self, cr, uid, context = None:
                    self.get_default_obj(cr, uid, context=context)
    }

    def get_default_obj(self, cr, uid, context=None):
        if not context:
            context = {}

        ids = self.pool.get('df.internal.control.typeevaluation').search(cr, uid, [('index', '=', 4)])
        if not ids:
            return uid
        return ids[0]

    def create(self, cr, uid, vals, context=None):
        if vals.get('invalidated_id', False):
            vals['result'] = 0
            vals['type_evaluation'] = 4
            if vals.get('evaluation_plan_id', False):
                type_evaluation_id = self.pool.get('df.internal.control.typeevaluation').\
                                                        search(cr, uid, [('index', '=', 4)])
                self.pool.get('df.internal.control.evaluation.plan').\
                    write(cr, uid, vals['evaluation_plan_id'], {
                                    'type_evaluation_id': type_evaluation_id[0], }, context=context)
            return super(df_internal_control_evaluation_subprocess, self).create(cr, uid,
                                                                                 vals, context=context)
        else:
            res_id = super(df_internal_control_evaluation_subprocess, self).create(cr, uid,
                                                                                   vals, context=context)

            eval_plan_id = self.pool.get('df.internal.control.evaluation.plan').browse(cr, uid,
                                                                               vals['evaluation_plan_id'])
            type_evaluation_id = eval_plan_id._function_get_type_evaluation()[eval_plan_id.id]
            self.pool.get('df.internal.control.evaluation.plan').write(cr, uid, [eval_plan_id.id], {
                                                                'type_evaluation_id': type_evaluation_id
                                                                }, context=context)
            return res_id

    def write(self, cr, uid, ids, vals, context=None):
        res_id = super(df_internal_control_evaluation_subprocess, self).write(cr, uid, ids, vals, context=context)
        if vals.get('invalidated_id', False):
            eval_plan_id = self.browse(cr, uid, ids[0]).evaluation_plan_id
            type_evaluation_id = self.pool.get('df.internal.control.typeevaluation').\
                                                search(cr, uid, [('index', '=', 4)])
            self.pool.get('df.internal.control.evaluation.plan').write(cr, uid, [eval_plan_id.id], {
                                                                'type_evaluation_id': type_evaluation_id[0],
                                                                }, context=context)
        elif not vals.get('invalidated_id', False):  # and vals.get('type_evaluation') is not 4:
            eval_plan_id = self.browse(cr, uid, ids[0]).evaluation_plan_id
            type_evaluation_id = eval_plan_id.\
                            _function_get_type_evaluation()[eval_plan_id.id]
            self.pool.get('df.internal.control.evaluation.plan').write(cr, uid,
                        [eval_plan_id.id], {
                                    'type_evaluation_id': type_evaluation_id}, context=context)
        return res_id

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        eval_plan_list = []
        for eval_subprocess_id in self.browse(cr, uid, ids):
            evaluation_ids = self.pool.get('df.internal.control.evaluation').\
                    search(cr, uid, [('id', 'in', [idx.id for idx in eval_subprocess_id.evaluation_ids])])
            self.pool.get('df.internal.control.evaluation').unlink(cr, uid, evaluation_ids)
            eval_plan_list.append(eval_subprocess_id.evaluation_plan_id)

        res = super(df_internal_control_evaluation_subprocess, self).unlink(cr, uid, ids, context=context)

        for eval_plan in eval_plan_list:
            type_evaluation_id = eval_plan._function_get_type_evaluation()[eval_plan.id]
            self.pool.get('df.internal.control.evaluation.plan').write(cr, uid, [eval_plan.id], {
                                                             'type_evaluation_id': type_evaluation_id
                                                             }, context=context)
        return res

    def _check_plan_integrity(self, cr, uid, ids):
        for item in self.browse(cr, uid, ids):
            subprocess_list = [iter.id for iter in item.evaluation_plan_id.subprocess_ids]
            if item.subprocess_id.id not in subprocess_list:
                raise osv.except_osv(_('Error'),
                                     _('The Subprocess (%s) do not belong to the Evaluation Plan  (%s)')
                                     % (item.subprocess_id.name, item.evaluation_plan_id.name))
        return True

    def _check_evaluation_integrity(self, cr, uid, ids):
        item = self.browse(cr, uid, ids[0])
        for evaluation_id in item.evaluation_ids:
            if item.subprocess_id.id != evaluation_id.variable_evaluation_id.subprocess_id.id:
                raise osv.except_osv(_('Error'),
                                     _('The Evaluation Variable (%s) do not belong to the Subprocess (%s)')
                                          % (evaluation_id.variable_evaluation_id.name,
                                             item.subprocess_id.name))
        return True

    def _check_weighting(self, cr, uid, ids):
        reads = self.read(cr, uid, ids, ['weighting', 'evaluation_plan_id', 'subprocess_id'])
        for read in reads:
            weighting = read['weighting']
            if weighting > 100 or weighting < 0:
                return False

            process_id = self.pool.get('df.internal.control.process').search(cr, uid,
                                                    [('subprocess_ids', 'in', read['subprocess_id'][0])])
            process_obj = self.pool.get('df.internal.control.process').browse(cr, uid, process_id[0])
            # Subprocesses with same parent process
            equals_subprocess_ids = process_obj.subprocess_ids
            # Subprocesses of Plan Evaluation
            plan_subprocess_ids = self.pool.get('df.internal.control.evaluation.plan').\
                                            browse(cr, uid, read['evaluation_plan_id'][0]).subprocess_ids
            lst_subprocess_ids = [_sub.id for _sub in plan_subprocess_ids]
            # Subprocesses with same parent process in the same Plan Evaluation
            lst_subprocess = [subprocess.id for subprocess in equals_subprocess_ids
                                            if subprocess.id in lst_subprocess_ids]
            evalution_subprocess_ids = self.search(cr, uid, [('subprocess_id', 'in', lst_subprocess)])
            print evalution_subprocess_ids

            weighting_sum = 0
            for eval_subprocess in self.browse(cr, uid, evalution_subprocess_ids):
                weighting_sum += eval_subprocess.weighting

            print weighting, weighting_sum
            if weighting_sum > 100:
                return False
        return True

    _constraints = [(_check_weighting, 'The sum of all weightings of the subprocess for each \
                                    evaluation plan must be less or equal than 100',
                     ['weighting']),
                    (_check_plan_integrity, 'Error: Integrity Message',
                     ['evaluation_plan_id', 'subprocess_id']),
                    (_check_evaluation_integrity, 'Error: Integrity Message',
                     ['subprocess_id', 'evaluation_ids']),
                    (upper._check_unique_insesitive,
                     'The evaluation subprocess must be unique !',
                     ['name'])]

    _sql_constraints = [('name_uniq', 'unique (name)',
                         'The evaluation subprocess must be unique !'),
                        ('subprocess_uniq', 'unique (evaluation_plan_id, subprocess_id)',
                         'You cannot create this record because the Evaluation Plan and'
                         'the Subprocess selected there are associates to another Evaluation Subprocess!')
                        ]
df_internal_control_evaluation_subprocess()
