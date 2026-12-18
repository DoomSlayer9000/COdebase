from osv import osv, fields


class df_internal_control_invalidated(osv.osv):

    """Invalidated"""

    _name = 'df.internal.control.invalidated'
    _description = 'Invalidated'
    _columns = {
        'name':
            fields.char('Name', size=300, required=True),
        'index':
            fields.integer('Index')
     }

df_internal_control_invalidated()


class df_internal_control_typeevaluation(osv.osv):

    """Type Evaluation"""

    _name = 'df.internal.control.typeevaluation'
    _description = 'Type Evaluation'
    _columns = {
        'name':
            fields.char('Type Evaluation', size=20),
        'low_rank':
            fields.float('Low Rank'),
        'high_rank':
            fields.float('High Rank'),
        'scale':
            fields.integer('Scale'),
        'index':
            fields.integer('Index')
     }

df_internal_control_typeevaluation()


class df_internal_control_typeevaluationperiod(osv.osv):

    """Type Evaluation Period"""

    _name = 'df.internal.control.typeevaluationperiod'
    _description = 'Type Evaluation Period'
    _columns = {
        'name':
            fields.char('Type Evaluation Period', size=20),
        'index':
            fields.integer('Index')
     }

df_internal_control_typeevaluationperiod()


class df_internal_control_typerule(osv.osv):

    """Type Rule"""

    _name = 'df.internal.control.typerule'
    _description = 'Type Rule'
    _columns = {
        'name':
            fields.char('Type Rule', size=20),
        'index':
            fields.integer('Index')
     }

df_internal_control_typerule()
