# -*- coding: utf-8 -*-
from osv import osv
from osv import fields
from df_issue import df_issue_constant
from tools.translate import _
import time

AVAILABLE_STATES = [
    ('draft', 'Draft'),
    ('active', 'Active'),
    ('error', 'Known error'),
    ('pending', 'Pending'),
    ('closed', 'Closed'),
]


class df_issue_problem(osv.osv):
    
    """ An Issue Problem class. 
    """
     
    _name = 'df.issue.problem'
    _description = 'df.issue_problem'

    def select_causes(self, cr, uid, ids, context = None):
        """ Function show the causes form
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param context: optional context arguments, like lang, time zone
        @return: Causes form.
        """
        return {
            'name': 'Causes',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df.issue.problem.diagnostic',
            'type': 'ir.actions.act_window',
            'domain': [],
            'target': 'new'
                }

    def create(self, cr, uid, vals, context = {}):
        
        date=time.strftime('%Y-%m-%d').split('-')
        code='df_issue_problem-' + str(date[0])
        sequence_name=code
        prefix='INP-'
        suffix = '-'+ str(date[0])
        sequence_type_ids = self.pool.get('ir.sequence.type').search(cr, uid,
                                                     [('code', '=', code)])
        if not sequence_type_ids:
            self.pool.get('ir.sequence.type').create(cr, uid,
                                         {'name':sequence_name , 'code':code})
        
        sequence_ids = self.pool.get('ir.sequence').search(cr, uid,
                         [('code', '=', code), ('name', '=', sequence_name) ])
        if not sequence_ids:
            self.pool.get('ir.sequence').create(cr, uid,
                         {'name':sequence_name, 'code':code,'suffix' :suffix,
                                                             'prefix' :prefix})

        number = self.pool.get('ir.sequence').get(cr, uid, code)
        vals['ref'] = number
        
        if self._can_change_to_known_error(None, vals):
            vals['state'] = "error"
        else:
            vals['state'] = "active"

        return super(df_issue_problem, self).create(cr, uid, vals, context)

    def write(self, cr, uid, ids, vals, context = {}):
        problem = self.browse(cr, uid, ids[0])

        # Chequeamos que no se esté cambiando el estado, si es asi,
        # no podemos hacer un cambio de estado por nuestra cuenta
        if 'state' not in vals:
            if self._can_change_to_known_error(problem, vals):
                vals['state'] = "error"
            else:
                vals['state'] = "active"

        return super(df_issue_problem, self).write(cr, uid, ids, vals, context)

    def case_reset(self, cr, uid, ids, *args):
        
        """ Action to execute when the reset button is pressed on UI
        @param self: The self object of class Python
        @param cr: the  cursor
        @param ids: List of IDs.
        @param *args:
        """ 
        
        self.write(cr, uid, ids, {'state': 'active'})
        return True

    def case_close(self, cr, uid, ids, *args):
        
        """ Action to execute when the close button is pressed on UI
        @param self: The self object of class Python
        @param cr: the  cursor
        @param ids: List of IDs.
        @param *args:
        """ 
        
        self.write(cr, uid, ids, {'state': 'closed'})

    # Determina si se puede pasar al estado de Error Conocido, deben cumplirse ambas:
    # 1- Hay al menos un Error
    # 2- Existe una Solución Temporal o un Diagnóstico
    def _can_change_to_known_error(self, problem, values):
        
        """ Function to detect if the problem can get changed to known problem 
        @param self: The self object of class Python
        @param problem: the problem instance
        @param value: the value
        """ 
        
        has_solution = ('solution' in values and values['solution'] != False)
        has_diagnostics = ('causes' in values and values['causes'] != False)

        if problem != None:
            # errors_ids puede existir en values cuando se ADICIONAN errores o cuando se ELIMINAN!
            # Si existe, chequeamos si es un arreglo vacio - si lo es, es que no hay errores,
            # o sea, se ELIMINARON todos los que existían
            if 'errors_ids' in values:
                has_errors = len(values['errors_ids'][0][2]) != 0
            else:
                has_errors = (problem.errors_ids != False and len(problem.errors_ids) != 0)

            has_solution = has_solution or (problem.solution != False)
            has_diagnostics = has_diagnostics or (problem.causes != False)
        else:
            has_errors = ('errors_ids' in values and len(values['errors_ids'][0][2]) != 0)

        return has_errors and (has_solution or has_diagnostics)

    # Revisamos todos los Issues asociados a un Problema,
    # a aquellos que no tienen Solucion les asignamos una Respuesta
    # lo ponemos como Solved y lo cerramos
    def _close_all_related_issues(self, cr, uid, problem, close_date, context):
        
        """ Function to close all issues related to this problem 
        @param self: The self object of class Python
        @param cr: the  cursor
        @param uid: the user id
        @param ids: List of IDs.
        @param close_date: the close date
        @param context: optional context arguments, like lang, time zone
        """  
        
        for issue_support in problem.issues_ids:
            if issue_support.solution != 'Solved':
                # Le asignamos al Issue una Response con la Solucion Temporal del Problem
                values = {
                    'name': problem.solution,
                    'date': close_date,
                    'issue_ids': [issue_support.id]
                }
                self.pool.get('df.issue.support.response').create(cr, uid, values, context)

            # En este punto el issue_support esta Solved: lo cerramos
            issue_support.solution_date = close_date
            issue_support.case_close_support(cr, uid, issue_support.id, context)

    # Determina si TODOS los Issues asociados a un Problema estan Resueltos.
    # -Si alguno de los Issues no tiene Fecha de Contacto, se lanza una excepción.
    # -Si alguno de los Issues no está Resuelto y el Problema tampoco tiene Solucion Temporal, se lanza una excepción.
    def _detect_unsolved_issues(self, problem):
        
        """ Function to detect if there still some unsolved issues related to this problem 
        @param self: The self object of class Python
        @param problem: the problem instance
        """  
        all_issues_solved = True

        # Revisamos todos los Issues asociados al Problema, al final de este ciclo all_issues_solved indica si
        # todos los Issues estan Resueltos o no
        # Si a alguno le falta la Fecha de Contacto (response_date) lanzamos una excepcion
        for issue_support in problem.issues_ids:
            if issue_support.solution != 'solved':
                first_not_solved_ref = issue_support.ref
                all_issues_solved = False
                break
            elif not issue_support.response_date:
                raise osv.except_osv(_('Problem closing'),
                  _('Associated Issue with Reference ' + issue_support.ref + ' does not has Contact Date.'))

        # Si existe algún Issue sin Solución y además el Problema no tiene Solución Temporal,
        # se lanza una excepción
        if not all_issues_solved and not problem.solution:
            raise osv.except_osv(_('Problem closing'),
                  _('Associated Issue with Reference ' + first_not_solved_ref + ' does not has been solved yet. ' +
                    'Please, add a Solution to this Issue or add a Temporary Solution to the Problem' +
                    '(will be applied to ALL the unsolved associated Issues).'))

        return all_issues_solved

    # Verificamos si no existe algún Cambio asociado al Problema, si no lo hay, se pasa al estado Closed,
    # si hay alguno asociado, se lanza una excepción
    def _close_all_related_changes(self, cr, uid, ids, close_date, context={}):
      
        """ Function to close all changes related to this problem 
        @param self: The self object of class Python
        @param cr: the  cursor
        @param uid: the user id
        @param ids: List of IDs.
        @param close_date: the close date
        @param context: optional context arguments, like lang, time zone
        """  
        
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang'] = user.context_lang
        
        change = self.pool.get('df.issue.change.change')
        if change != None:
            changes = change.search(cr, uid, [('problem', '=', ids[0])])

            if changes != [] or len(changes) > 0:
                raise osv.except_osv(_('Problem closing'),
                                 _('Some Change is referencing this Problem. You must close it before you can close this Problem.'))
                
        self.write(cr, uid, ids, {'state': 'closed', 'closed_date': close_date})
                
        
        
#        if self.pool.get('df.issue.change.change').search(cr, uid, [('problem', '=', ids[0])]):
#            raise osv.except_osv(_('Problem closing'),
#                                 _('Some Change is referencing this Problem. You must close it before you can close this Problem.'))
#        else:
#            self.write(cr, uid, ids, {'state': 'closed', 'closed_date': close_date})

    def case_direct_close(self, cr, uid, ids, context = None):
        
        """ Action to execute when the close button is pressed on UI
        @param self: The self object of class Python
        @param cr: the  cursor
        @param uid: the user id
        @param ids: List of IDs.
        @param *args:
        """  
        
        close_date = time.strftime('%Y-%m-%d %H:%M:00')

        problem = self.browse(cr, uid, ids[0])

        # Verificamos si hay Incidentes asociados al Problema - si no hay se lanza una excepción
        #if problem.issues_ids == None or len(problem.issues_ids) == 0:
        #    raise osv.except_osv(_('Problem closing'),
        #                         _("The Problem doesn't has any associated Issue. Please, add at least one Issue."))

        # Detectamos si TODOS los Incidentes asociados tienen una Solucion
        all_issues_solved = self._detect_unsolved_issues(problem)

        # Si existe al menos un Issue sin resolver pero SÍ tenemos una Solucion Temporal en el Problema,
        # asignamos Respuestas y cerramos todos los Issues relacionados
        if not all_issues_solved and problem.solution:
            self._close_all_related_issues(cr, uid, problem, close_date, context)

        # Cerramos todos los Cambios asociados al Problema
        self._close_all_related_changes(cr, uid, ids, close_date)
        self.write(cr, uid, ids, {'state': 'closed'})

    def check_date_consistency(self, cr, uid, ids, context = None):
        
        """ Constraint function to determine if a date range its correct
        @param self: The self object of class Python
        @param cr: the  cursor
        @param ids: List of IDs.
        @param context: optional context arguments, like lang, time zone:
        """ 
        
        create_date = self.read(cr, uid, ids[0], ['creation_date'])
        close_date = self.read(cr, uid, ids[0], ['closed_date'])
        if close_date['closed_date'] and  create_date['creation_date'] > close_date['closed_date']:
            return False
        return True

    _columns = {
            'name': fields.char('Name', size = 128, required = True),
            'type': fields.selection(df_issue_constant.TYPES, 'Type', size = 15,
                                                     required = True),
            'description': fields.text('Description', size = 128,
                                                    required = True),
            'conditions': fields.char('Conditions', size = 128,
                            help = "Conditions in which the problem occurs."),
            'causes': fields.text('Causes', size = 128,
                                            help = "Causes of the problem."),
            'impact': fields.selection(df_issue_constant.IMPACTS, 'Impact',
                                       size = 16),
            'priority': fields.selection(df_issue_constant.PRIORITIES,
                                         'Priority', size = 16),
            'affected_service': fields.char('Affected Service', size = 128),
            'issues_ids':fields.many2many('df.issue.support',
                                      'df_issue_rel_issue_problem', 'id_issue',
                                      'id_problem', ''),
            'errors_ids':fields.many2many('df.issue.error',
                                          'df_issue_rel_error_problem',
                                       'id_error', 'id_problem', ''),
            'human_resources':fields.many2many('hr.employee',
                                        'df_issue_rel_human_resources_problem',
                                     'id_human_resources', 'id_problem', ''),
            'material_resources':fields.one2many('df.issue.asset', 'problem_id', ''),
            'creation_date': fields.datetime('Create Date', required = True),
            'closed_date': fields.datetime('Closed Date'),
            'state': fields.selection(AVAILABLE_STATES, 'State', size = 16,
                                                             readonly = True,
               help = 'The state is set to \'Active\', when a case is created.\
               \nIf there are workarounds is classified as a  \'Known error\'.\
                                \nIf the problem is solved is \'Closed\'.'),
            'solution': fields.text('Temporal Solution', size = 128,
                                    help = "Problem's temporals solutions."),
            'ref': fields.char('Reference', size=128, readonly = True,
                            store = True),
            'company_id': fields.many2one('res.company', 'Company', readonly=True),        
    }

    _defaults = {
        'impact': lambda *args: 'low',
        'priority': lambda *args: 'low',
        'state': lambda *a: 'active',
        'creation_date': lambda *a: time.strftime('%Y-%m-%d %H:%M:00'),
        'company_id': lambda self, cr, uid,
            context: self.pool.get('res.company')._company_default_get(cr,
                                                 uid, 'df.issue.service.order.base',
                                                 context=context)
    }
    
    _sql_constraints = [
        ('ref_issue_problem_uniq', 'unique (ref)',_('Duplicated Issue Problem Primary Key!')),
    ]

    _constraints = [
        (check_date_consistency, _('Creation date cannot be greater than close date'), ['creation_date', 'closed_date']),
    ]

df_issue_problem()


class df_issue_asset(osv.osv):
    
    """
    An asset class involved in the problem
    """
    
    _name = 'df.issue.asset'
    _description = 'Asset'

    _columns = {
        'name':fields.many2one('product.product', 'Product', required=True),
        'problem_id':fields.many2one('df.issue.problem', 'Problem'),
        'product_req': fields.float('Product Req', required=True),
        'product_qty': fields.float('Product Qty', required=True),
        'amount': fields.integer('Amount', size = 128, required = True),
        'mu': fields.many2one('product.uom', 'Measuring unit'),
    }

    _defaults = {        
        'product_req': 0.0,     
        'product_qty': 0.0,     
    }

    _sql_constraints = [
        ('product_uniq', 'unique (name, problem_id)', _('The Product can not be duplicated in the same Problem.'))
    ]

    def onproduct_changed(self, cr, uid, ids, product_id):
        """ Action to execute when the product combo has changed
        @param self: The self object of class Python
        @param cr: the  cursor
        @param uid: the user id
        @param ids: List of IDs.
        @param  product_id: the product involved id
        """ 
        
        product = self.pool.get('product.product').browse(cr, uid, product_id)
        value = {
          'amount': product.lst_price,
          'mu': product.uom_id.id
        }

        return {'value': value}

df_issue_asset()



class df_issue_problem_diagnostic(osv.osv):
    """
    A problem  diagnostic
    """
    _name = 'df.issue.problem.diagnostic'
    _description = 'Issue Problem Diagnostic'

    _columns = {
            'name': fields.char('Cause', size = 128, required = True),
    }
df_issue_problem_diagnostic()
