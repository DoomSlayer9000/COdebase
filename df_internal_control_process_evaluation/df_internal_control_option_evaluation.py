'''
Created on July 10, 2012

@author: soporte
'''

from osv import osv, fields
from tools.translate import _


class df_internal_control_option_evaluation(osv.osv):
    """Option of Evaluation"""
    _name = 'df.internal.control.option.evaluation'
    _description = 'Option of Evaluation'

    def _function_option_evaluation_ids(self, cr, uid, ids, field_name=None,
                                         arg=False, context=None):
        if not len(ids):
            return {}

        res = {}
        reads = self.read(cr, uid, ids, ['variable_evaluation_id'])
        for read in reads:
            option_evaluation_ids = self.onchange_optionevaluation(cr, uid,
                               ids, read['variable_evaluation_id'][0], context)
            res[read['id']] = option_evaluation_ids['value']['option_evaluation_ids']
        return res

    _columns = {
        'name':
            fields.char('Name', size=200, required=True),
        'description':
            fields.text('Description'),
        'variable_evaluation_id':
            fields.many2one('df.internal.control.variable.evaluation',
                            'Variable Evaluation', required=True),
        'value':
            fields.float('Value', required=True,
                         help="The value must be between 0 and 1"),
        'option_evaluation_ids':
            fields.function(_function_option_evaluation_ids, type='one2many',
                            string='Option evaluation',
                            relation='df.internal.control.option.evaluation'),
        'evaluation_weighting':
            fields.float('Relative Importance', readonly=True,
                        help="Relative Importance of the Variable Evaluation")
    }

    def write(self, cr, uid, ids, vals, context=None):
        res = super(df_internal_control_option_evaluation, self).write(cr, uid,
                                                    ids, vals, context=context)
        if vals.get('value', False):
            eval_id = self.pool.get('df.internal.control.evaluation').\
                        search(cr, uid, [('option_evaluation_id', '=', ids[0])])
            if eval_id:
                self.pool.get('df.internal.control.evaluation').\
                    write(cr, uid, eval_id, {
                             'evaluation_result': float(vals['value']) * 10})

                eval_obj = self.pool.get('df.internal.control.evaluation').\
                                browse(cr, uid, eval_id)
                for eval_item in eval_obj:
                    result = eval_item.evaluation_subprocess_id.\
                                _function_result()[0][1]
                    self.pool.get('df.internal.control.evaluation.subprocess').\
                        write(cr, uid, [eval_item.evaluation_subprocess_id.id],
                              {'result': result}, context=context)
        return res

    def unlink(self, cr, uid, ids, context=None):
        if not context:
            context = {}

        evaluation_ids = self.pool.get('df.internal.control.evaluation').\
            search(cr, uid, [('option_evaluation_id', 'in', ids)])

        if evaluation_ids:
            self.pool.get('df.internal.control.evaluation').write(cr, uid,
                                evaluation_ids, {'evaluation_result': 0.0})

            eval_subprocess_ids = self.pool.\
                    get('df.internal.control.evaluation.subprocess').\
                        search(cr, uid, [('evaluation_ids', 'in', evaluation_ids)])

            # Updating result of Evaluation Subprocess
            for eval_subprocess_id in self.pool.\
                        get('df.internal.control.evaluation.subprocess').\
                                        browse(cr, uid, eval_subprocess_ids):
                result = eval_subprocess_id._function_result()[0][1]
                self.pool.get('df.internal.control.evaluation.subprocess').\
                    write(cr, uid, eval_subprocess_ids,
                           {'result': result}, context=context)

            # Updating type_evaluation of Evaluation Plan
            eval_plan_ids = self.pool.\
                get('df.internal.control.evaluation.plan').search(cr, uid,
                    [('evaluation_subprocess_ids', 'in', eval_subprocess_ids)])

            for eval_plan_id in self.pool.\
                        get('df.internal.control.evaluation.plan').\
                            browse(cr, uid, eval_plan_ids):
                type_evaluation = eval_plan_id.\
                               _function_get_type_evaluation()[eval_plan_id.id]
                self.pool.get('df.internal.control.evaluation.plan').\
                    write(cr, uid, [eval_plan_id.id], {
                                        'type_evaluation_id': type_evaluation
                                        }, context=context)

        return super(df_internal_control_option_evaluation, self).unlink(cr,
                                                    uid, ids, context=context)

    def _check_value_exceed(self, cr, uid, ids):
        item = self.browse(cr, uid, ids[0])
        variable_obj = self.pool.\
                        get('df.internal.control.variable.evaluation').\
                            browse(cr, uid, item.variable_evaluation_id.id)

        if not item.variable_evaluation_id.id:
            return True

        option_temp_value = 0
        for option in variable_obj.option_evaluation_ids:
            if option_temp_value < option.value:
                option_temp_value = option.value

        if option_temp_value > 1:
            raise osv.except_osv(_('Advertencia'),
                                 _('El valor debe estar entre 0 y 1'))
        return True

    def onchange_optionevaluation(self, cr, uid, ids,
                                        variable_evaluation_id, context=None):
        values = {}
        variable_evaluation_obj = self.pool.\
                    get('df.internal.control.variable.evaluation').\
                        browse(cr, uid, variable_evaluation_id)
        option_evaluation_obj = self.pool.\
                                get('df.internal.control.option.evaluation')
        values['option_evaluation_ids'] = option_evaluation_obj.\
                search(cr, uid,
                   [('variable_evaluation_id', '=', variable_evaluation_id),
                    ('id', 'not in', ids)])
        values['evaluation_weighting'] = variable_evaluation_obj.weighting
        return {'value': values}

    _constraints = [(_check_value_exceed,
                     'The value must be between 0 and 1', ['value']), ]

    _sql_constraints = [('value_uniq', 'unique(value, variable_evaluation_id)',
                         'The value of option must be unique per variable'), ]

df_internal_control_option_evaluation()
