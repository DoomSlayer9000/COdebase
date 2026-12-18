'''
Created on Sep 13, 2013

@author: adre
'''

from osv import osv, fields
from tools.translate import _


class df_internal_control_unit_process_responsible(osv.osv):

    _name = 'df.internal.control.unit.process.responsible'
    _description = 'Unit Process Responsible'
    _columns = {
        'organizational_unit_id':
            fields.many2one('df.internal.control.organizational.unit', 'Organizational Unit', required=True),
        'process_id':
            fields.many2one('df.internal.control.process', 'Process', required=True),
        'responsible_id':
            fields.many2one('hr.employee', 'Process Responsible', required=True),
        'company_id':
            fields.related('organizational_unit_id', 'company_id', type='many2one', relation='res.company',
                           string='Company', store=True, readonly=True)

    }

    def onchange_responsible(self, cr, uid, ids, organizational_unit_id, context=None):
        values = {}
        if organizational_unit_id:
            org_unit = self.pool.get('df.internal.control.organizational.unit').\
                                    browse(cr, uid, organizational_unit_id)

            activity_found = False
            if context.get('subprocess_ids', False):
                lst_subprocess = []
                lst_subprocess = [subprocess[1] for subprocess in context['subprocess_ids']]
                activity_ids = [activity.id for activity in org_unit.activity_ids]
                subprocess_objs = self.pool.get('df.internal.control.subprocess').\
                                                browse(cr, uid, lst_subprocess)
                for subprocess in subprocess_objs:
                    for activity in subprocess.activity_ids:
                        if activity.id in activity_ids:
                            activity_found = True
                            break

            if not activity_found:
                values = {
                    'warning': {
                            'title': _('Error'),
                            'message': _('The Organizational Unit (%s) is not related to any of this activities')
                                        % (org_unit.name)
                    }, 'value': {
                            'responsible_id': None,
                            'organizational_unit_id': None,
                    }
                }
            else:
                values = {
                          'domain': {
                                'responsible_id': [('company_id', '=', org_unit.company_id.id)]
                        }, 'value': {
                                'responsible_id': None
                        }
                }
        return values

    def onchange_get_activities_per_process(self, cr, uid, ids, process_id, context=None):
        values = {}
        activity_found = False
        if context.get('activities'):
            process_obj = self.pool.get('df.internal.control.process').browse(cr, uid, process_id)
            subprocess_ids = [subprocess.id for subprocess in process_obj.subprocess_ids]
            activities = self.pool.get('df.internal.control.activity').\
                            search(cr, uid, [('subprocess_id', 'in', subprocess_ids)])
            lst_activities = [activity[2][0] for activity in context['activities']]

            for activity in lst_activities:
                if activity in activities:
                    activity_found = True

        if not activity_found:
            values = {
                    'warning': {
                            'title': _('Error'),
                            'message': _('The Process (%s) is not related to any of this activities')
                                        % (process_obj.name)
                    }, 'value': {
                            'responsible_id': None,
                            'process_id': None,
                    }
            }
        return values

    _sql_constraints = [('unit_uniq', 'unique (process_id, organizational_unit_id)',
                         'The Organizational Unit must be unique !')]

df_internal_control_unit_process_responsible()


class df_internal_control_unit_subprocess_responsible(osv.osv):

    _name = 'df.internal.control.unit.subprocess.responsible'
    _description = 'Unit Subprocess Responsible'
    _columns = {
        'organizational_unit_id':
            fields.many2one('df.internal.control.organizational.unit', 'Organizational unit', required=True),
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess', 'Subprocess', required=True),
        'responsible_id':
            fields.many2one('hr.employee', 'Subprocess Responsible', required=True),
        'company_id':
            fields.related('organizational_unit_id', 'company_id', type='many2one', relation='res.company',
                           string='Company', store=True, readonly=True)
     }

    def onchange_responsible(self, cr, uid, ids, organizational_unit_id, context=None):
        values = {}
        if organizational_unit_id:
            org_unit = self.pool.get('df.internal.control.organizational.unit').\
                            browse(cr, uid, organizational_unit_id)

            activity_found = False
            if context.get('activities', False):
                lst_activities = []
                lst_activities = [activity[1] for activity in context['activities']]
                activity_ids = [activity.id for activity in org_unit.activity_ids]
                for activity in lst_activities:
                    if activity in activity_ids:
                        activity_found = True
                        break

            if not activity_found:
                values = {
                    'warning': {
                            'title': _('Error'),
                            'message': _('The Organizational Unit (%s) is not related to any of this activities') 
                                        % (org_unit.name)
                    }, 'value': {
                            'responsible_id': None,
                            'organizational_unit_id': None,
                    }
                }
            else:
                values = {
                    'domain': {
                            'responsible_id': [('company_id', '=', org_unit.company_id.id)]
                    }, 'value': {
                            'responsible_id': None
                    }
                }
        return values

    def onchange_get_activities_per_subprocess(self, cr, uid, ids, subprocess_id, context=None):
        values = {}
        activity_found = False
        if context.get('activities'):
            lst_activities = [activity[2][0] for activity in context['activities']]
            activities = []
            activities = self.pool.get('df.internal.control.activity').\
                            search(cr, uid, [('subprocess_id', '=', subprocess_id)])
            for activity in lst_activities:
                if activity in activities:
                    activity_found = True

        if not activity_found:
            values = {
                'warning': {
                        'title': _('Error'),
                        'message': _('The Subprocess (%s) is not related to any of this activities')
                                    % (self.pool.get('df.internal.control.subprocess').\
                                        browse(cr, uid, subprocess_id).name)
                }, 'value': {
                        'responsible_id': None,
                        'subprocess_id': None,
                }
        }
        return values

    _sql_constraints = [
                        ('unit_uniq', 'unique (subprocess_id, organizational_unit_id)',
                         'The Organizational Unit must be unique !')
                       ]

df_internal_control_unit_subprocess_responsible()
