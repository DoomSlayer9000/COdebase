from datetime import date, time, datetime, timedelta
from osv import osv, fields
from tools.translate import _

NEXT_TYPE=[]

class df_contract_config_contract_type(osv.osv):
    
    """ Nomenclature Types of Contracts """
    _name = "df.contract_config.contract_type"
    _description = "Types of Contracts"    
   
    _columns = {
        
            'code': fields.integer('Code', select=True),
            'name': fields.char('Denomination', size=64, required=True, select=True),
            'description': fields.text('Description', size=255, traslade=True, select=True),
            'number_days': fields.integer('Number of days', help="Number of days of the contract.")
        }
    
    _sql_constraints = [
        ('contract_code', 'unique (code)', 'The code of contract must be unique !')
    ]
    
df_contract_config_contract_type()


class df_contract_config_state_types(osv.osv):
    '''
        State type nomenclature
    '''

    _name = 'df.contract_config.state_types'
    _description = 'State types'
    
    _columns = {
        'code': fields.integer('Code'),
        'name': fields.char('Name', size=64, required=True),
        'level': fields.integer('Level', size=1),
        'description': fields.text('Description',size=255, traslade=True),    
    }
    
df_contract_config_state_types()
