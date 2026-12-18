# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################


from osv import fields, osv
import decimal_precision as dp
from tools.translate import _


#Actividades de la empresa
class df_energy_activities_company(osv.osv):
    _name = 'df.energy.activities.company'
    _columns = {
            'name': fields.char('Description of the activity', size=30, required=True),
            'um': fields.many2one('product.uom', 'Measure units', required=True),
            'activity_type': fields.selection([('transport','Transport'),('electricity','Electricity'),('another','Another')], 'Activity type', required=True),            
            'active': fields.boolean('Active'),            
    }
    _defaults = {
            'active': 1,
    } 
    _sql_constraints = [('name_uniq_activities','unique(name)', 'Name of the activities must be unique!')]  

df_energy_activities_company()
#-------------------------------------------------------------------------------------------------------------

#Portadores, tipos de portadores y genericos de portadores
class df_energy_generic(osv.osv):
    """(NULL)"""
    _name = 'df.energy.generic'    
    _columns = {
            'name': fields.char('Description of the generic', size=100, required=True),
            'conversion_factor': fields.float('Conversion factor'),
            'liters_tons': fields.float('Liters by tons'),
            'caloric_value': fields.float('Caloric value'),           
    }
    _defaults = {
        'conversion_factor': 0.00, 
        'liters_tons': 0.00,
        'caloric_value': 0.00,       
    }    
    _sql_constraints = [('name_uniq','unique(name)', 'Description of the generic must be unique!')]
df_energy_generic()

class df_energy_type(osv.osv):
    """(NULL)"""
    _name = 'df.energy.type'
    _columns = {
            'name': fields.char('Energy source type', size=100, required=True),
            'uom_id': fields.many2one('product.uom', 'Units of Measure', required=True),
            'row': fields.char('Row (Model 5073)', size=3),        
            'generic_id': fields.many2one('df.energy.generic', 'Generic energy source', ondelete='restrict', required=True),
    }    
    _sql_constraints = [('name_uniq','unique(name)', 'Energy source types must be unique!')]
df_energy_type()

class df_energy_source(osv.osv):
    """(NULL)"""
    _name = 'df.energy.source'    
    _columns = {
            'code': fields.char('Code', size=10, required=True),
            'name': fields.char('Name', size=50, required=True),
            'price': fields.float('Price', required=True, digits_compute= dp.get_precision('Product UoS')),
            'currency_id': fields.many2one('res.currency','Currency', required=True, ondelete='restrict'),
            'uom_id': fields.many2one('product.uom', 'Unit of Measure', required=True, ondelete='restrict'),
            'type_id': fields.many2one('df.energy.type', 'Energy source type', ondelete='restrict', required=True),
            'indicator_id':fields.many2one('df.indicator', 'Expense item', ondelete='restrict'),                        
            'active': fields.boolean('Active', help=""),
            'visibility':fields.boolean('', required=False),
    }
    
    def check_value(self, cr, uid, ids, context=None):
        value = self.read(cr, uid, ids[0], ['price'])
        if value['price'] <= 0:             
            return False
        return True
    
    
    
    _constraints = [
        (check_value, 'The price must be greater than 0.', ['price']),
    ]
    
    
    _defaults = {
        'active': 1,
        'price': 0.00,
        'visibility': True        
    }
    
    def create(self, cr, uid, vals, context=None):        
        vals.update({'visibility': False})
        res = super(df_energy_source, self).create(cr, uid, vals, context)
        return res
    
    
    _rec_name = 'name'
    _sql_constraints = [('code_uniq','unique(code)', 'Energy source code must be unique!'),('name_uniq','unique(name)', 'Energy source name must be unique!')]
df_energy_source()


#--------------------------------------------------------------------------------------------------------


