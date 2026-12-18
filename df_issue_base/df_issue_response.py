# -*- coding: utf-8 -*-
'''
Created on 06/06/2012

@author: Desoft SSP
'''
import time
from osv import osv, fields
from openerp.tools.translate import _

# ---------------------------------------------------------
# Respuesta a una Incidencia.
# ---------------------------------------------------------
class df_issue_response(osv.osv):
    """
    Class that stores the answer that solves the incident. 
    A response can be used to solve more than one incident.
    """
    _name = 'df.issue.response'
    _description = 'Response Base'
    
    def _auto_init(self, cr, context=None):
        super(df_issue_response, self)._auto_init(cr, context)
        # Use unique index to implement unique constraint on the lowercase name (not possible using a constraint)
        cr.execute("SELECT indexname FROM pg_indexes WHERE indexname = 'issue_response_uniq'")
        if not cr.fetchone():
            cr.execute('CREATE UNIQUE INDEX "issue_response_uniq" ON df_issue_response (upper(name))')

    def _response_exists(self, cr, uid, name):
        """ A function that returns true 
           if answers that match the parameter
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param text name: description to find 
        :return: Returns true when founded the name 
        :rtype: boolean
        """
        items = self.search(cr, uid, [('name', '=', name)])
        return (len(items) > 0)

    def _check_unique(self, cr, uid, vals,context=None):
        """ Function to validate if the description of the response is unique
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID        
        :param ditc vals: value of objet to update
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns an exception if an answer that matches
        :rtype: raise
        :raise Error: It occurs when a Response with the same description already exists
        """
        
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang'] = user.context_lang  
        if 'name' in vals and self._response_exists(cr, uid, vals['name']):
            raise osv.except_osv(_('Error ! '), _('A Response with the same description already exists.'))

    def create(self, cr, uid, vals, context = {}):
        """ Override function create  to validate the information captured.
            Create a new record for the model.
            :param self: The self object of class Python
            :param cr: A database cursor
            :param integer uid: ID of the user currently logged in
            :param ids: List of ID
            :param dict vals: field values for new record
            :param dict context: optional context arguments, like lang, time zone
            :return: id of new record created
            :rtype: integer
            :raise Error: It occurs when a Response with the same description already exists
        """     
        
        self._check_unique(cr, uid, vals)

        if not vals['date']:
            vals['date'] = time.strftime('%Y-%m-%d %H:%M:%S')

        return super(df_issue_response, self).create(cr, uid, vals, context)

    def write(self, cr, uid, ids, vals, context = {}):
        """ Override function write  to validate the information captured
            Update records with given ids with the given field values
            :param self: The self object of class Python
            :param cr: A database cursor
            :param integer uid: ID of the user currently logged in
            :param ids: List of ID
            :param dict vals: field values to update
            :param dict context: optional context arguments, like lang, time zone
            :return: id of new record updated
            :rtype:integer
            :raise Error: It occurs when a Response with the same description already exists            
        """
        self._check_unique(cr, uid, vals)
        return super(df_issue_response, self).write(cr, uid, ids, vals, context)

    def default_get(self, cr, uid, fields, context = None):
        """ Function used to initialize default values
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns the initialized values
        :rtype: dict
        """
        result = {}

        for field in fields:
            value = ''
            if context != None:
                if field in context:
                    value = context[field]
            result[field] = value

        return result

    def convert_to_article(self, cr, uid, ids, context):
        """ Function used to convert an answer in an article. 
            Call the view of article with default values ​​initialized
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a call to a form view of article
        :rtype: view
        """

        context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr, uid, uid, context = context)
        context['lang'] = user.context_lang

        response = self.browse(cr, uid, ids[0], context)

        if context == None:
            context = {}

        context['name'] = response['name']

        return {
              'name': _('Convert to Article'),
              'view_type': 'form',
              "view_mode": 'form',
              'res_model': 'df.issue.article',
              'type': 'ir.actions.act_window',
              'domain': [],
              'target': 'new',
              'context': context
        }

    _columns = {
      'name': fields.text('Description', required = True),
      'issue_ids': fields.many2many('df.issue.base',
                                     'df_issue_response_rel', 'issue_base_id',
                                     'response_id', 'Issues'),
      'date': fields.datetime('Date'),
    }

df_issue_response()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
