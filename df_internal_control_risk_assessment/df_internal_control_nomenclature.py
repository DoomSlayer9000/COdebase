from osv import osv, fields


class df_internal_control_assessment_type_risk(osv.osv):
    """Type of Risk"""
    _name = 'df.internal.control.assessment.type.risk'
    _description = 'Risk Assessment - Type of Risk '
    _columns = {
        'name':
            fields.char('Type of Risk', size=20),
        'index':
            fields.integer('Index')                 
    }  
    
df_internal_control_assessment_type_risk()


class df_internal_control_assessment_frequency(osv.osv):
    """Frequency"""
    _name = 'df.internal.control.assessment.frequency'
    _description = 'Risk Assessment - Frequency '
    _columns = {
        'name':
            fields.char('Frequency', size=20),
        'value':
            fields.integer('Frequency Value', True),
        'index':
            fields.integer('Index')                   
    }  
    
df_internal_control_assessment_frequency()


class df_internal_control_assessment_impact(osv.osv):
    """Impact"""
    _name = 'df.internal.control.assessment.impact'
    _description = 'Risk Assessment - Impact '
    _columns = {
        'name':
            fields.char('Impact', size=20),
        'value':
            fields.integer('Impact Value', True),
        'index':
            fields.integer('Index')                   
    }  
    
df_internal_control_assessment_impact()


class df_internal_control_assessment_level_detection(osv.osv):
    """Level of Detection"""
    _name = 'df.internal.control.assessment.level.detection'
    _description = 'Risk Assessment - Level of Detection '
    _columns = {
        'name':
            fields.char('Level of Detection', size=20),
        'value':
            fields.integer('Detection Level value', True),
        'index':
            fields.integer('Index')                   
    }  
    
df_internal_control_assessment_level_detection()


class df_internal_control_assessment_priority_level(osv.osv):
    """Priority Level"""
    _name = 'df.internal.control.assessment.priority.level'
    _description = 'Risk Assessment - Priority Level '
    _columns = {
        'name':
            fields.char('Priority Level', size=20),
        'value_lower_rank':
            fields.integer('Lower Rank', True),
        'value_high_rank':
            fields.integer('High Rank', True),
        'index':
            fields.integer('Index')                   
    }  
    
df_internal_control_assessment_priority_level()