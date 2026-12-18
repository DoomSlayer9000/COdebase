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
from tools.translate import _

class df_group_style(osv.osv):    

    _name = 'df.report.group.style'   
    _description = 'Report Group Style'
          
    _columns = {
        'name': fields.char('Title', size=100, required=True,help='Title associate for various break style'),        
        'break_style_ids': fields.one2many('df.report.break.style','group_style_id','Breaks Styles')
    }      
    _constraints = [
    ]                           
    _sql_constraints = [
         ('name', 'unique(name)', 'Unique title for group')
    ]
    
    #def unlink(self, cr, uid, ids, context=None):
    #    try:
    #       result = super(df_group_style, self).unlink(cr, uid, ids, context=context)
    #    except Exception:
    #        raise osv.except_osv(_('Integrity Error for group style'),_('Sorry, delete operation not allowed ! \n This groups styles are in use for Report Style'))
    #    return result
    
df_group_style()