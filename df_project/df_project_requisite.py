from osv import fields,osv
import time
from datetime import datetime, date


class df_project_requisite(osv.osv):

    """ Inherits partner and adds Tasks information in the partner form """
    _name = "df.project.requisite"
    _columns = {
        'name': fields.char('Requisite Name', required=True, size=100),
        'description': fields.text('Description'),
        'requisite_type':fields.many2one('df.project.requisite.type', 'Type', required=True, select=True),
        'date': fields.date('Create Date', select=True),
        'requisite_id': fields.one2many('df.project.requisite.rel', 'requisite_id', "Requisite Project"),
    }
    
    def on_change_project(self, cr, uid, ids, project_id, context=None):
        return {}
    
    _defaults = {
        'date': lambda *a: time.strftime('%Y-%m-%d %H:%M:%S')
    }
    
    _sql_constraints = [
        ('name_requisite_unique', 'unique (name)', 'The name of the requisite must be unique!'),
        ('description_requisite_unique', 'unique (description)', 'The description of the requisite must be unique!')
    ]

df_project_requisite()


class df_project_requisite_rel(osv.osv):

    """ Inherits partner and adds Tasks information in the partner form """
    _name = "df.project.requisite.rel"
    _description = 'Requisite'
    _columns = {
        'requisite_id': fields.many2one('df.project.requisite', 'Requisite Name',required=True),
        'project_id': fields.many2one('project.project', 'Project Name',required=True ),
        'complexity_id': fields.many2one('df.project.complexity.requisite', 'Complexity'),
        'priority_id': fields.many2one('df.project.requisite.priority', 'Priority'),
        'state_id': fields.many2one('df.project.requisite.state', 'State',required=True),
    }
    
    _sql_constraints = [
        ('requisite_project_unique', 'unique (project_id, requisite_id)', 'Same requisite (requisite name) cannot be added twice to the project!')
    ]
    
df_project_requisite_rel()

class project(osv.osv):
    _inherit = "project.project"
    _columns = {
        'project_requisite_rel': fields.one2many('df.project.requisite.rel', 'project_id', "Project Requisite"),
    }
project()


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
