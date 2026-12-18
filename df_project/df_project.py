from osv import fields,osv
from tools.translate import _
import string
import time
from genericpath import exists

class project(osv.osv):
    
    _inherit = "project.project"
    
    def _compare_role_subquery(self, cr, uid, ids, field_name, arg, context):
        if context is None:
            context = {}
        project = self.browse(cr, uid, ids, context)[0]
        roles = [role_rel.id for role_rel in project.role_ids]
        if ids:
            return dict((var_id, str(roles)) for var_id in ids)
        return str(roles)
    
    def _check_role(self, cr, uid, ids, context, roles):
        if context is None:
            context = {}
        member_role = []  
        for rol in ids:
            for real_rol in roles:
                if rol==real_rol:
                    member_role.append(rol)
        return member_role
    
     
    def _next_task_number(self, cr, uid, project_id, context=None):
        if not project_id:
            return False
        if context is None:
            context = {}

        obj_project = self.browse(cr, uid, project_id)
        next_number = obj_project.number_next
        
        self.write( cr, uid, [project_id], {'number_next': next_number+1}, context)
        
        return obj_project.project_code +'/' + '%%0%sd' % 4 % next_number 

       
    def onchange_role_ids(self, cr, uid, ids, role_ids, compare_role_ids, member_ids, context=None):
        if context is None:
            context = {}
        roles = []
        members = []
        member_roles_act = role_ids
        if role_ids:
            roles = role_ids[0][2]
        
        if member_ids:
            project_member = self.pool.get('df.project.member')
            for member in member_ids:
                if member[0] == 4 or member[0] == 1:
                    member_roles = project_member.read(cr, uid, member[1], ['roles_ids'], context)
                    member_roles_act[0][2] = self._check_role(cr, uid, member_roles['roles_ids'], context, roles)
                    if member_roles['roles_ids'] == member_roles_act[0][2]:
                        members.append(member)
                    else:
                        datos_rol_names = project_member.set_rol_name(cr, uid, member_roles_act[0][2])
                        members.append([1, member[1], {'roles_ids': member_roles_act, 'rol_names': datos_rol_names}])
                elif member[0] == 0:
                    if member[2]['roles_ids'][0][2]:
                        member_roles = member[2]['roles_ids'][0][2]
                        member_roles = self._check_role(cr, uid, member_roles, context, roles)
                        member[2]['roles_ids'][0][2] = member_roles
                        member[2]['rol_names']= project_member.set_rol_name(cr, uid, member_roles)
                        members.append(member)
                    else:
                        members.append(member)
        return {'value': {
            'compare_role_ids': str(roles),
            'member_ids': members
        }}
    
        
    _columns = {
        'risk_ids': fields.one2many('df.project.risk', 'project_id', "Project Risk"),
        'project_code': fields.char('Project Code', size=64, required=True, help='Project code, Code is generate by system, Is a secuence (PRO + consecutive).'),
        'number_next': fields.integer('Next Task Number', required=True, help="Next task number of this project"),
        'project_actions_rel_ids': fields.one2many('df.project.actions', 'project_id', "Project Actions"),
        'member_ids':fields.one2many('df.project.member', 'project_id', string='Members', states={'close':[('readonly',True)], 'cancelled':[('readonly',True)]}),
        'role_ids': fields.many2many('df.project.role', 'df_project_role_rel', 'project_id', 'role_id', 'Roles'),
        'compare_role_ids':fields.function(_compare_role_subquery, method=True, type='char', string='Roles'),
        'parent_id': fields.many2one('project.project', 'Parent Project', select=2, domain="[('parent_id', '!=',id)]"),
        'user_id': fields.many2one('df.project.member', 'Project Manager', required=True, help="Member you want to project manager this project", domain="[('id','=',project_id)]"),
        'project_escalation_id' : fields.many2one('project.project','Project Escalation', help='If any issue is escalated from the current Project, it will be listed under the project selected here.', states={'close':[('readonly',True)], 'cancelled':[('readonly',True)]}, domain="[('id', '=',parent_id)]"),
        'type_ids': fields.many2many('project.task.type', 'project_task_type_rel', 'project_id', 'type_id', 'Tasks Stages', states={'close':[('readonly',True)], 'cancelled':[('readonly',True)]},required=True ),
        
    }
    
    _defaults = {  
        'compare_role_ids': lambda *a: '[]',
        'number_next': 1
    }
    
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals_new = {}
        if vals['member_ids'] and len(vals['member_ids'])>0 :
            members_roles = vals['member_ids'][0][2]
            role_ids = vals['role_ids']
            for i in members_roles['roles_ids'][0][2]:
                if not (i in role_ids[0][2]):
                    role_ids[0][2].append(i)
            vals['role_ids'] = role_ids  
        

        project_code = self.pool.get('ir.sequence').get(cr, uid,
                                                  'project.project')
        vals['project_code']= project_code
        result = super(project, self).create(cr, uid, vals, context=context)
        if 'user_id' in vals:
            vals_new['project_id']=result
            exist_member = self.pool.get('df.project.member').search(cr, uid, [('member_id.user_id', '=', vals['user_id']),('project_id', '=', vals_new['project_id'])])
            print len(exist_member)
            if not len(exist_member):
                self.pool.get('df.project.member').write(cr, uid,vals['user_id'] , vals_new, context=context)
        return result
    
    def write(self, cr, uid, ids, vals, context=None):
        if context is None:
            context = {}
        super(project, self).write(cr, uid, ids,vals, context=context)
        if isinstance(ids, (list)):
            projects = self.pool.get('project.project').browse(cr, uid, ids, context)
        else:
            projects = self.pool.get('project.project').browse(cr, uid, [ids], context)
        
        project_roles = [r.id for r in projects[0].role_ids ]
        for p in projects:
            for member in p.member_ids:
                project_roles.extend([r.id for r in  member.roles_ids])

        vals_new = {}        
        vals_new['role_ids'] = [[6, 0, set(project_roles)]]
        result = super(project, self).write(cr, uid, ids, vals_new, context=context)
        return result    

    
project()


class df_project_member(osv.osv):

    _name = "df.project.member"
    _description = 'Members'
    _rec_name = 'full_name'
    def _get_rol_names(self, cr, uid, ids, field_name, arg, context):
        if context is None:
            context = {}
        res={}
        members = super(df_project_member, self).read(cr, uid, ids, ['roles_ids'], context)
        for member in members:
            res[member['id']] = self.set_rol_name(cr, uid, member['roles_ids'], context)
        return res
    
    _columns = {
        
        'member_id': fields.many2one('hr.employee', 'Employees', required=True),
        'project_id': fields.many2one('project.project', 'Project Name', select="1"),
        'roles_ids': fields.many2many('df.project.role', 'df_project_role_employee_rel', 'member_id', 'role_id', 'Role'),
        'rol_names':fields.function(_get_rol_names, method=True, readonly=False, type='char', string='Roles'),
        'full_name':fields.text('Full Name', store=True),
        
        
    }
    _defaults = {
        'project_id': lambda self, cr, uid, ctx: ctx.get('project_id', False)
    }
    
    _sql_constraints = [
        ('name_employees_project', 'unique (member_id,project_id)', 'The Employees must be unique for project!')
    ]
    
    
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        obj_emp=self.pool.get('hr.employee').browse(cr, uid, vals['member_id'], context)
        vals['full_name'] = '%s %s %s' % (obj_emp.name , obj_emp.last_name1 or "" , obj_emp.last_name2 or "")
        result = super(df_project_member, self).create(cr, uid, vals, context=context)
        roles = vals.get('roles_ids', False)
        #for rol in roles
            
                
        return result
    
    def set_rol_name(self, cr, uid, list_role_id, context=None):
        if context is None:
            context = {}
        role_name = []
        for roles_id in list_role_id:
            real_rol = self.pool.get('df.project.role').browse(cr, uid, roles_id, context=None)
            name_role = real_rol.name
            role_name.append(name_role)
        return string.join(role_name,', ')
    

    def onchange_roles_ids(self, cr, uid, ids, roles_ids, context=None):
        if context is None:
            context = {}
        list_role_id = roles_ids[0][2]
        role_name = self.set_rol_name(cr, uid, list_role_id, context)
        return {'value': {'rol_names': role_name}}
        

    def onchange_member_id(self, cr, uid, ids, member_id, context=None):
        if context is None:
            context = {}
        profile_knowledge_name=[]
        knowledge = self.pool.get('df.hr.skill.profile')
        if member_id:
            job_id = self.pool.get('hr.employee').browse(cr, uid, member_id, context=context).job_id.id
            if job_id:
                profile_id = self.pool.get('hr.job').browse(cr, uid, job_id, context=context).profile_id.id
                if profile_id:
                    list_knowledge_ids = knowledge.read(cr, uid, profile_id, ['knowledge_ids'], context=context)
                    for knowledge_id in list_knowledge_ids['knowledge_ids']:
                        knowledge_name = self.pool.get('df.hr.knowledge').browse(cr, uid, knowledge_id, context=context).name
                        profile_knowledge_name.append(knowledge_name)
                
        return {'value': {'profile_name': string.join(profile_knowledge_name,', ')}}
    
            
df_project_member()



class users(osv.osv):
    _inherit = 'res.users'
    _columns = {
        'context_risk_id': fields.many2one('df.project.risk', 'risk')
    }
    
users()

class df_project_task(osv.osv):
    
    _inherit = "project.task"
    _log_create = False

    def _member_subquery(self, cr, uid, ids, field_name, arg, context):
        tasks = self.browse(cr, uid, ids)
        result = {}
        for task in tasks:
            result[task.id] = self._project_members(cr, uid, task.project_id.id, context)
            
        return result      
        
    _columns = {
#        'id_task':fields.one2many('df.resource', 'task_id', 'Task resource'),
        'resource_ids' : fields.many2many('df.resource', 'df_task_resousrce_rel', 'task_id', 'name', 'Task Resource'),
        'project_id': fields.many2one('project.project', 'Project', ondelete='set null', select="1", required=True),
        
        'member_ids' : fields.many2many('df.project.member', 'df_task_member_rel', 'task_id', 'member_id', 'Participants'),
        'employee_ids': fields.many2many('hr.employee', 'df_task_employee_rel', 'task_id', 'employee_id', 'Participants'),
       
        'product_ids': fields.one2many('df.task.product', 'task_id', 'Products'),
        'code': fields.char('Code', size=64, required=True, help='Task code.'),
        'domain_condition':fields.function(_member_subquery, store=False, type='text'),
        'asigner_id': fields.many2one('df.project.member', 'Assigned to', required=True, help="User you want to assing to this task to", domain="[('project_id','=',project_id)]"),
        'request_plan': fields.many2one('df.project.change.request.plan', 'Plan', required=False, select=True),
    }
    _defaults = {
        'project_id': lambda self, cr, uid, ctx: ctx.get('project_id', False)
    }
    def do_delegate(self, cr, uid, ids, delegate_data={}, context=None):
        """
        Delegate Task to another users.
        """
        assert delegate_data['user_id'], _("Delegated User should be specified")        
        delegated_tasks = {}
        for task in self.browse(cr, uid, ids, context=context):
            delegated_task_id = self.copy(cr, uid, task.id, {
                'name': delegate_data['name'],
                'project_id': delegate_data['project_id'] and delegate_data['project_id'][0] or False,
                'user_id': None,
                'planned_hours': delegate_data['planned_hours'] or 0.0,
                'parent_ids': [(6, 0, [task.id])],
                'state': 'draft',
                'description': delegate_data['new_task_description'] or '',
                'child_ids': [],
                'work_ids': [],
                'asigner_id': delegate_data['user_id'] and delegate_data['user_id'][0] or False
            }, context=context)
            self._delegate_task_attachments(cr, uid, task.id, delegated_task_id, context=context)
            newname = delegate_data['prefix'] or ''
            task.write({
                'remaining_hours': delegate_data['planned_hours_me'],
                'planned_hours': delegate_data['planned_hours_me'] + (task.effective_hours or 0.0),
                'name': newname,
            }, context=context)
            if delegate_data['state'] == 'pending':
                self.do_pending(cr, uid, [task.id], context=context)
            elif delegate_data['state'] == 'done':
                self.do_close(cr, uid, [task.id], context=context)
            
            message = _("The task '%s' has been delegated to %s.") % (delegate_data['name'], delegate_data['user_id'][1])
            self.log(cr, uid, task.id, message)
            delegated_tasks[task.id] = delegated_task_id
        return delegated_tasks    
    
    def onchange_project(self, cr, uid, ids, project_id, context=None):
        return {'value':{'domain_condition':self._project_members(cr,uid,project_id,context)}}
    
    def _project_members(self, cr,uid,project_id,context):        
        domain=[('project_id','=',project_id)]        
        if not project_id:
            domain=[]
        member_model = self.pool.get('df.project.member')    
        members = member_model.search(cr, uid, domain, context=context)
        members.append(0)
        return tuple(members)
    
    def create(self, cr, user, vals, context=None):
        vals = self._validate_exist_project(cr, user, vals, context);
        vals['user_id'] = None
        vals['code'] = self.pool.get('project.project')._next_task_number( cr, user, vals['project_id'], context)
        
        return super(df_project_task, self).create(cr, user, vals, context=context)
    
    def write(self, cr, user, ids, vals, context=None):
        vals['user_id'] = None
        vals = self._validate_exist_project(cr, user, vals, ids,context);
        return super(df_project_task, self).write( cr, user, ids, vals, context=context)
    
    def _validate_exist_project(self, cr, user, vals, ids=[],context=None):
        
        if vals.get('project_id', False):
            vals['employee_ids'] = [[6, False, []]]
            if vals.get('member_ids', False):
                member = vals['member_ids'][0][2]
                
                member_model = self.pool.get('df.project.member') 
                members_id = member_model.search(cr, user, [('project_id', '!=', vals['project_id']), ('id', 'in', member)], context=context)
                if len(members_id)>0:
                    raise osv.except_osv('Error: ', _("There are members who do not belong to the project."))
            else:
                member_model = self.pool.get('df.project.member') 
                task_member = self.browse(cr, user, ids, context)  
                mids =  task_member[0].member_ids if len(task_member) else  []      
                memberid = [ m.id for m  in mids]
                members_id = member_model.search(cr, user, [('project_id', '!=', vals['project_id']), ('id', 'in', memberid)], context=context)
                if len(members_id)>0:
                    raise osv.except_osv('Error: ', _("There are members who do not belong to the project."))
        elif vals.has_key('project_id'):                
            vals['member_ids'] = [[6, False, []]]   
        
        return vals 
    
    def do_open(self, cr, uid, ids, context={}):
        if not isinstance(ids,list): ids = [ids]
        tasks= self.browse(cr, uid, ids, context=context)
        for t in tasks:
            data = {'state': 'open'}
            #in the list view when the user start the task we don't specify the date_start 
            #===================================================================
            if not t.date_start:
                data['date_start'] = time.strftime('%Y-%m-%d %H:%M:%S')
            #===================================================================
            self.pool.get('project.task').write(cr, uid, [t.id], data, context=context)
            self.write(cr, uid, [t.id], data, context=context)
#            message = _("The task '%s' is opened.") % (t.name,)
#            self.log(cr, uid, t.id, message)
            super(df_project_task, self).do_open( cr, uid,[t.id], context)
        return True  
    
    def do_reopen(self, cr, uid, ids, context=None):
        if not isinstance(ids,list): ids = [ids]
        tasks= self.browse(cr, uid, ids, context=context)
        data={}
        for t in tasks:
#            data = {'state': 'open'}
            #in the list view when the user start the task we don't specify the date_start 
            #===================================================================
#            if not t.date_start:
            data['date_end'] = False
            #===================================================================
            self.pool.get('project.task').write(cr, uid, [t.id], data, context=context)
#            self.write(cr, uid, [t.id], data, context=context)
                
        super(df_project_task, self).do_open( cr, uid,[t.id], context)
        return True  
    
    
   
df_project_task()


class df_task_product(osv.osv):
    _name = "df.task.product"
    _description = "Project Products"
        
    def _amount_product(self, cr, uid, ids, field_name, arg, context):
        context= context or {};
        res = {}
        for product in self.browse(cr, uid, ids):
            res[product.id] = product.price_unit * product.product_req
        return res

    _columns = {
        'task_id': fields.many2one('project.task', 'Task', 
                                      required=True),
        'product_id': fields.many2one('product.product', 'Product', 
                                      required=True),
        'product_req': fields.float('Product Req', required=True),
        'product_used': fields.float('Product Used', required=True),
        'product_uom': fields.many2one('product.uom', 'Product UOM', 
                                       required=True),
        'price_unit': fields.float('Unit Price', digits=(10,2), required=True),
        'amount':fields.function(_amount_product, method=True, string='Amount', 
                                 type="float", digits=(10,2), store=True)

    }
    _defaults = {        
        'product_used': 0    
    }
    
    def onchange_product_id(self, cr, uid, ids, product_id, context=None):
        context= context or {};
        if product_id:
            product = self.pool.get('product.product').browse(cr, uid, 
                                                              product_id, 
                                                              context=context)
            return {'value': {'product_uom': product.uom_id.id, 
                              'price_unit': product.standard_price}}

df_task_product()

class df_resources_task(osv.osv):
    
    _inherit = "df.resource"
        
    _columns = {
        'task_id':fields.many2one('project.task', 'Task'),        
    }

    
df_resources_task()


class df_project_task_delegate(osv.osv):
    
    _inherit = "project.task.delegate"
        
    _columns = {
        'user_id': fields.many2one('df.project.member', 'Assign To', required=True, help="User you want to delegate this task to", domain="[('project_id','=',project_id)]"),
    }
    
df_project_task_delegate()

#class df_resource(osv.osv):
#    
#    _inherit = "df.resource"
#        
#    _columns = {
#        'id_resource':fields.one2many('df.resources.task', 'id_resource', 'Resource'),
#    }
#    
#df_resource()

## vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
