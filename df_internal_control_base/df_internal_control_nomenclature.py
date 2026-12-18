from osv import osv, fields


class df_internal_control_state_measurement(osv.osv):
    """State Measurement"""

    _name = 'df.internal.control.state.measurement'
    _description = 'Measurement - State Measurement '
    _columns = {
        'name':
            fields.char('State Measurement', size=64),
        'index':
            fields.integer('Index')
    }

df_internal_control_state_measurement()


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
