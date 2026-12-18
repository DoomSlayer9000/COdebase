# -*- coding: utf-8 -*-
##############################################################################
#
# Computerized maintenance management system (CMMS) module,
# Copyright (C) 
#    Nextma (http://www.nextma.com). All Right Reserved
#    2005 - 2011 Héonium (http://heonium.com). All Right Reserved
#
# CMMS module is free software: you can redistribute
# it and/or modify it under the terms of the Affero GNU General Public License
# as published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# CMMS module is distributed in the hope that it will
# be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the Affero GNU
# General Public License for more details.
#
# You should have received a copy of the Affero GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
from osv import osv, fields

class df_reading_record(osv.osv):
    _name = "df.reading.record"
    _inherit = 'df.reading.record'
    
    def _calc_availability(self, cr, uid, ids, field_name, arg, context=None):
        if context is None:
          context = {}   
        result = {}        
        for reading in self.browse(cr,uid, ids, context=context):
            result[reading.id]= reading.next_maintenance_value - \
                                reading.accumulated_value \
                                if reading.next_maintenance_value else False
        return result     
    
    _columns = {
        'next_maintenance_value': fields.integer('Next maintenance value'),
        'availability': fields.function(_calc_availability, method=True, \
                          type="integer", string='Availability', store=True) 
    }  
    
df_reading_record()    