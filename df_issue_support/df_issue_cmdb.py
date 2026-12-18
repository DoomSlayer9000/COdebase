'''
Created on Jun 10, 2011.

@author: hector
'''
from osv import osv
from osv import fields

'''
 Open ERP Model    
'''
class df_issue_cmdb_configitem(osv.osv):
    
    """ CMDB item class 
    """

    _name = 'df.issue.cmdb.configitem'
    _description = 'CMDB Configuration Item'
 
    ci_categories = [
                   ('human resource', 'Human Resource'),
                   ('hardware', 'Hardware'),
                   ('software', 'Software'),
                   ('asset', 'Asset'),
                  ]
    
    
    
    def check_product(self, cr, uid, ids, context=None):
        
        """ Function to search if the involved product exists
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param context: the  context
        @return: Return a boolean value indicating if the product exists.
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
    
    def _function_get_partners_with_contract(self, cr, uid, ids,field_name, arg, context=None):
        
        """ Function to get only bussines partners that already have a supoort contract
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param field_name: the  context
        @param arg: the  arguments
        @param context: the  context
        @return: Return a subset of partners to display on combo.
        """
        obj=self.pool.get('df.issue.configuration')
        conf_ids=obj.search(cr,uid, [] , context={})
        contract_type=obj.browse(cr,uid,conf_ids, context={})[0]
        contract_ids=self.pool.get('df.contract').search(cr, uid,
                                     [('contract_type_id.id','in',contract_type['contract_type_id']['id'])], context=context)
        partner_ids=[contract.partner_id.id for contract in
                 self.pool.get('df.contract').browse(cr, uid, 
                                                        contract_ids,context)]

        if ids:
            return dict((var_id, str(partner_ids)) for var_id in ids)
        return str(partner_ids)
    
    def _function_get_product_contracted(self, cr, uid, ids, 
                                         field_name, arg, context=None):
        
        """ Function to get a list products that already have been contracted by an specific bussiness partner 
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param field_name: the  context
        @param arg: the  arguments
        @param context: the  context
        @return: Return a subset of products to display on combo.
        """
        
        obj=self.pool.get('df.issue.configuration')
        conf_ids=obj.search(cr,uid, [] , context={})
        contract_type=obj.browse(cr,uid,conf_ids, context={})[0]
        contract_ids=self.pool.get('df.contract').search(cr, uid,
                                     [('contract_type_id.id','in',contract_type['contract_type_id']['id'])],
                                                            context=context)
                                                             
        product_ids=[]
        for contract in self.pool.get('df.contract').browse(cr, uid,
                                                       contract_ids,context):
            products=[line.line_product.id for line in contract.lines_ids]
            product_ids.append(products)
            
        
        if ids:
            return dict((var_id, str(product_ids)) for var_id in ids)
        return str(product_ids)
    
    
    def _function_get_product_modules(self, cr, uid, ids, 
                                         field_name, arg, context=None):
        
        """ Function to get a list of product specific modules 
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param field_name: the  context
        @param arg: the  arguments
        @param context: the  context
        @return: Return the list of modules related to an specifc software product.
        """
        
        obj=self.pool.get('df.issue.product.module.version')
        ids_obt=obj.search(cr,uid, [] , context=context)
        module_ids=[]
        for product in obj.browse(cr, uid,ids_obt,context):
            for product.module_ids.id in product.module_ids:
                modules=product.module_ids.id
                module_ids.append([modules['id']])
                
     
        if ids:
            return dict((var_id, str(module_ids)) for var_id in ids)
        return str(module_ids)                 
        

    
    def _function_get_product_versions(self, cr, uid, ids, 
                                         field_name, arg, context=None):
        
        """ Function to get a list of product specific versions 
        @param self: The self object of class Python
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of ID
        @param field_name: the  context
        @param arg: the  arguments
        @param context: the  context
        @return: Return the list of version related to an specifc software product.
        """
        
        obj=self.pool.get('df.issue.product.module.version')
        ids_obt=obj.search(cr,uid, [] , context=context)
        version_ids=[]
        for product in obj.browse(cr, uid,ids_obt,context):
            for product.version_ids.id in product.version_ids:
                versions=product.version_ids.id
                version_ids.append([versions['id']])
        if ids:
            return dict((var_id, str(version_ids)) for var_id in ids)
        return str(version_ids)
                                                      
        
        
     
    
    _columns = {
        'name':fields.char('Name', size=64, required=True, readonly=False),
        'description':fields.text('Long Description', size=255, 
                                  required=True, readonly=False),
        'category':fields.selection(ci_categories, 'Config Item Category', 
                                    required=True),
        'partner_ids': fields.function(_function_get_partners_with_contract, 
                                       method=True, type='char'),
        'partner_id': fields.many2one('res.partner', 'Partner',
                                       required=True),
        'product_ids': fields.function(_function_get_product_contracted, 
                                       method=True, type='char'),
        'product_id': fields.many2one('product.product', 'Category of support', 
                                      required=True),
        'module_ids': fields.function(_function_get_product_modules, 
                                       method=True, type='char'),
        'module_id': fields.many2one('df.issue.product.module', 'Module'),
        'company_id': fields.many2one('res.company', 'Company'),
        'version_ids': fields.function(_function_get_product_versions, 
                                       method=True, type='char'),
        'version_id': fields.many2one('df.issue.product.version', 'Version'),
        'date_updated': fields.date('Date updated'),
        }
    _defaults = {
         'partner_ids': lambda self, cr, uid, context: 
                    self._function_get_partners_with_contract(cr, uid, 
                                                              None, None, 
                                                              None, context),
         'product_ids': lambda self, cr, uid, context: 
                    self._function_get_product_contracted(cr, uid, 
                                                          None, None, 
                                                          None, context),
         'module_ids': lambda self, cr, uid, context: 
                    self._function_get_product_modules(cr, uid, 
                                                          None, None, 
                                                          None, context),
         'version_ids': lambda self, cr, uid, context: 
                    self._function_get_product_versions(cr, uid, 
                                                          None, None, 
                                                          None, context)       
    }
    _constraints = [
            (check_product, 
             'The client has not signed a contract concerning this product.', 
             ['product_id'])
    ]
    
df_issue_cmdb_configitem()
