import time

from osv import osv, fields


class df_internal_control_type_rule_evaluation(osv.osv):
    """Type of Rule Evaluation"""

    _name = 'df.internal.control.type.rule.evaluation'
    _description = 'Base - Type of Rule Evaluation '
    _columns = {
        'name':
            fields.char('Type of Rule Evaluation', size=64),
        'index':
            fields.integer('Index')
    }

df_internal_control_type_rule_evaluation()


class df_internal_control_activity(osv.osv):
    """Activity"""

    _name = 'df.internal.control.activity'
    _description = 'Activity'
    _columns = {
        'name':
            fields.char('Name', size=300, required=True),
        'description':
            fields.text('Description'),
    }

df_internal_control_activity()


class df_internal_control_possiblenemanif(osv.osv):
    """Possible Negative Manifestation"""

    _name = 'df.internal.control.possiblenemanif'
    _description = 'Possible Negative Manifestation'
    _columns = {
        'name':
            fields.char('Name', size=300, required=True),
        'description':
            fields.text('Description'),
    }

df_internal_control_possiblenemanif()


class df_internal_control_subprocess(osv.osv):
    """Subprocess"""

    _name = 'df.internal.control.subprocess'
    _description = 'Subprocess'
    _columns = {
        'name':
            fields.char('Name', size=300, required=True),
        'description':
            fields.text('Description'),
    }

df_internal_control_subprocess()


class df_internal_control_risk(osv.osv):
    """Risk"""

    _name = 'df.internal.control.risk'
    _description = 'Risk'
    _columns = {
        'name':
            fields.char('Name', size=300, required=True),
        'description':
            fields.text('Description'),
    }

df_internal_control_risk()


class df_internal_control_variable_evaluation(osv.osv):
    """ Variable Evaluation"""

    _name = 'df.internal.control.variable.evaluation'
    _description = 'Variable Evaluation'
    _columns = {
        'name':
            fields.char('Name', size=300, required=True),
        'description':
            fields.text('Description'),
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess', 'Subprocess',
                            required=True),
    }

df_internal_control_variable_evaluation()


class df_internal_control_evaluation_plan(osv.osv):
    """Evaluation Plan"""

    _name = 'df.internal.control.evaluation.plan'
    _description = 'Evaluation Plan'
    _columns = {
        'name':
            fields.char('Name', size=300, required=True),
        'description':
            fields.text('Description'),
    }

df_internal_control_evaluation_plan()


class df_internal_control_evaluation_subprocess(osv.osv):
    """Evaluation Subprocess"""
    _name = 'df.internal.control.evaluation.subprocess'
    _description = 'Subprocess Evaluation'
    _columns = {
        'name':
            fields.char('Name', size=300, required=True),
        'description':
            fields.text('Description'),
    }

df_internal_control_evaluation_subprocess()


class df_internal_control_plan_evaluation_subprocess(osv.osv):
    """Plan Evaluation Subprocess"""
    _name = 'df.internal.control.plan.evaluation.subprocess'
    _description = 'Plan Evaluation Subprocess'
    _columns = {
        'name':
            fields.char('Name', size=300,
                        required=True),
        'description':
            fields.text('Description'),
    }

df_internal_control_plan_evaluation_subprocess()


class df_internal_control_objective(osv.osv):
    """Objective Parent"""
    _name = 'df.internal.control.objective'
    _description = 'Objective Parent'
    _columns = {
      'name':
            fields.char('Name', size=300, required=True),
      'description':
            fields.text('Description'),
      'compliance_date':
            fields.date('Compliance Date',
                        help="Compliance date", required=True),
    }

    _defaults = {
        'compliance_date': lambda *a: time.strftime('%Y-%m-%d')
    }

df_internal_control_objective()


class df_internal_control_operation(osv.osv):
    """Operation"""

    _name = 'df.internal.control.operation'
    _description = 'Operation'
    _columns = {
        'name':
            fields.char('Name', size=300, required=True),
        'description':
            fields.text('Description'),
    }

df_internal_control_operation()
