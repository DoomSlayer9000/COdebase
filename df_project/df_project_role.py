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


from osv import fields,osv

class df_project_role(osv.osv):

    
    _name = "df.project.role"
    _columns = {
        'name': fields.char('Role Name', required=True, size=64),
        'authority': fields.text('Authority'),
        'responsibility': fields.text('Responsibility'),
        'competency': fields.text('Competency'),
        
    }
    
    _sql_constraints = [
        ('name_role_unique', 'unique (name)', 'The name of the Role must be unique!')
    ]
    
    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        vals['name'] = str.lower(vals['name'])
        result = super(df_project_role, self).create(cr, uid, vals, context=context)
        return result
    
df_project_role()


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
