'''
Created on 18/05/2012

@author: reynaldo
'''
from osv import fields, osv
from tools.translate import _
import re
import datetime
from df_hr_utils import _check_unique

ROMAN_NUMBERS = [('1','I'),('2','II'),('3','III'),('4','IV'),('5','V'),('6','VI'),('7','VII'),('8','VIII'),('9','IX'),('10','X'),
                 ('11','XI'),('12','XII'),('13','XIII'),('14','XIV'),('15','XV'),('16','XVI'),('17','XVII'),('18','XVIII'),('19','XIX'),('20','XX'),
                 ('21','XXI'),('22','XXII'),('23','XXIII'),('24','XXIV'),('25','XXV'),('26','XXVI'),('27','XXVII'),('28','XXVIII'),('29','XXIX'),('30','XXX')]

class df_hr_salarial_group(osv.osv):
    """ Classifier of Salary Groups """
    _name = "df.hr.salarial.group"
    _description = "Salary Groups"

    def name_get(self, cr, uid, ids, context=None):
        """ Returns a list of tupples containing id, name """
        if not ids:
            return []
        res = []
        for record in self.read(cr, uid, ids, ['group'], context=context):
            res.append((record['id'],dict(ROMAN_NUMBERS)[record['group']]))
        return res

    def _get_name(self, cr, uid, ids, field_name=None, arg=None, context=None):
        """ Method of a function field. Returns a dict containing id: name """
        res = {}
        for record in self.read(cr, uid, ids, ['group'], context=context):
            res[record['id']] = dict(ROMAN_NUMBERS)[record['group']]
        return res

    def _get_occup_cat_names(self, cr, uid, ids, name = None, args=None, context=None):
        """ Method of a function field. Returns a dict containing
        id: occupational category
        """
        res = {}
        for obj in self.browse(cr, uid, ids, context=context):
            names = ''
            if len(obj.occupational_cat_ids) == 1:
                names = obj.occupational_cat_ids[0].name
            else:
                for cat in  obj.occupational_cat_ids:
                    names += cat.name + '/'
            if names.endswith('/'):
                names = names[0:len(names) - 1]
            res[obj.id] = names
        return res

    def _get_roman_number(self, cr, uid, context=None):
        """ Return a list of roman numbers that have not been already used.
        Deprecated. To be removed
        """
        tmp_dict = dict(ROMAN_NUMBERS)
        for record in self.read(cr, uid, self.search(cr,uid,[]), ['group'], context=context):
            if record['group'] and record['group'] in tmp_dict.keys():
                tmp_dict.pop(record['group'])
        #Sorting the list of tuples
        groups = map(int,tmp_dict.keys())
        groups.sort()
        result = []
        for g in groups:
            result.append((str(g),tmp_dict[str(g)]))
        return result

    _columns = {
         'name': fields.function(_get_name, string='Group', type='char',
                                  store={
                                          'df.hr.salarial.group': (lambda self, cr, uid, ids, c=None: ids, ['group'], 10),
                                        }),
         'group': fields.selection(ROMAN_NUMBERS, string = 'Group'),
         'occupational_cat_ids': fields.many2many('df.hr.classifier.occupational.category','df_hr_salary_group_occup_cat_relation','salary_id','occup_cat_id', string='Occupational Categories'),
         'salary': fields.float(string='Salary', required=True),
         'occupational_cat_names': fields.function(_get_occup_cat_names, type='char', method=True,string="Occupational Categories"),
    }

    #def default_get(self, cr, uid, fields, context=None):
    #    r = super(df_hr_salarial_group,self).default_get(cr,uid,fields,context = context)
    #    r['group'] = self._get_roman_number(cr,uid,context)
    #    return r
    #
    #def fields_view_get(self, cr, uid, view_id=None, view_type=None, context=None, toolbar=False, submenu=False):
    #    if context is None:
    #        context = {}
    #    if view_type == 'search':
    #        context['testing'] = True
    #    r = super(df_hr_salarial_group, self).fields_view_get(cr, uid, view_id = view_id, view_type= view_type, context=context, toolbar=toolbar, submenu=submenu)
    #    if view_type == 'form':
    #         tmp_dict = dict(ROMAN_NUMBERS)
    #         #Sorting the list of tuples
    #         groups = map(int,tmp_dict.keys())
    #         groups.sort()
    #         result = []
    #         for g in groups:
    #             result.append((str(g),tmp_dict[str(g)]))
    #         r['fields']['group']['selection'] = result
    #    return r

    _order = 'name'

    #def onchange_group(self, cr, uid, ids, id, context=None):
    #    res = {}
    #    if not id:
    #        groups = self._get_roman_number(cr,uid,context)
    #        if groups:
    #            res['value'] = {'group':groups[0][0]}
    #    return res


    def unlink(self,cr,uid,ids,context=None):
        """ Override function unlink to deny removing concepts that belong
            to the domain's application
        """
        for id in ids:
            if self.pool.get('df.hr.position').search(cr,uid,[('salarial_group_id','=',id)]):
                raise osv.except_osv(_("Error"),_("The salarial group %s can't be deleted because is used in a position. Try deleting the position first.") % str(self.browse(cr,uid,id).name))
        return super(df_hr_salarial_group,self).unlink(cr, uid, ids, context = context)

    def _check_occup_cat(self, cr, uid, ids,context=None):
        """ Checks that current salarial group must have at least one occupational category """
        reads = self.browse(cr, uid, ids, context)
        for record in reads:
            if not record.occupational_cat_ids:
                return False
        return True

    def _check_salary(self, cr, uid, ids,context=None):
        """ Checks that salary must be greater or equal than zero """
        reads = self.browse(cr, uid, ids, context)
        for record in reads:
             if record.salary <= 0:
                 return False
        return True

    #def _check_group(self, cr, uid, ids,context=None):
    #    reads = self.read(cr, uid, ids, ['name'], context)
    #    romanNumeralPattern = '^M?M?M?(CM|CD|D?C?C?C?)(XC|XL|L?X?X?X?)(IX|IV|V?I?I?I?)$'
    #    for record in reads:
    #        grupo = record['name'] or ' '
    #        if grupo and not re.search(romanNumeralPattern, grupo):
    #            return False
    #    return True

    def _check_group_unique(self, cr, uid, ids,context=None):
        """ Checks that group must be unique """
        obj = self.browse(cr, uid, ids[0],context)
        cr.execute("select s.id from df_hr_salarial_group s where s.id != %s and s.group = %s",(str(obj.id),str(obj.group)))
        first = cr.fetchone()
        if first and first[0]:
            return False
        return True

    _constraints = [
                      (_check_occup_cat, 'You must set at least one occupational category!', []),
                      (_check_group_unique, 'The name must be unique!', []),
                      (_check_salary, 'The value of the salary must be over 0.', ['Salary']),
                   ]

df_hr_salarial_group()


class df_hr_position(osv.osv):
    """ Position of an hired employee """
    _name = "df.hr.position"
    _description = "Company Position"

    _columns = {
         'name': fields.char('Name', size=150, required=True,),
         'salarial_group_id': fields.many2one('df.hr.salarial.group', 'Salary Group'),
         'scholarly_level_id': fields.many2one('df.hr.classifier.scholarly.level', 'Scholarly Level'),
         'company_id':fields.many2one('res.company', 'Company'),
         'is_training':fields.boolean('Training position'),
         'is_by_resolution':fields.boolean('By Resolution'),
         'profile_id': fields.many2one('df.hr.skill.profile', 'Profile'),
         'general_job_function_ids': fields.many2many('df.hr.general.job.function', 'df_hr_job_general_function_position', 'pos_id', 'function_id', 'General Functions'),
         'working_condition_ids': fields.many2many('df.hr.working.condition', 'df_hr_job_working_condition_position', 'pos_id', 'working_cond_id', 'Working Conditions'),
         'working_risk_ids': fields.many2many('df.hr.working.risk', 'df_hr_job_working_risk_position', 'pos_id', 'risk_id', 'Working Risks'),
         'physical_requirement_ids': fields.many2many('df.hr.physical.requirement', 'df_hr_job_physical_requirement_position', 'pos_id', 'physical_req_id', 'Physical Requirements'),
         'responsibility_req_ids': fields.many2many('df.hr.responsibility.requirement', 'df_hr_job_responsibility_req_position', 'pos_id', 'responsibility_req_id', 'Responsibility Requirements'),
         'approval_doc': fields.char('Resolution', size=100, help="The resolution used as a base legal document for the definition and approval of the position")
    }

    def unlink(self,cr,uid,ids,context=None):
        """ Override function unlink to deny removing concepts that belong
            to the domain's application
        """
        for id in ids:
            if self.pool.get('hr.contract').search(cr,uid,[('position_id','=',id)]) \
            or self.pool.get('hr.job').search(cr,uid,[('position_id','=',id)]) \
            or self.pool.get('hr.employee').search(cr,uid,[('position_id','=',id)]):
                raise osv.except_osv(_("Error"),_("This position can't be deleted because is being used by other concepts."))
        return super(df_hr_position,self).unlink(cr, uid, ids, context = context)

    def onchange_name(self, cr, uid, ids, name, context=None):
        """ Updates is_training field in the view """
        if name:
           if 'ADIESTRADO' in name.capitalize() or 'ADIEST' in name.capitalize():
               return {'value':{'is_training':True}}
        return {}

    def onchange_is_training(self, cr, uid, ids, is_training, name, context=None):
        """ Updates name field in the view """
        if is_training:
           training = 'Training '
           if context and 'lang' in context and context['lang'].startswith('es_'):
               training = 'Adiestrado '
           value_name = training + name if name else training
           return {'value':{'name': value_name}}
        return {}

    def _get_default_scholarity_level(self, cr, uid, context=None):
        """ Return the default scholarly level
        @return: ID of the scholarly level
        """
        obj = self.pool.get('df.hr.classifier.scholarly.level')
        schol_level_ids = obj.search(cr, uid, [('name', '=', 'Universitario')])
        return schol_level_ids[0] if schol_level_ids else None

    _defaults = {
                 'company_id': lambda self, cr, uid, c: self.pool.get('res.company')._company_default_get(cr, uid, 'df.hr.position', context=c),
                 'scholarly_level_id': _get_default_scholarity_level,
    }

    def _check_position_unique(self, cr, uid, ids,context=None):
        """ Checks that position's name must be unique per company """
        obj = self.browse(cr, uid, ids[0])
        result = self.search(cr,uid,[('id','!=',obj.id),('name','=',obj.name),('company_id','=',obj.company_id.id)],context = context) #('salarial_group_id','=',obj.salarial_group_id.id)
        if result:
            return False
        return True

    _constraints = [
                      (_check_position_unique, 'The name must be unique per company!', []),
                   ]

df_hr_position()

STATES = [
   ('vacancy', 'Vacancy'),
   ('occupied', 'Occupied'),
]

class hr_job(osv.osv):
    """ Class that inherits from the original class of OpenERP.
    Includes several fields and reimplement functions according to Cuban procedures.
    """
    _inherit = "hr.job"

    def name_get(self, cr, uid, ids, context=None):
        if not ids:
            return []
        reads = self.read(cr, uid, ids, ['position_id', 'department_id'], context=context)
        res = []
        for record in reads:
            position_id = record['position_id']
            department_id = record['department_id']
            name = ''
            if position_id and department_id:
                name = position_id[1] + ' / ' + department_id[1]
            res.append((record['id'], name))
        return res

    def _get_state(self, cr, uid, ids, field_name=None, arg=None, context=None):
        """ Sets particular method for the selected state.
        @param field_name: Name of the field
        @param arg: User defined argument
        @return:  Dictionary of values
        """
        res = {}
        for job in self.browse(cr, uid, ids, context=context):
            if job.position_id.is_training:
                res[job.id] = 'vacancy'
            else:
                nb_employees = len(job.employee_ids or [])
                res[job.id] = 'occupied' if nb_employees >= job.no_approved_job else 'vacancy'
        return res

    def _function_no_of_occupied_job(self, cr, uid, ids, name=None, args=None, context=None):
        """ Computes the number of occupied and vacancy jobs.
        @param name: Name of the field
        @param args: User defined argument
        @return:  Dictionary of values
        """
        res = {}.fromkeys(ids,{})
        for job in self.browse(cr, uid, ids, context=context):
            res[job.id] = {'no_occupied_job':0,'no_vacancy_job':0}
            nb_employees = len(job.employee_ids or [])
            res[job.id]['no_occupied_job'] = int(nb_employees)
            if not job.position_id.is_training:
                res[job.id]['no_vacancy_job'] =  int(job.no_approved_job - nb_employees) if job.no_approved_job - nb_employees >= 0 else 0
            else:
                res[job.id]['no_vacancy_job'] = 0
        return res

    def _get_employee_ids(self, cr, uid, ids, context=None):
        """ Return a list of employees that have a job. """
        list_ids = []
        reads = self.pool.get('hr.employee').read(cr,uid,ids,['job_id'])
        for read in reads:
            if read['job_id']:
                list_ids.append(read['job_id'][0])
        return list_ids

    def _get_job_info(self, cr, uid, ids, name = None, args=None, context=None):
        """ Sets several fields for every object.
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: list of ID for setting the fields
        @param name: Name of the field
        @param args: User defined argument
        @param context: optional context arguments
        @return: Dictionary of values
        """
        res = {}
        for obj in self.browse(cr, uid, ids, context=context):
            res[obj.id] = {'salarial_group_id':None,'scholarly_level_id':None,'fcnt_occupt_cat_ids':'[]'}
            res[obj.id]['salarial_group_id'] = obj.position_id.salarial_group_id.id if obj.position_id and obj.position_id.salarial_group_id else None
            res[obj.id]['scholarly_level_id'] = obj.position_id.scholarly_level_id.id if obj.position_id and obj.position_id.scholarly_level_id else None
            occupt_cat_ids = []
            for cat in obj.position_id.salarial_group_id.occupational_cat_ids:
                occupt_cat_ids.append(cat.id)
            res[obj.id]['fcnt_occupt_cat_ids'] = str(occupt_cat_ids)
        return res

    def _get_jobs(self, cr, uid, ids, context=None):
        """ Return a list of job's ID whose position ID is in ids param """
        return self.pool.get('hr.job').search(cr,uid,[('position_id','in',ids)])

    def _get_job_ids(self, cr, uid, ids, context=None):
        """ Return a list of job's ID whose position ID is in a list
        of postion IDs whose salarial group ID is in ids param """
        pos_ids = self.pool.get('df.hr.position').search(cr,uid,[('salarial_group_id','in',ids)])
        return self.pool.get('hr.job').search(cr,uid,[('position_id','in',pos_ids)])

    def _get_position_dept_ids(self, cr, uid, ids, field_name=None, args=None, context=None):
        res = {}.fromkeys(ids,{'fcnt_dept_ids':'[]','fcnt_position_ids':'[]'})
        dept_ids = []
        pos_ids = []
        pos_training_ids  = self.pool.get('df.hr.position').search(cr,uid,[('is_training', '=', True)],context = context)
        for obj in self.browse(cr,uid,ids, context=context):
            if obj.department_id.id not in dept_ids:
                dept_ids.append(obj.department_id.id)
        for id in ids:
            res[id]['fcnt_dept_ids'] = str(dept_ids)
            res[id]['fcnt_position_ids'] = str(pos_training_ids)
        return res

    def search(self, cr, user, args, offset=0, limit=None, order=None, context=None, count=False):
        """ Override function search to add domains in accordance to the context """
        if context:
             if 'training' in context and context['training']:
                 args.append(['position_id.is_training','=',True])
             if 'offitial' in context and context['offitial']:
                 args.append(['position_id.is_training','=',False])
        return super(hr_job, self).search(cr, user, args, offset, limit, order, context, count)

    _columns = {
         'name': fields.char('Job Name', size=128),
         'position_id':fields.many2one('df.hr.position', 'Position', required=True),
         'department_id': fields.many2one('hr.department', 'Department', required=True,domain="[('company_id','=',company_id)]"),
         'occupational_cat_id': fields.many2one("df.hr.classifier.occupational.category", string = "Occupational Category",required = True),
         'salarial_group_id': fields.function(_get_job_info, string='Salary Group', type='many2one', relation="df.hr.salarial.group",
                                  store={
                                           'df.hr.position': (_get_jobs, ['salarial_group_id'], 10),
                                           'hr.job': (lambda self, cr, uid, ids, c=None: ids, ['position_id'], 10),
                                         }, multi = "_info"),
         'scholarly_level_id': fields.function(_get_job_info, string='Scholarly Level', type='many2one', relation="df.hr.classifier.scholarly.level",
                                  store={
                                           'df.hr.position': (_get_jobs, ['scholarly_level_id'], 10),
                                           'hr.job': (lambda self, cr, uid, ids, c=None: ids, ['position_id'], 10),
                                        }, multi = "_info"),
         'fcnt_occupt_cat_ids': fields.function(_get_job_info, type='char', method=True,multi = "_info"),
         'state_changed': fields.boolean('State changed'),
         'state': fields.function(_get_state, string='State', type='selection', selection=STATES,
                                  store={
                                           'hr.employee': (_get_employee_ids, ['job_id'], 10),
                                           'df.hr.position': (_get_jobs, ['no_approved_job','is_training'], 10),
                                           'hr.job': (lambda self, cr, uid, ids, c=None: ids, ['no_approved_job','state_changed'], 10),
                                         }),
         'no_approved_job': fields.integer ('Approved',),
         'no_occupied_job': fields.function(_function_no_of_occupied_job, type='integer', string='Occupied', help='Number of occupied position in the company',
                                            store={
                                                   'hr.job': (lambda self, cr, uid, ids, c=None: ids, ['no_approved_job','state_changed'], 10),
                                                   'df.hr.position': (_get_jobs, ['no_approved_job'], 10),
                                                   'hr.employee': (_get_employee_ids, ['job_id'], 10),
                                                   }, multi='_data'),
         'no_vacancy_job': fields.function(_function_no_of_occupied_job, type='integer', string="Vacancy", help='Number of vacancy position in the company',
                                            store={
                                                   'hr.job': (lambda self, cr, uid, ids, c=None: ids, ['no_approved_job','state_changed'], 10),
                                                   'df.hr.position': (_get_jobs, ['no_approved_job'], 10),
                                                   'hr.employee': (_get_employee_ids, ['job_id'], 10),
                                                   }, multi='_data'),
         'is_training': fields.related('position_id','is_training', string='Is Training', type='boolean'),
         'type_workforce': fields.many2one('df.hr.classifier.workforce.type',"Workforce Type", required=True),

         'work_day_off': fields.boolean('Work on Free Days'),
         'specific_job_function_ids': fields.many2many('df.hr.specific.job.function', 'df_hr_job_specific_function_relation', 'job_id', 'function_id', 'Specific Functions'),
         'fcnt_dept_ids': fields.function(_get_position_dept_ids, type='char', method=True,multi = "_get_pos_dept"),
         'fcnt_position_ids': fields.function(_get_position_dept_ids, type='char', method=True,multi = "_get_pos_dept"),
    }

    _defaults = {
        'state_changed': False,
        'no_approved_job': 1,
        'no_occupied_job': 0,
        'no_vacancy_job': 1,
        'state': 'vacancy',
        'fcnt_dept_ids': '[]',
        'fcnt_position_ids': '[]',
        'fcnt_occupt_cat_ids':'[]',
    }

    def create(self, cr, uid, vals, context = None):
        """ Updating the number of approved and vacancy jobs """
        if 'position_id' in vals and self.pool.get('df.hr.position').browse(cr,uid,vals['position_id']).is_training:
            vals['no_approved_job'] = vals['no_vacancy_job'] = 0
        return super(hr_job,self).create(cr, uid, vals, context = context)

    def write(self, cr, uid, ids, vals, context = None):
        """ Updating the number of approved and vacancy jobs """
        state_changed = self.read(cr,uid,ids[0],['state_changed'])['state_changed']
        vals['state_changed'] = not state_changed
        if 'position_id' in vals and self.pool.get('df.hr.position').browse(cr,uid,vals['position_id']).is_training:
            vals['no_approved_job'] = vals['no_vacancy_job'] = 0
        return super(hr_job,self).write(cr, uid, ids, vals, context = context)

    def on_change_no_approved_job(self, cr, uid, ids, no_approved_job, context=None):
        """ Sets the vacancy, number of approved jobs and number of vacancy jobs """
        res = {'value': {'state': 'vacancy','no_vacancy_job':0,'no_occupied_job':0}}
        for job in self.browse(cr, uid, ids, context=context):
            nb_employees = len(job.employee_ids or [])
            res['value']['no_occupied_job']  = nb_employees
            if job.position_id.is_training:
                res['value']['state']  = 'vacancy'
                res['value']['no_vacancy_job'] = 0
            else:
                res['value']['state']  = 'occupied' if nb_employees >= no_approved_job else 'vacancy'
                res['value']['no_vacancy_job']  = no_approved_job - nb_employees if no_approved_job >= nb_employees else 0
        return res

    def onchange_position(self, cr, uid, ids, position_id,department_id,occupational_cat_id, context=None):
        """ Updates several fields of the current job in the view. """
        res = {'value': {}}
        if position_id:
            position = self.pool.get('df.hr.position').browse(cr,uid,position_id)
            res['value']['name'] = position.name
            res['value']['salarial_group_id'] = position.salarial_group_id.id
            res['value']['scholarly_level_id'] = position.scholarly_level_id.id
            res['value']['is_training'] = position.is_training
            occupt_cat_ids = []
            for cat in position.salarial_group_id.occupational_cat_ids:
                occupt_cat_ids.append(cat.id)
            res['value']['fcnt_occupt_cat_ids'] = str(occupt_cat_ids)
            if position.is_training:
                res['value']['no_approved_job'] = 0
                res['value']['no_vacancy_job'] = 0
            if department_id and self.pool.get('hr.department').browse(cr,uid,department_id).category_id:
                res['value']['type_workforce'] = self.pool.get('hr.department').browse(cr,uid,department_id).category_id.id
        return res

    def _check_hr_job_position_depart(self, cr, uid, ids, context=None):
        """ Checks that position, department and occupational category must
        be unique per company.
        """
        for job in self.browse(cr, uid, ids):
            job_ids = self.search(cr, uid, [('id', '!=', job.id), ('position_id', '=', job.position_id.id),('occupational_cat_id', '=', job.occupational_cat_id.id), ('department_id', '=', job.department_id.id), ('company_id', '=', job.company_id.id)])
            if job_ids:
                return False
        return True

    def _check_no_approved_job(self, cr, uid, ids, context=None):
        """ Checks numbers """
        for job in self.browse(cr, uid, ids):
            if not job.position_id.is_training:
                nb_employees = len(job.employee_ids or [])
                if nb_employees > job.no_approved_job or job.no_approved_job <= 0:
                    return False
            else:
                if job.no_approved_job < 0:
                   return False
        return True

    def unlink(self,cr,uid,ids,context=None):
        """ Override function unlink to deny removing concepts that belong
            to the domain's application
        """
        for id in ids:
            if self.pool.get('hr.contract').search(cr,uid,[('job_id','=',id)]) \
            or self.pool.get('hr.employee').search(cr,uid,[('job_id','=',id)]):
                         raise osv.except_osv(_("Error"),_("The job %s can't be deleted because is used by other employees. Try deleting the employees first.") % self.name_get(cr,uid,[id])[0][1])
        return super(hr_job,self).unlink(cr, uid, ids, context = context)

    _constraints = [
         (_check_hr_job_position_depart, 'The position, occupational category and the department must be unique per company!', []),
         (_check_no_approved_job, 'The number of approved job must be greater than the number of occupied jobs or zero.', []),
    ]

hr_job()

class df_hr_experience(osv.osv):
    """ Store Skills Experience"""
    _name = 'df.hr.experience'
    _description = 'Skill Experience'
    _columns = {
         'name': fields.char('Experience', size=64, required=True),
    }
    _order = 'name'

    _constraints = [
        (_check_unique, 'Experience must be unique!', ['name'])
    ]

    _sql_constraints = [
         ('name_uniq', 'unique(name)', 'Experience must be unique!'),
    ]

df_hr_experience()

class df_hr_general_job_function(osv.osv):
    """ General Job Functions """
    _name = 'df.hr.general.job.function'
    _description = 'General Job Functions'
    _columns = {
         'name': fields.char('General Job Function', size=256, required=True),
    }
    _order = 'name'

    _constraints = [
        (_check_unique, 'The Job Function must be unique!', ['name'])
    ]

    _sql_constraints = [
         ('name_uniq', 'unique(name)', 'The Job Function must be unique!'),
    ]

df_hr_general_job_function()

class df_hr_specific_job_function(osv.osv):
    """ Specific Job Functions """
    _name = 'df.hr.specific.job.function'
    _description = 'Specific Job Functions'
    _columns = {
         'name': fields.char('Specific Job Function', size=256, required=True),
    }
    _order = 'name'

    _constraints = [
        (_check_unique, 'The Job Function must be unique!', ['name'])
    ]

    _sql_constraints = [
         ('name_uniq', 'unique(name)', 'The Job Function must be unique!'),
    ]

df_hr_specific_job_function()

class df_hr_working_condition(osv.osv):
    """ Working Conditions """
    _name = 'df.hr.working.condition'
    _description = 'Working Conditions'
    _columns = {
         'name': fields.char('Working Condition', size=64, required=True),
    }
    _order = 'name'

    _constraints = [
        (_check_unique, 'Working Condition must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_uniq', 'unique(name)', 'Working Condition must be unique!'),
    ]

df_hr_working_condition()

class df_hr_working_risk(osv.osv):
    """ Working Risks """
    _name = 'df.hr.working.risk'
    _description = 'Working Risk'
    _columns = {
         'name': fields.char('Working Risk', size=64, required=True),
    }
    _order = 'name'

    _constraints = [
        (_check_unique, 'Working Risk must be unique!', ['name'])
    ]

    _sql_constraints = [
         ('name_unique', 'unique(name)', 'Working Risk must be unique!'),
    ]

df_hr_working_risk()

class df_hr_physical_requirement(osv.osv):
    """ Physical Requirements for the Job """
    _name = 'df.hr.physical.requirement'
    _description = 'Physical Requirements for the Job'
    _columns = {
         'name': fields.char('Physical Requirement', size=64, required=True),
     }
    _order = 'name'

    _constraints = [
        (_check_unique, 'Physical Requirement must be unique!', ['name'])
    ]

    _sql_constraints = [
         ('name_uniq', 'unique(name)', 'Physical Requirement must be unique!'),
    ]

df_hr_physical_requirement()

class df_hr_responsibility_requirement(osv.osv):
    """ Responsibility Requirements for the Job """
    _name = 'df.hr.responsibility.requirement'
    _description = 'Responsibility Requirements for the Job'
    _columns = {
         'name': fields.char('Responsibility Requirement', size=64, required=True),
    }
    _order = 'name'

    _constraints = [
        (_check_unique, 'Responsibility Requirement must be unique!', ['name'])
    ]

    _sql_constraints = [
         ('name_uniq', 'unique(name)', 'Responsibility Requirement must be unique!'),
    ]

df_hr_responsibility_requirement()


class df_hr_knowledge(osv.osv):
    """ Knowledges """
    _name = 'df.hr.knowledge'
    _description = 'Knowledges'
    _columns = {
        'name': fields.char('Knowledge', size=64, required=True),
    }
    _order = 'name'

    _constraints = [
        (_check_unique, 'Knowledge must be unique!', ['name'])
    ]

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Knowledge must be unique!'),
    ]

df_hr_knowledge()

class df_hr_knowledge_profile(osv.osv):
    """ Required Knowledges for the Job Profile """
    _name = 'df.hr.knowledge.profile'
    _description = ' '
    _rec_name = "knowledge_id"
    _columns = {
         'experience_id': fields.many2one('df.hr.experience', 'Experience', required=True),
         'profile_id': fields.many2one('df.hr.skill.profile', 'Competence Profile', required=True),
         'knowledge_id': fields.many2one('df.hr.knowledge', 'Knowledge', required=True),
    }
    _order = 'profile_id'

    _sql_constraints = [
         ('knowledge_unique', 'unique(experience_id,profile_id,knowledge_id)', 'Knowledge and Experience per Competence Profile must be unique!'),
    ]

    _defaults = {
           'profile_id' : lambda self, cr, uid, context : context['profile_id'] if context and 'profile_id' in context else None,
    }

df_hr_knowledge_profile()


class df_hr_skill_profile(osv.osv):
    """ Skill Profiles """
    _name = 'df.hr.skill.profile'
    _description = 'Skill Profile'
    _rec_name = "position_id"

    _columns = {
         'position_id': fields.many2one('df.hr.position', 'Position', readonly=True, required=True,ondelete="cascade"),
         'academic_degree_id': fields.many2one('df.hr.classifier.academic.degree', 'Academic Degree'),
         'educat_category_id': fields.many2one('df.hr.classifier.scholarly.level', 'Educational Category'),
         'experience_level_id': fields.many2one('df.hr.experience', 'Experience Level'),
         'knowledge_ids': fields.one2many('df.hr.knowledge.profile', 'profile_id', 'Knowledges'),
    }

    def _get_default_position(self, cr, uid, context):
        """ Computes the default position for 'position_id' field. """
        pos_id = None
        if 'pos_id' in context:
            pos_id = int(context['pos_id'])
        return pos_id

    _defaults = {
         'position_id' :  _get_default_position,
    }

df_hr_skill_profile()

