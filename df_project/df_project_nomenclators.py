from osv import fields,osv

#Category
class df_project_category_risk(osv.osv):
    _name = "df.project.category.risk"
    _columns = {
        'name': fields.char('Category Name', required=True, size=64),
        'description': fields.text('Description'),
        'state': fields.selection([('enabled','Enabled'),('disabled','Disabled')], 'State', selected=True, required=True),
    }
    _defaults = {
        'state': 'enabled'
    }
    _sql_constraints = [
        ('name_category_unique', 'unique (name)', 'The name of the category must be unique!')
    ]
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = vals['name'].lower()
        result = super(df_project_category_risk, self).create(cr, uid, vals, context=context)
        return result    
    
df_project_category_risk()

#Impact

class df_project_impact_risk(osv.osv):
    _name = "df.project.impact.risk"
    _columns = {
        'name': fields.char('Impact', required=True, size=15),
    }
    _sql_constraints = [
        ('name_impact_unique', 'unique (name)', 'The name of the impact must be unique!')
    ]
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = vals['name'].lower()
        result = super(df_project_impact_risk, self).create(cr, uid, vals, context=context)
        return result

df_project_impact_risk()

#Importance

class df_project_importance_risk(osv.osv):
    _name = "df.project.importance.risk"
    _columns = {
        'name': fields.char('Importance', required=True, size=15),
    }
    _sql_constraints = [
        ('name_importance_unique', 'unique (name)', 'The name of the importance must be unique!')
    ]
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = vals['name'].lower()
        result = super(df_project_importance_risk, self).create(cr, uid, vals, context=context)
        return result

df_project_importance_risk()

#Probability

class df_project_probability_risk(osv.osv):
    _name = "df.project.probability.risk"
    _columns = {
        'name': fields.char('Probability of occurrency', required=True, size=15),
    }
    _sql_constraints = [
        ('name_probability_unique', 'unique (name)', 'The name of the probability of occurrency must be unique!')
    ]
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = vals['name'].lower()
        result = super(df_project_probability_risk, self).create(cr, uid, vals, context=context)
        return result

df_project_probability_risk()

#Urgency

class df_project_urgency_risk(osv.osv):
    _name = "df.project.urgency.risk"
    _columns = {
        'name': fields.char('Urgency', required=True, size=15),
    }
    _sql_constraints = [
        ('name_urgency_unique', 'unique (name)', 'The name of the urgency must be unique!')
    ]
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = vals['name'].lower()
        result = super(df_project_urgency_risk, self).create(cr, uid, vals, context=context)
        return result

df_project_urgency_risk()

#nrisk
class df_project_nrisk(osv.osv):
    _name = "df.project.nrisk"
    _columns = {
        'name': fields.char('Risk Name', required=True, size=64),
        'description': fields.text('Description'),
        'category_id': fields.many2one('df.project.category.risk', 'Category'),
        
    }
   
    _sql_constraints = [
        ('name_nrisk_unique', 'unique (name)', 'The name of the risk must be unique!')
    ]
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = vals['name'].lower()
        result = super(df_project_nrisk, self).create(cr, uid, vals, context=context)
        return result    
    
df_project_nrisk()


#type of nonconformity
class df_project_nonconformity_type(osv.osv):
    _name = "df.project.nonconformity.type"
    _columns = {
        'name': fields.char('Type of NonConformity', required=True, size=64),
        'description': fields.text('Description'),
        
    }
   
    _sql_constraints = [
        ('name_nonconformity_type_unique', 'unique (name)', 'The type of nonconformity must be unique!')
    ]
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = vals['name'].lower()
        result = super(df_project_nonconformity_type, self).create(cr, uid, vals, context=context)
        return result    
    
df_project_nonconformity_type()


#Complexity

class df_project_complexity_requisite(osv.osv):
    _name = "df.project.complexity.requisite"
    _columns = {
        'name': fields.char('Complexity of requisite', required=True, size=15),
    }
    _sql_constraints = [
        ('name_complexity_unique', 'unique (name)', 'The name of the complexity must be unique!')
    ]
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = vals['name'].lower()
        result = super(df_project_complexity_requisite, self).create(cr, uid, vals, context=context)
        return result

df_project_complexity_requisite()

#Priority

class df_project_requisite_priority(osv.osv):
    _name = "df.project.requisite.priority"
    _columns = {
        'name': fields.char('Priority', required=True, size=25),
    }
    _sql_constraints = [
        ('name_priority_unique', 'unique (name)', 'The name of the priority must be unique!')
    ]
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = vals['name'].lower()
        result = super(df_project_requisite_priority, self).create(cr, uid, vals, context=context)
        return result

df_project_requisite_priority()

#State

class df_project_requisite_state(osv.osv):
    _name = "df.project.requisite.state"
    _columns = {
        'name': fields.char('State', required=True, size=25),
    }
    _sql_constraints = [
        ('name_state_unique', 'unique (name)', 'The name of the state must be unique!')
    ]
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = vals['name'].lower()
        result = super(df_project_requisite_state, self).create(cr, uid, vals, context=context)
        return result
    

df_project_requisite_state()

#type of requisites
class df_project_requisite_type(osv.osv):
    _name = "df.project.requisite.type"
    _columns = {
        'name': fields.char('Type of Requisite', required=True, size=64),
        'description': fields.text('Description'),
        
    }
   
    _sql_constraints = [
        ('name_requisite_type_unique', 'unique (name)', 'The type of requisite must be unique!')
    ]
    
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = vals['name'].lower()
        result = super(df_project_requisite_type, self).create(cr, uid, vals, context=context)
        return result    
df_project_requisite_type()

