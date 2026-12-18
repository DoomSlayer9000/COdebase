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

import df_report_style_utils

class df_break_style(osv.osv):    

    _name = 'df.report.break.style'   
    _description = 'Report Break Style'
    _order = 'secuence'    
      
    _columns = {
        'secuence': fields.integer('Number Break'),               
        'group_style_id': fields.many2one('df.report.group.style','Groups Style'),
        'title_font_name': fields.selection(df_report_style_utils.seleccion_font_name,'Font Name',required=True),
        'title_font_size': fields.selection(df_report_style_utils.seleccion_font_size,'Font Size'),
        'title_color': fields.selection(df_report_style_utils.seleccion_color,'Text Color',required=True),
        'left_indent': fields.selection(df_report_style_utils.seleccion_text_indent,'Left indent',required=True),
    }    
    _constraints = [
    ]
    _sql_constraints = [
    ]
    _defaults = {
         'secuence': lambda *a: 1, 
         'title_font_name': lambda *a: 'Helvetica',
         'title_font_size': lambda *a: '12',        
         'title_color': lambda *a: '#000000',
         'left_indent': lambda *a: '1in',                  
    }
    
df_break_style()