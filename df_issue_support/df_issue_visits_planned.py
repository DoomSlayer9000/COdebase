'''
Created on Jun 10, 2011.

:author: hector
'''
from osv import osv
from osv import fields
from openerp.tools.translate import _
import time
from datetime import datetime

'''
 Open ERP Model    
'''
AVAILABLE_STATES = [
    ('not held', 'New'),
    ('held', 'Held'),
    ('cancelled', 'Cancelled'),
]
        
class df_issue_visits_planned(osv.osv):
    """ Class for contol visits planned. 
    """
    _name = 'df.issue.visits.planned'
    _description = 'Visits Planned'
 
     
    def check_product(self, cr, uid, ids, context=None):
        """ Function to check the product hired whith type support
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: True if exist product or false if not.
        :rtype: boolean
        """
        
        value = self.read(cr, uid, ids[0], ['product_id', 'partner_id'])
        obj=self.pool.get('df.issue.configuration')
        conf_ids=obj.search(cr,uid, [] , context={})
        contract_type=obj.browse(cr,uid,conf_ids, context={})[0]
        contract_ids=self.pool.get('df.contract').search(cr, uid,
                                     [('contract_type_id.id','in',contract_type['contract_type_id']['id']),
                                ('partner_id', '=', value['partner_id'][0])],
                                                             context=context)
        
        product_ids=[]
        for contract in self.pool.get('df.contract').browse(cr, uid,
                                                       contract_ids,context):
            product_ids=[line.line_product.id for line in contract.lines_ids]
        
        if value['product_id'][0] in product_ids:
            return True
        return False
    
    def _function_get_partners_with_contract(self, cr, uid, ids,
                                             field_name, arg, context=None):
        """ Function to check the partners hired whith type support
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: List of partners id.
        :rtype: dict
        """
        current_date=time.strftime('%Y-%m-%d')
        conf_ids=self.pool.get('df.issue.configuration').search(cr,uid, [] , context=context)
        conf_obj=self.pool.get('df.issue.configuration').browse(cr,uid,conf_ids, context={})[0]
        contract_type_ids = []
        var=[attr.id for attr in conf_obj.contract_type_id]
        contract_type_ids.append(var)
        contract_ids=self.pool.get('df.contract').search(cr, uid,
                        [ ('contract_type_id.id','in',contract_type_ids[0]),
                         ('validity_date','>=',current_date)], context=context)
        partner_ids=[contract.partner_id.id for contract in
                 self.pool.get('df.contract').browse(cr, uid, 
                                                        contract_ids,context)]

        if ids:
            return dict((var_id, str(partner_ids)) for var_id in ids)
        return str(partner_ids)
    
    def _function_get_product_contracted(self, cr, uid, ids, 
                                         field_name, arg, context=None):
        """ Function to check the product hired whith type support
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: List of products id.
        :rtype: dict
        """
        obj=self.pool.get('df.issue.configuration')
        contract_ids=obj.search(cr,uid, [] , context=context)
        contract_type=obj.browse(cr,uid,contract_ids, context={})[0]
        contract_type_ids = []
        var=[attr.id for attr in contract_type.contract_type_id]
        contract_type_ids.append(var)
        contract_ids=self.pool.get('df.contract').search(cr, uid,
                                     [('contract_type_id.id','in',contract_type_ids[0])],
                                                             context=context)
                                                     
        product_ids=[]
        for contract in self.pool.get('df.contract').browse(cr, uid,
                                                       contract_ids,context):
            products=[line.line_product.id for line in contract.lines_ids]
            product_ids.append(products)
            
        
        if ids:
            return dict((var_id, str(product_ids)) for var_id in ids)
        return str(product_ids)
    
    def case_cancel(self, cr, uid, ids, *args):
        """Function that Cancel the visit
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
        self.write(cr, uid, ids, {'state': 'cancelled'})
        return True
    
    def case_done(self, cr, uid, ids,*args):
        """ Function that put the visit in done
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
        value = self.read(cr, uid, ids[0], ['duration','real_date','partner_address_id'])
        if value['duration'] == 0.0:
            
            raise osv.except_osv(_("""Error !"""), _("""The duration value must be bigger than 0.00"""))
        
        if not value['real_date']:
            
            raise osv.except_osv(_("""Error !"""), _("""The value of real date  is required"""))
        
        if not value['partner_address_id']:
            
            raise osv.except_osv(_("""Error !"""), _("""The value of Partner Contact  is required"""))
                              
        self.write(cr, uid, ids, {'state': 'held'})
        return True
    
    def case_reset(self, cr, uid, ids, *args):
        """ Function that put the visit in re-open
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        """
        self.write(cr, uid, ids, {'state': 'not held'})
        return True
    
    def _function_get_contract_type(self, cr, uid, ids, field_name, arg,
                                          context = None):
        """ Function to get the id of contracts according to it's type
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param context: optional context arguments, like lang, time zone
        :return: List of contracts id.
        :rtype: dict
        """
#        obj=self.pool.get('df.issue.configuration')
#        conf_ids=obj.search(cr,uid, [] , context=context)
#        conf_obj=obj.browse(cr,uid,conf_ids, context={})[0] 
        obj=self.pool.get('df.issue.configuration')
        contract_ids=obj.search(cr,uid, [] , context=context)
        contract_type=obj.browse(cr,uid,contract_ids, context={})[0]
        contract_type_ids = []
        var=[attr.id for attr in contract_type.contract_type_id]
        contract_type_ids.append(var)
     
        
        if ids:
            return dict((var_id, str(contract_type_ids[0])) for var_id in ids)
        return str(contract_type_ids[0])
    
    def onchange_write_product(self, cr, uid, ids, line_id, context = None):
        """ Function to get line product id
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param integer line_id: Id of product line_id
        :param context: optional context arguments, like lang, time zone
        :return: Id of line product id.
        :rtype: dict
        """
        
        product_id=self.pool.get('df.contract.detail_line').browse(cr,uid,line_id, context={})
        return {'value': {'product_id': product_id.line_product.id}}
    
    def onchange_company(self, cr, uid, ids, company_id, context = None):
        """ Function to clear position_id, partner_address_id', contract_id
        and product_id when change company
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param integer company_id: Id of company
        :param context: optional context arguments, like lang, time zone
        :return: position_id, partner_address_id', contract_id
        and product_id in blank.
        :rtype: dict
        """
        if ids:
            return True
        else :
            data = {}
            data = {'position_id': '',  'partner_address_id': '',
                    'contract_id': '','product_id': ''}
            return {'value': data}
    
    _columns = {
        'name':fields.char('Name', size=64, readonly=False),
        'partner_ids': fields.function(_function_get_partners_with_contract, 
                                       method=True, type='char'),
        'partner_id': fields.many2one('res.partner', 'Partner'),
        'contract_type_id': fields.function(_function_get_contract_type,
                                       method=True,  type='char'),
          
        'contract_id': fields.many2one('df.contract',
                 'Partner Contract', required = True),
        
        'product_ids': fields.many2one('df.contract.detail_line','Category of support',
                                help="Support category ,related to an existing product or service in support procces",
                                             required = True,Store = True),
        'product_id': fields.many2one('product.product','Product',
                                help="Support category ,related to an existing product or service in support procces",
                                              Store = True),
        'date_planned': fields.datetime('Planned Date'),
        'responsible_employee_id':fields.many2one('hr.employee', 'Responsible Employee'),
        'duration': fields.float('Duration', help="Time in hours of the visit"),
        'state': fields.selection(AVAILABLE_STATES, 'State', size = 16,
                                                             readonly = True,
               help = 'The state is set to \'Not Held\', when a visit is created.\
               \nIf there are done is classified as  \'Held\'.\
                                \nIf the visit is cancelled \'Cancelled\'.'),
        'real_date': fields.datetime('Real Date'),
        'partner_address_id': fields.many2one('res.partner.address',
                 'Partner Contact', domain = "[('partner_id','=',partner_id)]"),
        'comments':fields.text('Comments', size=255, readonly=False),    
        'company_id':fields.many2one('res.company', 'Company'),    
        
        }
    _defaults = {
         'partner_ids': lambda self, cr, uid, context: 
                    self._function_get_partners_with_contract(cr, uid, 
                                                              None, None, 
                                                              None, context),
        'contract_type_id': lambda self, cr, uid, 
                    context: self._function_get_contract_type(cr, uid,
                                                 None, None, None, context),
         
         'state': lambda *a: 'not held',      
    }
#    _constraints = [
#            (check_product, 
#             'The client has not signed a contract concerning this product.', 
#             ['product_id'])
#    ]
    
df_issue_visits_planned()
