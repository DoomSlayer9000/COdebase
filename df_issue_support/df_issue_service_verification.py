# -*- coding: utf-8 -*-
'''
Created on 05/07/2012

@author: ok
'''
from osv import osv
from osv import fields
from openerp.tools.translate import _
import time
#from datetime import datetime

class df_issue_service_verification(osv.osv):
    """ Class  to control the service verification. 
        The aim is to record the verification that is done a service 
        which was reflected in a service order. In the same customer 
        compliance is stored.
    """
    _name = 'df.issue.service.verification'
    _description = 'df.issue.service.verification'
    
#    def _auto_init(self, cr, context=None):
#        super(df_issue_service_verification, self)._auto_init(cr, context)
#        # Use unique index to implement unique constraint on the lowercase name (not possible using a constraint)
#        cr.execute("SELECT indexname FROM pg_indexes WHERE indexname = 'issue_service_verification_uniq'")
#        if not cr.fetchone():
#            cr.execute('CREATE UNIQUE INDEX "issue_service_verification_uniq" ON df_issue_service_verification (upper(name))')

    def create(self, cr, uid, vals, context = {}):
        """
        Create a new record for the model and do some validation.

        The values for the new record are initialized using the ``vals``.        

        :param cr: database cursor
        :param user: current user id
        :type user: integer
        :param vals: field values for new record, e.g {'field_name': field_value, ...}
        :type vals: dictionary
        :param context: optional context arguments, e.g. {'lang': 'en_us', 'tz': 'UTC', ...}
        :type context: dictionary
        :return: id of new record created
        :raise AccessError: * if user has no create rights on the requested object
                            * if user tries to bypass access rules for create on the requested object
        :raise ValidateError: if user tries to enter invalid value for a field that is not in selection
        :raise UserError: if a loop would be created in a hierarchy of objects a result of the operation (such as setting an object as its own parent)
        """        
                
        date = time.strftime('%Y-%m-%d').split('-')
        code = 'df_issue_ver' + str(date[0])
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
        vals['name'] = number
           
        return super(df_issue_service_verification, self).create(cr, uid, vals, context)
           
    def onchange_service_order(self, cr, uid, ids, service_order_id, 
                               context = None): 
        """Function that updates the values ​​in the view of 
           partner address and position based on partner
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param integer service_order_id: ID of the service order to verify
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a dict that contains the values of partner address and position.
        :rtype: dict
        """
        partner_id = self.pool.get('df.issue.support.service.order').browse(cr, 
                        uid, service_order_id, context).issue_support_id.partner_id.id 
        data = {'partner_id': partner_id} 
        if partner_id: 
            contact = self.pool.get('res.partner').address_get(cr, uid,
                                        [partner_id], ['contact'])['contact'] 
            data.update({'partner_address_id': contact}) 
            if contact: 
                address = self.pool.get('res.partner.address').browse(cr,
                                                                 uid, contact) 
                position_id = address and address.title.name or False
              
                data.update({'position_id' : position_id})
                
        return {'value': data} 

    
    def _function_order_verified(self, cr, uid, ids, field_name, arg, context = None):
        """ Function to get the verified orders
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param field_name: field_name
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns a dict that contains value of verified order.
        :rtype: dict
        """
        service_verification_ids = self.pool.get('df.issue.service.verification').search(cr, uid, [], context = context)
        order_ids = [verification.service_order_id.id for verification in
                      self.pool.get('df.issue.service.verification').browse(cr,
                                    uid, service_verification_ids, context)]

        if ids:
            return dict((var_id, str(order_ids)) for var_id in ids)
        return str(order_ids)
    
    def check_value(self, cr, uid, ids, context = None):
        """ Function to validate the verification date.
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns false when service order date is greater than 
                the verification date.
        :rtype: boolean
        """ 
        verification = self.browse(cr, uid, ids)[0]
        if verification.service_order_id.date_end >verification.date:
                return False
        return True


    _columns = {            
            'name': fields.char('Number', size = 128, readonly = True,
                                 store = True),
            'date': fields.datetime('Date', required = True),
            'order_ids': fields.function(_function_order_verified,
                                          method = True, type = 'char'),
            'service_order_id':fields.many2one('df.issue.support.service.order',
                                             'Service order', required = True),
            'partner_id': fields.integer('Client', required = True),
            'partner_address_id': fields.many2one('res.partner.address',
                                                  'Partner Contact', \
                                 domain = "[('partner_id','=',partner_id)]",
                                                         required = True),
            'responsible_employee_id':fields.many2one('hr.employee',
                                             'Responsible Employee', required = True),    
            'position_id': fields.char('Position', size=128, store = True, readonly = True),
            'according': fields.boolean('According'),
            'comments': fields.text('Comments', required = True),
    }
    _defaults = {
            'date': lambda *a:time.strftime('%Y-%m-%d %H:%M:00'),
            'order_ids': lambda self, cr, uid, context: self._function_order_verified(cr, uid, None, None, None, context)

    }
    _constraints = [
        (check_value, _('The date of verification must be greater than the solution date of the service order .'), ['date'])
    ]
    
df_issue_service_verification()
