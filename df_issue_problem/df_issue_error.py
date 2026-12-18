# -*- coding: utf-8 -*-
'''
Created on 24/09/2012

@author: lian
'''
from osv import osv
from osv import fields
from openerp.tools.translate import _

IMPACTS = [
    ('low', 'Low'),
    ('medium', 'Medium'),
    ('high', 'High')
]

AVAILABLE_STATES = [
    ('identified', 'Identified'),
    ('evaluated', 'Evaluated'),
    ('checked', 'Checked'),
    ('closed', 'Closed'),
]

class df_issue_error(osv.osv):
    """
    Defines the issue error
    """
    _name = 'df.issue.error'
    _description = 'df.issue_error'
    
    def _auto_init(self, cr, context=None):
        super(df_issue_error, self)._auto_init(cr, context)
        # Use unique index to implement unique constraint on the lowercase name (not possible using a constraint)
        cr.execute("SELECT indexname FROM pg_indexes WHERE indexname = 'issue_error_uniq'")
        if not cr.fetchone():
            cr.execute('CREATE UNIQUE INDEX "issue_error_uniq" ON df_issue_error (upper(name))')

    def unlink(self, cr, uid, ids, context=None):        
        """ 
        Overrides the function to remove the issue error object   
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs        
        :param dict context: context arguments, like lang, time zone
        :return: Returns a call to the unlink function of the superclass
        :raise exception: if there are error evaluation related with this issue error
        """
        for element in ids :
            so = self.pool.get('df.issue.error.evaluate').search(cr, uid, [('error_id', '=', element)])
            if so  : 
                raise osv.except_osv(_('Error ! '), _('You cannot delete ,There are error evaluations related'))
               
        return super(df_issue_error, self).unlink(cr, uid, ids)
    
    _columns = {
       'name': fields.char('Description', size = 128, required = True,
                             help = 'Full error description.'),
       'solutions': fields.text('Temporary Solutions', required = True,
                                  help = 'Temporary solutions.'),
       'state': fields.selection(AVAILABLE_STATES, 'State', size = 16,
                                                             readonly = True,),         
    }
    
#    _sql_constraints = [
#        ('error_uniq', 'unique(name)', _('Duplicated Error description.'))
#    ]

df_issue_error()


class df_issue_error_evaluate(osv.osv):
    """
    Defines the issue error evaluation
    """
    _name = 'df.issue.error.evaluate'
    _description = 'df.issue_error_evaluate'

    
    _columns = {
       'error_id': fields.many2one('df.issue.error', 'Error',
                                   help = 'Error evaluated.', required = True),
       'evaluation': fields.text('Evaluation', required = True,
                                   help = 'Evaluation for the known error.'),
       'cost': fields.float('Cost', required = True,
                              help = 'Cost for solving the known error.'),
       'impact': fields.selection(IMPACTS, 'Impact', required = True,
                             help = "Classify the error's impact level."),
       
    }
    
    _sql_constraints = [
        ('error_uniq', 'unique (error_id)', _('There is already an evaluation concerning that error'))
    ]

df_issue_error_evaluate()

class df_issue_error_optimal_solution(osv.osv):
    """
    Defines the issue error optimal solution
    """
    _name = 'df.issue.error.optimal.solution'
    _description = 'df.issue_error_optimal_solution'

    _columns = {
       'error_id': fields.many2one('df.issue.error', 'Error',
                        help = 'Error associated with the optimal solution.', required = True),
       'optimal_solution': fields.text('Solution Description', required = True,
         help = 'Solution found to be optimal for the known error.'),
    }
    
    _sql_constraints = [
        ('optimal_solution_uniq', 'unique (error_id,optimal_solution)',
         _('Duplicated Optimal Solution for the Error !')),]

df_issue_error_optimal_solution()

class df_issue_error_post_implementation_revision(osv.osv):
    """
    Defines the issue error post implementation revision
    """
    _name = 'df.issue.error.post.implementation.revision'
    _description = 'df.issue_error_post_implementation_revision'

    _columns = {
       'error_id': fields.many2one('df.issue.error', 'Error',
                 help = 'Error associated to the post-implementation revision.', required = True),
       'post_implementation_revision': fields.text('Revision Description', required = True,
                   help = 'Results for the post-implementation revision.'),
    }
    
    _sql_constraints = [
        ('code_company_uniq', 'unique (error_id, post_implementation_revision)',
         _('Duplicated Post Implementation Revision for the Error !')),
       
    ]

df_issue_error_post_implementation_revision()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
