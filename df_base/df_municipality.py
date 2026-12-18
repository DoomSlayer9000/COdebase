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

from osv import osv, fields
from tools.translate import _
import tools


class df_municipality(osv.osv):
    _description = "Municipality"
    _name = 'df.municipality'
    _columns = {
        'state_id': fields.many2one('res.country.state', 'State',
            required=True),
        'country_id':
            fields.related('state_id', 'country_id', type='many2one',
                           relation='res.country', string='Country'),
        'name': fields.char('Municipality Name', size=64, required=True),
        'code': fields.char('Municipality Code', size=3,
            help='The municipality code in three chars', required=True),
    }

    def name_search(self, cr, user, name='', args=None, operator='ilike',
            context=None, limit=100):
        if not args:
            args = []
        if not context:
            context = {}
        ids = self.search(cr, user, [('code', 'ilike', name)] + args,
                    limit=limit, context=context)
        if not ids:
            ids = self.search(cr, user, [('name', operator, name)] + args,
                    limit=limit, context=context)
        return self.name_get(cr, user, ids, context)

    _order = 'code'
    
        
    def _check_unique_name(self, cr, uid, ids, context=None):
        municipality = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('name', '=', municipality.name),('state_id', '=', municipality.state_id.id), ('id', '!=', municipality.id)], context=None, count=True)
        if count == 0:
            return True
        else:
            return False

    _constraints = [
       (_check_unique_name, 'The name must be unique per state!',
           ['name'])                  
       ]
    
    _sql_constraints = [         
         ('code',
          'unique (code)',
          'The code must be unique!.'),]
     
df_municipality()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
