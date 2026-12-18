from datetime import date, time, datetime, timedelta
from tools.translate import _
from addons.crm.crm import crm_case
from addons.crm.crm_lead import crm_lead 
from addons.mail.mail_message import to_email
from osv import fields, osv
from string import count

class df_issue_configuration(osv.osv):
    """ Class that inherits from the  'df.issue.configuration' to add fields 
        to the configuration of support incidents
    """ 
    _name = 'df.issue.configuration'
    _description = 'Issue Configuration'
    _inherit = "df.issue.configuration"
    _columns = {
        'contract_type_id': fields.many2many('df.contract_config.contract_type',
                                          'df_config_contract_rel',
                                           'config_id', 'contract_id',
                                            'Type of contract'),
        'supplier_team_id': fields.many2one('crm.case.section', 'Supplier Work Team'),
    }
       
df_issue_configuration()


class df_contract_proform_detail_line(osv.osv):
    """ Class that inherits from the  'df.contract.detail_line'  to add fields 
        to control the detail lines in contracts
    """ 
    
    _name = 'df.contract.detail_line'
    _description = 'Detail lines of the proform and contract'
    _inherit = "df.contract.detail_line"
    
    
    _columns = {
        'max_response_time': fields.integer('Maximum Response Time ')        
    }
    
   
df_contract_proform_detail_line()

class df_contract(osv.osv):
    """ Class that inherits from the  'df.contract' to add the lines_ids field
        with the features they need support contracts
    """ 
    _name = "df.contract"
    _description = "Contract"    
    _inherit = "df.contract"
    
    def _check_lines_ids(self, cr, uid, ids, context=None):
        """ Function  validate the contract has at least one product
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns true when the support contract have at least 
                 one associated product
        :rtype: boolean
        """  
        
        value = self.read(cr, uid, ids[0], ['contract_type_id'])
        
        if value['contract_type_id']:       
            conf_ids=self.pool.get('df.issue.configuration').search(cr,uid, [] , context=context)
            contract_type=self.pool.get('df.issue.configuration').browse(cr,uid,conf_ids, context={})[0]
            contract_type_ids=[attr.id for attr in contract_type.contract_type_id]
            if value['contract_type_id'] in contract_type_ids:
                contract_ids=self.pool.get('df.contract').search(cr, uid,
                                [('contract_type_id.id','in',contract_type['contract_type_id']['id'])], context=context)
                if contract_ids:
                    context= context or {};
                    for lines in self.read(cr, uid, ids, ['lines_ids'], 
                                          context=context):
                        if  lines['lines_ids']:
                            return True
                        return False
                    
        return True 
    
    def _check_time(self, cr, uid, ids, context=None):
        """ Function to validate that the maximum response time 
            of the product is greater than zero
        :param self: The self object of class Python
        :param cr: A database cursor
        :param integer uid: ID of the user currently logged in
        :param ids: List of ID
        :param dict context: optional context arguments, like lang, time zone
        :return: Returns true when the product must have Maximum Response Time.
        :rtype: boolean
        """ 
        
        value = self.read(cr, uid, ids[0], ['contract_type_id'])
        
        if value['contract_type_id']:
            conf_ids=self.pool.get('df.issue.configuration').search(cr,uid, [] , context=context)
            contract_type=self.pool.get('df.issue.configuration').browse(cr,uid,conf_ids, context={})[0]
            contract_type_ids=[attr.id for attr in contract_type.contract_type_id]
            if value['contract_type_id'] in contract_type_ids:
                contract_ids=self.pool.get('df.contract').search(cr, uid,
                                [('contract_type_id.id','in',contract_type['contract_type_id']['id'])], context=context)
                if contract_ids:
                    context= context or {};
                    for lines in self.read(cr, uid, ids, ['lines_ids'], 
                                          context=context):
                        if  lines['lines_ids']:
                            for products in self.pool.get('df.contract.detail_line').browse(cr,uid,lines['lines_ids'], context={}):
                                if products['max_response_time']>0:
                                    return True
                                return False
        return True 
    
    _columns = {
        # inherited from crm.lead
        'lines_ids': fields.one2many('df.contract.detail_line', 'line_id', 'Detail lines'),
       
        }
    _constraints = [(_check_lines_ids, 'The support contract must have at least one associated product.', ['lines_ids']),
                    (_check_time, 'The support contract must have Maximum Response Time.', ['lines_ids'])]
    

df_contract()




