from osv import fields,osv
from tools.translate import _

class df_project_risk(osv.osv):
    _name = "df.project.risk"
    _columns = {
        'name': fields.many2one('df.project.nrisk','Risk Name', required=True, select=True ),
        'description': fields.text('Description'),
        'cause': fields.text('Cause'),
        'owner_id': fields.many2one('df.project.member', 'Owner', domain="[('project_id', '=',project_id)]"),
        'state': fields.selection([('disabled','Disabled'),('enabled','Enabled')], 'State', selected=True),
        'category': fields.char('Category Name', store=False, readonly=True, size=64),
        'probability_id': fields.many2one('df.project.probability.risk', 'Probability'),
        'probability_quantified':fields.integer('Probability quantified'),
        'impact_id': fields.many2one('df.project.impact.risk', 'Impact'),
        'impact_quantified':fields.integer('Impact quantified'),
        'importance_id': fields.many2one('df.project.importance.risk', 'Importance'),
        'urgency_id': fields.many2one('df.project.urgency.risk', 'Urgency'),
        'maybe_reply': fields.text('Maybe reply'),
        'response_strategy_id':fields.selection([('6','Avoid'), ('5','Transfer'), ('4','Mitigate'), ('3','Exploit'), ('2','Share'), ('1','Improve'), ('0','Accept')], 'Response strategy', select=True),
        'strategy_actions':fields.text('Strategy Actions'),
        'responsible_id': fields.many2one('df.project.member', 'Responsible',domain="[('project_id', '=',project_id)]"),
        'contingency': fields.text('Contingency'),
        'reserve': fields.text('Reserve'),
        'project_id': fields.many2one('project.project', 'Project', required=True, select=True),
        'action_id': fields.many2one('df.project.actions', 'Action', required=True, select=True),
        'task_progress_id': fields.related('action_id', 'task_id', type='many2one',
                                                         relation='project.task', string='Task'),
        'progress': fields.related('task_progress_id', 'progress', type='char',
                                                                string='Progress'),
      
    }
    
    _defaults = {
        'state': 'disabled',
        'project_id': lambda self, cr, uid, ctx: ctx.get('project_id', False)        
    }

    
    def btn_disable(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'state': 'disabled'}, context=context)
       
    def btn_enable(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'state': 'enabled'}, context=context)		 

    def onchange_project(self, cr, uid, ids, project_id, context=None):
        return {}
    
    def onchange_risk(self, cr, uid, ids, risk_id, context=None):
        nrisk = self.pool.get('df.project.nrisk').browse(cr, uid, risk_id, context=None)
        category_name = nrisk.category_id.name
        return {'value': {'category': category_name}}
    
    def case_escalate(self, cr, uid, ids, *args):
        risk = self.browse(cr, uid, ids)[0]
        if risk.project_id.project_escalation_id:
            data = {}
            data['project_id'] = risk.project_id.project_escalation_id.id
            data['owner_id'] = risk.project_id.project_escalation_id.user_id.id            
            self.write(cr, uid, [risk.id], data)
        else:
            raise osv.except_osv(_('Warning!'), _('Cannot escalate the risk. To escalate it, the project of the risk must have the Project Escalation defined.'))
            return False
        
        return True


df_project_risk()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
