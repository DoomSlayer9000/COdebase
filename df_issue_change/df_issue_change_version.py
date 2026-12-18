# -*- coding: utf-8 -*-
'''
Created on 27/09/2012

@author: lian
'''

from osv import osv
from osv import fields
from time import localtime, strftime
import time
from openerp.tools.translate import _


CLASSIFICATION = [
    ('major_edition', 'Major Edition'),
    ('minor_edition', 'Minor Edition')
]

EDITION_STATE = [
    ('registered', _('Registered')),
    ('validated', _('Validated')),
    ('reverted', _('Reverted')),
    ('closed', _('Closed'))
]

class df_issue_change_version(osv.osv):
    """
    Class that stores the versions that have been made from a plan change. 
    The release contains the plans for change, implementation and restoration.
    """
    
    _name = 'df.issue.change.version'
    _description = 'Change Version'

    def _auto_init(self, cr, context=None):
        super(df_issue_change_version, self)._auto_init(cr, context)
        # Use unique index to implement unique constraint on the lowercase name (not possible using a constraint)
        cr.execute("SELECT indexname FROM pg_indexes WHERE indexname = 'issue_change_version_uniq'")
        if not cr.fetchone():
            cr.execute('CREATE UNIQUE INDEX "issue_change_version_uniq" ON df_issue_change_version (upper(ref))')

    # Antes de guardar la Version, la pasamos a estado Registered
    def create(self, cr, uid, vals, context = None):
        """ Override function create to 
            change the state of de version to registered
            :param self: The self object of class Python
            :param cr: A database cursor
            :param integer uid: ID of the user currently logged in
            :param ids: List of ID
            :param dict vals: field values for new record
            :param dict context: optional context arguments, like lang, time zone
            :return: id of new record created
            :rtype: integer
        """
        
        date = time.strftime('%Y-%m-%d').split('-')
        code = 'df_issue_change_version-' + str(date[0])
        sequence_name = code
        prefix = 'VER-'
        suffix = '-' + str(date[0])
        sequence_type_ids = self.pool.get('ir.sequence.type').search(cr, uid,
                                                     [('code', '=', code)])
        if not sequence_type_ids:
            self.pool.get('ir.sequence.type').create(cr, uid,
                                         {'name':sequence_name , 'code':code})
        
        sequence_ids = self.pool.get('ir.sequence').search(cr, uid,
                         [('code', '=', code), ('name', '=', sequence_name) ])
        if not sequence_ids:
            self.pool.get('ir.sequence').create(cr, uid,
                         {'name':sequence_name, 'code':code, 'suffix' :suffix, 'prefix' :prefix})

        number = self.pool.get('ir.sequence').get(cr, uid, code)
        vals['ref'] = number
        
        vals['state'] = 'registered'
        return super(df_issue_change_version, self).create(cr, uid, vals, context = context)

    def write(self, cr, uid, ids, vals, context = {}):       
        record = self.browse(cr, uid, ids)[0]
        if not record.ref or record.ref == None:
            date = time.strftime('%Y-%m-%d').split('-')
            code = 'df_issue_change_version-' + str(date[0])
            sequence_name = code
            seq_id = self.pool.get('ir.sequence').search(cr, uid,
                                             [('name', '=', sequence_name)])[0]
            seq_number = self.pool.get('ir.sequence').get_id(cr, uid,
                                                              seq_id, 'id=%s')
            vals['ref'] = seq_number
        return super(df_issue_change_version, self).write(cr, uid, ids, vals, context)

    def case_validate(self, cr, uid, ids, *args):
        """ Function to change the state of the version to validated
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
        self.write(cr, uid, ids, {'state': 'validated'})

    def case_close(self, cr, uid, ids, *args):
        """ Function to change the state of the version to closed
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
        version = self.browse(cr, uid, ids[0])
               
        version.change_plan_id.close_changes(cr, uid, version.change_plan_id.id)

        self.write(cr, uid, ids, {'state': 'closed'})

    def case_revert(self, cr, uid, ids, *args):
        """ Function to change the state of the version to reverted
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
        version = self.browse(cr, uid, ids[0])

        self.write(cr, uid, ids, {'state': 'reverted'})
        
    def _check_create_date(self, cr, uid, ids, context=None):
        """ Function to validate that the start date of version cannot be bigger to end date
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns false when the start date of version is greater than 
                 end date.
        :rtype: boolean
        """
        context= context or {};
        for version in self.read(cr, uid, ids, ['start_date','end_date'], 
                               context=context):
            if  version['start_date'] and version['end_date']:
                if time.strptime(version['end_date'],'%Y-%m-%d %H:%M:%S')  <= \
                   time.strptime(version['start_date'],
                                 '%Y-%m-%d %H:%M:%S'):
                    return False
        return True

    def _msg_create_date(self, cr, uid, ids, context=None):
        """ Function to display an error message found validating start and 
            end dates for version
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Return an exception
        :rtype: raise
        :raise Error: It occurs when the start date is greater than the end date
        """
        raise osv.except_osv('Error :', 'The start date cannot be bigger to end date.')

    _columns = {
        'ref': fields.char('Reference', size=128, readonly = True,
                    store = True),
        'name': fields.text('Description', required = True),
        'change_plan_id': fields.many2one('df.issue.change.plan', 'Change Plan',
                                           required = True),
        'implementation_plan_id': fields.many2one('df.issue.change.implementation.plan',
                                     'Implementation Plan', required = True),
        'restoration_plan_id': fields.many2one('df.issue.change.restoration.plan',
                                         'Restoration Plan', required = True),
        'development_requirements': fields.text('Development Requirements', required = True),
        'deployment_requirements': fields.text('Deployment Requirements', required = True),
        'start_date': fields.datetime('Start Date'),
        'end_date': fields.datetime('End Date'),
        'classification': fields.selection(CLASSIFICATION, 'Classification'),
        'state': fields.selection(EDITION_STATE, 'State', required = True),
        'deployment_ids': fields.one2many('df.issue.change.deployment', 'version_id', 'Deployments'),
    }
    
    _constraints = [(_check_create_date, _('The start date of the current change version cannot be bigger or equal than end date.'), ['start_date']),
#                    (_check_create_date, 'The start date cannot be bigger to end date.', ['end_date'])
                    ]

    _defaults = {        
        'state': 'registered',
        'start_date': lambda *a: strftime('%Y-%m-%d %H:%M:%S', localtime()),
        'end_date': lambda *a: strftime('%Y-%m-%d %H:%M:%S', localtime())  
    }
    
    _sql_constraints = [('unique_name', 'unique(name)', 'A record with the same description already exists.'),
                        ]  

df_issue_change_version()
