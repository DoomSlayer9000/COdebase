# -*- coding: utf-8 -*-
'''
Created on 06/06/2012

@author: Desoft SSP
'''
import time
from osv import osv, fields
from openerp.tools.translate import _

class df_issue_support_response(osv.osv):
    ''' 
    Defines a response for an incident
    '''
    _name = 'df.issue.support.response'
    _description = 'Response Support'
    
    def _auto_init(self, cr, context=None):
        super(df_issue_support_response, self)._auto_init(cr, context)
        # Use unique index to implement unique constraint on the lowercase name (not possible using a constraint)
        cr.execute("SELECT indexname FROM pg_indexes WHERE indexname = 'issue_support_response_uniq'")
        if not cr.fetchone():
            cr.execute('CREATE UNIQUE INDEX "issue_support_response_uniq" ON df_issue_support_response (upper(ref))')

    def _response_exists(self, cr, uid, name):
        """ 
        Function to find if a response with a determinate name exists
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param string name: name of the response to find        
        :return: Returns a boolean that indicates if the response exists
        :rtype: boolean
        """
        items = self.search(cr, uid, [('name', '=', name)])
        return (len(items) > 0)

    def _check_unique(self, cr, uid, vals,context=None):
        """ 
        Function to check if a response exists
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in       
        :param dict vals: current values of the model fields
        :param dict context: context arguments, like lang, time zone
        :raise exception: if exists a response with the same data of the parameter vals
        """
        if context is None:
            context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang'] = user.context_lang  
        if 'name' in vals and self._response_exists(cr, uid, vals['name']):
            raise osv.except_osv(_('Error ! '), _('A Response with the same description already exists.'))

    def create(self, cr, uid, vals, context = {}):
        """ 
        Overrides the function to create the issue support response object   
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in        
        :param dict vals: current values of the model fields
        :param dict context: context arguments, like lang, time zone           
        :return: Returns a call to the create function of the superclass with the vals of the current model.     
        """
        date=time.strftime('%Y-%m-%d').split('-')
        code='df_issue_sup_resp-' + str(date[0])
        sequence_name=code
        prefix='RES-'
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
        
        self._check_unique(cr, uid, vals)

        if not vals['date']:
            vals['date'] = time.strftime('%Y-%m-%d %H:%M:%S')

        return super(df_issue_support_response, self).create(cr, uid, vals, context)

    def write(self, cr, uid, ids, vals, context = {}):
        """ 
        Overrides the function to write the issue support response object  
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs    
        :param dict vals: current values of the model fields
        :param dict context: context arguments, like lang, time zone           
        :return: Returns a call to the write function of the superclass with the vals of the current model
        """
        record = self.browse(cr, uid, ids)[0]
        if not record.ref or record.ref == None:
            date = time.strftime('%Y-%m-%d').split('-')
            code = 'df_issue_sup_resp-' + str(date[0])
            sequence_name = code
            seq_id = self.pool.get('ir.sequence').search(cr, uid,
                                             [('name', '=', sequence_name)])[0]
            seq_number = self.pool.get('ir.sequence').get_id(cr, uid,
                                                              seq_id, 'id=%s')
            vals['ref'] = seq_number
            
        self._check_unique(cr, uid, vals)
        return super(df_issue_support_response, self).write(cr, uid, ids, vals, context)

    def default_get(self, cr, uid, fields, context = None):
        """ 
        Function to get the field values of the current object passed in the context
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array fields: array with the name(key) of each field of the object  
        :param dict context: context arguments, like lang, time zone    
        :return: Returns a dict with the names and values of the object fields founded in the context 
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
        """ 
        Function to convert the current response to an article
        :param self: the self object of class Python
        :param cr: a database cursor
        :param integer uid: ID of the user currently logged in
        :param array ids: list of IDs   
        :param dict context: context arguments, like lang, time zone          
        :return: Returns a call to a form view of article with the data of the current response in context
        """
        context = {}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr, uid, uid, context = context)
        context['lang'] = user.context_lang

        response = self.browse(cr, uid, ids[0], context)

        if context == None:
            context = {}

        context['abstract'] = response['name']

        return {
              'name': _('Convert to Article'),
              'view_type': 'form',
              "view_mode": 'form',
              'res_model': 'df.issue.support.article',
              'type': 'ir.actions.act_window',
              'domain': [],
              'target': 'new',
              'context': context
        }

    _columns = {
        'ref': fields.char('Reference', size=128, readonly = True,
                            store = True),
        'name': fields.text('Description', required = True),
        'issue_ids': fields.many2many('df.issue.support',
                        'df_issue_support_response_rel', 'support_id',
                        'response_id', 'Issues'),
        'date': fields.datetime('Date'),
    }

df_issue_support_response()

