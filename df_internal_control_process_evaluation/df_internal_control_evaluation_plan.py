'''
Created on July 10, 2012

@author: soporte
'''

import time

from osv import osv, fields

from ..df_internal_control_base.df_upper_tools import upper


class df_internal_control_evaluation_plan(osv.osv):
    """Evaluation Plan"""
    _name = 'df.internal.control.evaluation.plan'
    _inherit = 'df.internal.control.evaluation.plan'
    _description = 'Evaluation Plan'

    def _function_scale_average(self, cr, uid, ids, context=None):
        if not len(ids):
            return []

        res = []
        reads = self.read(cr, uid, ids, ['evaluation_subprocess_ids'])

        for read in reads:
            eval_subprocess_ids = read['evaluation_subprocess_ids']
            eval_reads = self.pool.get('df.internal.control.evaluation.subprocess').\
                                        read(cr, uid, eval_subprocess_ids, ['invalidated_id'])
            bad_manifestation_found = False

            if not len(eval_subprocess_ids):
                res.append((read['id'], 2))

            for eval_read in eval_reads:
                if eval_read.get('invalidated_id', False):
                    res.append((read['id'], 2))
                    bad_manifestation_found = True
                    break

            if not bad_manifestation_found:
                eval_subprocess_obj = self.pool.get('df.internal.control.evaluation.subprocess').\
                                                browse(cr, uid, eval_subprocess_ids)
                if len(eval_subprocess_obj):
                    eval_result_sum = 0
                    for eval_subprocess in eval_subprocess_obj:
                        eval_result_sum += eval_subprocess.result_total
                        res.append((read['id'], eval_result_sum / 100))
        return res

    def _function_get_type_evaluation(self, cr, uid, ids, field_name=None,
                                                        arg=None, context=None):
        res = {}
        result_values = dict(self._function_scale_average(cr, uid, ids, context=context))
        for id_result in result_values:
            type_eval_id = self.pool.get('df.internal.control.typeevaluation').\
                         search(cr, uid, [
                               ('low_rank', '<=', result_values[id_result]),
                               ('high_rank', '>=', result_values[id_result])])
            res[id_result] = type_eval_id[0]

        return res

    def _function_result(self, cr, uid, ids, context=None):
        if not len(ids):
            return []
        res = []
        reads = self.read(cr, uid, ids, ['evaluation_subprocess_ids'])
        for read in reads:
            eval_ids = read['evaluation_subprocess_ids']
            eval_result_sum = 0
            for _eval in self.pool.get('df.internal.control.evaluation.subprocess').\
                                browse(cr, uid, eval_ids):
                eval_result_sum += _eval.result_total
            res.append((read['id'], eval_result_sum / 100))
        return res

    def _function_get_result(self, cr, uid, ids, field_name, arg, context=None):
        res = self._function_result(cr, uid, ids, context=context)
        return dict(res)

    def _function_get_unit_subprocess(self, cr, uid, ids, field_name, arg, context=None):
        res = {}
        reads = self.read(cr, uid, ids, ['organizational_unit_id'], context=context)
        for read in reads:
            org_unit = self.pool.get('df.internal.control.organizational.unit').\
                                browse(cr, uid, read['organizational_unit_id'][0])
            lst_unit_subprocess = [_it.id for _it in org_unit.unit_subprocess_responsible_ids]
            res[read['id']] = str(lst_unit_subprocess)
        return res

    _columns = {
        'date_evaluation':
            fields.date('Date of Evaluation', select=True, required=True),
        'responsible_id':
            fields.many2one('hr.employee', 'Responsible of Evaluation', required=True,
                            domain="[('company_id', '=', company_id)]"),
        'evaluation_subprocess_ids':
            fields.one2many('df.internal.control.evaluation.subprocess', 'evaluation_plan_id',
                            'Evaluations subprocess', required=True, ondelete='cascade'),
        'type_evaluation_id':
            fields.function(_function_get_type_evaluation, type='many2one', store=True,
                            string='Type Evaluation', relation='df.internal.control.typeevaluation'),
        'type_evaluation_period_id':
            fields.many2one('df.internal.control.typeevaluationperiod', 'Type Evaluation Period',
                            required=True),
        'organizational_unit_id':
            fields.many2one('df.internal.control.organizational.unit', 'Organizational Unit', required=True),
        'subprocess_ids':
            fields.many2many('df.internal.control.subprocess',
                             'df_internal_control_subprocess_eval_plan_rel',
                             'evaluation_plan_id', 'subprocess_id', 'Subprocess', required=True),
        'type_evaluation_index':
            fields.related('type_evaluation_id', 'index', type='integer', string='Index'),
        'result':
            fields.function(_function_get_result, type='float', string='Evaluation Plan Result',
                            store=True, method=True),
        'company_id':
            fields.related('organizational_unit_id', 'company_id', string='Company', type='many2one',
                           relation='res.company'),
        'unit_subprocess_responsible_ids':
            fields.function(_function_get_unit_subprocess, string='Unit Subprocess', type='char')
    }

    _defaults = {
        'date_evaluation': lambda *a: time.strftime('%Y-%m-%d'),
        'type_evaluation_period_id': 1,
        'type_evaluation_id': lambda self, cr, uid, context = None:
                                    self.get_default_obj(cr, uid, context=context),
        'unit_subprocess_responsible_ids': lambda *a: '[]',
    }

#     def fields_view_get(self, cr, uid, view_id=None, view_type='form',
#                             context=None, toolbar=False, submenu=False):
#         res = super(df_internal_control_evaluation_plan, self).fields_view_get(cr, uid,
#         view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)
#
#         org_unit_obj = self.pool.get('df.internal.control.organizational.unit')
#         org_unit_obj.search(cr, uid, [])
#         print 'context ==>', context
#         print res
#         print res['fields']
#         for field in res['fields']:
#             print field
#             if field == 'organizational_unit_id':
#                 print res['fields']['organizational_unit_id']
#                 print 'context ==>', context
#
#         if view_type == 'form':
#             doc = etree.XML(res['arch'])
#             for node in doc.xpath("//field[@name='subprocess_ids']"):
#                 node.set('domain', "[('unit_subprocess_responsible_ids', 'in', [100001, 100002])]")
#             res['arch'] = etree.tostring(doc)
#         return res

    def onchange_subprocess_domain(self, cr, uid, ids, organizational_unit_id, context=None):
        values = {}
        if organizational_unit_id:
            org_unit = self.pool.get('df.internal.control.organizational.unit').\
                                    browse(cr, uid, organizational_unit_id)

            values = {
                'domain': {
                    'subprocess_ids':
                        [('unit_subprocess_responsible_ids', 'in',
                                    [iter.id for iter in org_unit.unit_subprocess_responsible_ids])],
                    'responsible_id':
                        [('company_id', '=', org_unit.company_id.id)]
                },
                'value': {
                    'unit_subprocess_ids':
                        [iter.id for iter in org_unit.unit_subprocess_responsible_ids]
                }
            }
        return values

    def write(self, cr, uid, ids, vals, context=None):
        res = super(df_internal_control_evaluation_plan, self).write(cr, uid, ids, vals, context=context)

        if vals.get('subprocess_ids', False):
            subprocess_ids = vals['subprocess_ids'][0][2]

            list_evaluation_subprocess = self.pool.get('df.internal.control.evaluation.subprocess').\
                            search(cr, uid, [('subprocess_id', 'not in', subprocess_ids),
                                             ('evaluation_plan_id.id', '=', ids[0])])

            if list_evaluation_subprocess:
                u = self.pool.get('df.internal.control.evaluation.subprocess').\
                        unlink(cr, uid, list_evaluation_subprocess, context=context)
        return res

    def get_default_obj(self, cr, uid, context=None):
        if not context:
            context = {}

        ids = self.pool.get('df.internal.control.typeevaluation').\
                    search(cr, uid, [('index', '=', 4)], context=context)
        if not ids:
            return uid
        return ids[0]

    def _check_subprocess_by_organizational_unit(self, cr, uid, ids): 
        flag = True
        for eval_plan_id in self.browse(cr, uid, ids):
            organizational_unit_id = eval_plan_id.organizational_unit_id
            for it in eval_plan_id.subprocess_ids:
                list_org_unit_ids = [iter.organizational_unit_id
                                     for iter in it.unit_subprocess_responsible_ids]
                if not organizational_unit_id in list_org_unit_ids:
                    flag = False
                    break
        return flag

    def _check_subprocess_by_evaluation_plan(self, cr, uid, ids):
        item_id = self.browse(cr, uid, ids[0])
        plan_list = self.search(cr, uid, [('id', '!=', item_id.id),
                                           ('subprocess_ids', 'in',
                                                [idx.id for idx in item_id.subprocess_ids]),
                                           ('date_evaluation', '=', item_id.date_evaluation)])

        return False if len(plan_list) else True

    def unlink(self, cr, uid, ids, context=None):
        if not context:
            context = {}

        for eval_plan_id in self.browse(cr, uid, ids):
            eval_subprocess_ids = self.pool.get('df.internal.control.evaluation.subprocess').\
                search(cr, uid, [('id', 'in', [idx.id for idx in eval_plan_id.evaluation_subprocess_ids])])

            self.pool.get('df.internal.control.evaluation.subprocess').unlink(cr, uid, eval_subprocess_ids)
        return super(df_internal_control_evaluation_plan, self).unlink(cr, uid, ids, context=context)

    _constraints = [(_check_subprocess_by_organizational_unit,
                     'There are subprocesses that not belong to this organizational unit',
                     ['organizational_unit_id', 'subprocess_ids']),
                    (_check_subprocess_by_evaluation_plan,
                     'You cannot create evaluations plans that have the same date and the same subprocess associated', []),
                    (upper._check_unique_insesitive, 'The evaluation plan must be unique !', ['name'])
                    ]

df_internal_control_evaluation_plan()
