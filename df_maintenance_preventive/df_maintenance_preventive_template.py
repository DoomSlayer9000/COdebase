from osv import osv, fields
import warning
import netsvc
from tools.translate import _

class df_maintenance_preventive_intervention(osv.osv):
    """
    Defines a set of activities, products and jobs of a maintenance
    """
    _name = 'df.maintenance.intervention'    
    _description = 'Maintenance intervention'
    _parent_name = "inclusion_id"
    _parent_store = True
    _parent_order = 'abbreviation'
    
    def _get_domain_includes(self, cr, uid, ids, field_name, arg, context):
        """
        Get all interventions includes by the intervention for use in a domain in field domain_includes

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: list of ids of the interventions objects
        @param field_name: field name of the function field
        @param arg: other arguments
        @param context: the context param

        @return: Returns the interventions ids in a string format
        """
        intervention_ids = self._get_includes_by_id(cr, uid, id, True, True, context)        
        if ids:
            return dict((id, str(self._get_includes_by_id(cr, uid, id, True, True, context))) for id in ids)
        return str(intervention_ids)
        
    _columns = {
        'name': 
            fields.char('Name', size=64, required=True),
        'abbreviation': 
            fields.char('Abbreviation', size=64, required=True),
        'duration': 
            fields.float('Duration', required=True),
        'downtime': 
            fields.float('Downtime'),
        'inclusion_id': 
            fields.many2one('df.maintenance.intervention',
                            'Inclusion', ondelete='set null'),
        'parent_left': 
            fields.integer('Left Parent'),
        'parent_right': 
            fields.integer('Right Parent'),
        'activity_ids': 
            fields.one2many('df.maintenance.intervention.activity', 
                                     'intervention_id', 'Activities'),
        'product_ids': 
            fields.one2many('df.maintenance.intervention.product', 
                                       'intervention_id', 'Products'),
        'job_ids': 
            fields.one2many('df.maintenance.intervention.job', 
                                       'intervention_id', 'Jobs'),
        'template_ids': 
            fields.one2many('df.maintenance.intervention.template', 
                                     'intervention_id', 'Templates'), 
        'domain_includes': fields.function(_get_domain_includes,method=True, type='char')
    }    
    _defaults = {
        'downtime': 0,
        'domain_includes': lambda self, cr, uid, context: self._get_domain_includes(cr, uid, None, None, None, context)

    }    
    _sql_constraints = [
             ('name','unique(name)', 'Intervention\'s name must be unique.'),
             ('downtime','CHECK (downtime >= 0)', 'Downtime must be >= 0.'),
             ('duration','CHECK (duration > 0)', 'Duration must be > 0.')]
    
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        if ('activity_ids' not in vals or len(vals['activity_ids']) < 1): 
            raise osv.except_osv(_("Error occurred while validating the field(s)"),
                 _('''Maintenance intervention must associate at least one activity.'''))          
        if ('job_ids' not in vals or len(vals['job_ids']) < 1):            
            raise osv.except_osv(_("Error occurred while validating the field(s)"),
                 _('''Maintenance intervention must associate at least one job.'''))                                        
        return super(df_maintenance_preventive_intervention,self).create(cr, 
                                                           uid, vals, context)
    
    def write(self, cr, uid, ids, vals, context=None):
        if context is None:
            context = {}
        if (('activity_ids' in vals and \
            len(vals['activity_ids']) < 1 ) or not \
            self._check_for_activities(cr, uid, ids, context)):            
            raise osv.except_osv(_("Error occurred while validating the field(s)"),
                 _('''Maintenance intervention must associate at least one activity.'''))
        if (('job_ids' in vals and \
            len(vals['job_ids']) < 1 ) or not \
            self._check_for_jobs(cr, uid, ids, context)):             
            raise osv.except_osv(_("Error occurred while validating the field(s)"),
                 _('''Maintenance intervention must associate at least one job.'''))                                        
        return super(df_maintenance_preventive_intervention,self).write(cr, 
                                                      uid, ids, vals, context)
    
    def _get_includes_by_parent_left_right(self, cr, uid, parent_left, 
                                           parent_right, inclusive, parent, 
                                           context=None):
        """
        Get all interventions includes by the intervention inself searching in
        right and left parents

        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param parent_left: list of ids of the left parents
        @param parent_right: list of ids of the right parents
        @param inclusive: a boolean if the intervention is included itself
        @param parent: a boolean if the included list of intervention is returned

        @return: Returns the interventions ids
        """   
        if context is None:
            context = {}         
        signal = ['>', '<'] 
        if inclusive:
            signal = map(lambda s: s+'=',signal)
        intervention_ids = {}
        intervention_ids = self.search(cr, uid, \
                   [('parent_left', signal[parent], parent_left),\
                    ('parent_right', signal[not parent], parent_right)], \
                                        order='parent_left', \
                                        context=context)
        return intervention_ids 
    
    def _get_includes_by_id(self, cr, uid, id, inclusive, parent, context=None):
        """
        Get all interventions includes by the intervention inself

        @param cr: A database cursor
        @param uid: ID of the user currently logged in       
        @param inclusive: a boolean if the intervention is included itself
        @param parent: a boolean if the included list of intervention is returned

        @return: Returns the interventions ids
        """    
        if context is None:
            context = {} 
        intervention = self.browse(cr, uid, id, context=context)        
        return self._get_includes_by_parent_left_right(cr, uid, \
                         intervention.parent_left, intervention.parent_right, \
                                inclusive, parent, context)    
    
    def _check_for_activities(self, cr, uid, ids, context=None):
        if context is None:
            context = {} 
        activity_pool = self.pool.get('df.maintenance.intervention.activity')           
        act_count = activity_pool.search(cr, uid, \
                                            [('intervention_id','in',ids)], 
                                            context=context, count=True)
        return act_count
     
    def _check_for_jobs(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        job_count = self.pool.get('df.maintenance.intervention.job').search(cr,
                                        uid, [('intervention_id','in',ids)], 
                                                context=context, count=True)
        return job_count
    
    _constraints = [
        (osv.osv._check_recursion, \
          ''' You cannot include recursive Interventions.''', 
                                ['inclusion_id']),
                   
        (_check_for_activities, 
          '''Maintenance intervention must associate at least one activity.''', 
                                ['activity_ids']),
        (_check_for_jobs, 
          '''Maintenance intervention must associate at least one job.''', 
                                ['job_ids'])
    ]
    
df_maintenance_preventive_intervention()

class df_maintenance_preventive_intervention_activity(osv.osv):
    """
    Defines the intervention activity 
    """
    _name = 'df.maintenance.intervention.activity'
    _description = 'Intervention activities'
    _columns = {
        'name': 
            fields.char('Description', size=64, required=True),
        'sequence': 
            fields.integer('Sequence', required=True),        
        'intervention_id': 
            fields.many2one('df.maintenance.intervention','Intervention')                        
    }
    _sql_constraints = [             
             ('sequence','CHECK (sequence > 0)', 'Sequence must be > 0.'),
             ('activity_uniq', 'unique(intervention_id, name, sequence)', 'The sequence and name combination of values must be unique in a intervention.')]    
    
df_maintenance_preventive_intervention_activity()

class df_maintenance_preventive_intervention_product(osv.osv):
    """
    Defines the intervention product
    """
    _name = 'df.maintenance.intervention.product'
    _description = 'Intervention products'
    _columns = {
        'quantity': 
            fields.float('Quantity', required=True),
        'product_id': 
            fields.many2one('product.product', 'Product', required=True),
        'intervention_id': 
            fields.many2one('df.maintenance.intervention', 'Intervention'),
        'uom_id': 
            fields.many2one('product.uom', 'Product UOM', required=True)                                
    }
    
    _sql_constraints = [
        ('product_uniq', 'unique(intervention_id, product_id)', 'Product must be unique in a intervention.')
    ]
        
    def onchange_product_id(self, cr, uid, ids, product_id, context=None):        
        if product_id:
            product = self.pool.get('product.product').browse(cr, uid, 
                                                              product_id, 
                                                              context=context)
            return {'value': {'uom_id': product.uom_id.id}}
            
    
df_maintenance_preventive_intervention_product()

class df_maintenance_preventive_intervention_job(osv.osv):
    """
    Defines the intervention job
    """
    _name = 'df.maintenance.intervention.job'
    _description = 'Intervention employees'
    _columns = {
        'time': fields.float('Time', required=True),
        'job_id':fields.many2one('hr.job','Job', required=True),
        'intervention_id': fields.many2one('df.maintenance.intervention', 
                                     'Intervention')        
    }
    
    _sql_constraints = [
        ('job_uniq', 'unique(intervention_id, job_id)', 'Job must be unique in a intervention.')
    ] 
      
    
df_maintenance_preventive_intervention_job()

class df_maintenance_preventive_template(osv.osv):
    """
    Defines the template (Matrix)
    """
    _name = 'df.maintenance.template'
    _description = 'Maintenance template' 
    
    _columns = {
        'name': 
            fields.char('Name', size=64, required=True),
        'description': 
            fields.text('Description'),
        'regimen': 
            fields.selection([('calendar', 'Calendar'), \
                              ('reading','Reading'), \
                              ('both','Calendar and Reading')], 'Regimen', \
                               required=True),
        'state': fields.selection([('draft','Draft'),
                                   ('confirmed','Confirmed'),                                   
                                   ('expired','Expired')],
                                  'State', required=True, readonly=True),    
        'frequency_schedule': 
            fields.integer('Frequency schedule'),                
        'uom_calendar': 
            fields.selection([('day', 'Day(s)'), \
                              ('week','Week(s)'), \
                              ('month','Month(s)'), \
                              ('year','Year(s)')], 'Calendar UOM'),
        'reading_frequency': 
            fields.integer('Reading Frequency'), 
        'uom_id': 
            fields.many2one('product.uom', 'Meter UOM'),
        'intervention_ids': 
            fields.one2many('df.maintenance.intervention.template', \
                                     'template_id', 'Interventions') 
    }      
    
    def _check_frequency(self, cr, uid, ids, context=None):
        for template in self.browse(cr, uid, ids, context=context):
            if((template.regimen != 'calendar' and \
               template.reading_frequency < 1) or \
               (template.regimen != 'reading' and \
                 template.frequency_schedule < 1)):
                return False 
        return True
    
    def _msg_check_frequency(self, cr, uid, ids, context=None):
        raise osv.except_osv(_('Error occurred while validating the field(s)'), _('Maintenance Template frequency must be > 0.'))
    
    def _check_associated_object(self, cr, uid, template_id, context):
        object_count = self.pool.get('df.maintenance.object').search(cr, uid, 
                                [('maintenance_template_id','=',template_id)], 
                                     context=context, count=True) 
        if object_count != 0:            
            raise osv.except_osv(_("Error occurred while validating the field(s)"),
                 _("Can not change Template\'s status because is associated with a maintenance object."))            
        return True
    
    def _check_interventions(self, cr, uid, template_id, context):
        intervention_count = self.pool.get('df.maintenance.intervention.template').search(cr, uid, 
                                [('template_id','=',template_id)], 
                                     context=context, count=True) 
        if intervention_count == 0:            
            raise osv.except_osv(_("Error occurred while validating the field(s)"),
                 _("Can not change Template\'s status because no have at least one intervention."))            
        return True 
    
    def _msg_check_for_interventions(self, cr, uid, ids, context=None):
        raise osv.except_osv(_('Error occurred while validating the field(s)'), _('This intervention is already associated with the Maintenance Template.'))
    
    def action_draft(self, cr, uid, ids, context=None):       
        for template in self.browse(cr, uid, ids, context=context):
            if(template.state == 'confirmed'):
                self._check_associated_object(cr, uid, template.id, context)
            self.write(cr, uid, template.id, {'state': 'draft'}) 
        return True
    
    def action_confirmed(self, cr, uid, ids, context=None):
        for template in self.browse(cr, uid, ids, context=context):            
            self._check_interventions(cr, uid, template.id, context) 
            self.write(cr, uid, ids, {'state': 'confirmed'})
        return True

    def action_expired(self, cr, uid, ids, context=None):
        for template in self.browse(cr, uid, ids, context=context):
            if(template.state == 'confirmed'):
                self._check_associated_object(cr, uid, ids, context)                      
            self.write(cr, uid, ids, {'state': 'expired'})
        return True
    
    _constraints = [        
        (_check_frequency,_msg_check_frequency, 
                        ['reading_frequency','frequency_schedule'])              
    ]
    
    _defaults = {   
        'regimen': lambda *a: 'calendar',
        'state' : lambda *a: 'draft'       
    }        
    
df_maintenance_preventive_template()

class df_maintenance_preventive_intervention_template(osv.osv):
    """
    Defines the intervention template
    """
    _name = 'df.maintenance.intervention.template'
    _description = 'Maintenance Intervention Template'
    _rec_name = 'intervention_id'
    
    _columns = {
        'template_id': 
            fields.many2one('df.maintenance.template', 
                             'Template', required=True,
                              ondelete='cascade'),        
        'intervention_id': 
            fields.many2one('df.maintenance.intervention', 
                                     'Intervention', required=True),        
        'number_interval': 
            fields.integer('Number Interval', required=True),
    }
    
    _defaults = {
        'number_interval': 1,
    }  
    
    
    _sql_constraints = [             
             ('number_interval','CHECK (number_interval > 0)', 
              'Number Interval must be > 0.'),
             ('intervention_uniq',
                          'unique(template_id, intervention_id)',
                          'Intervention must be unique in a Template.')] 
        
df_maintenance_preventive_intervention_template()
