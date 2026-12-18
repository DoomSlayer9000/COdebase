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
from tools.translate import _


class df_table_style(osv.osv):    

    _name = 'df.report.table.style'   
    _description = 'Report Table Style'
    _order = 'name asc'
   
    _columns = {
        'name': fields.char(_('Title'), size=100, required=True, help='Title associate for combinations the properties for table (borders and text style)'), 
        'borders_style': fields.selection(df_report_style_utils.seleccion_borders_style, _('Borders Style'), required=True, help='Visual mode for grid table'),
        'borders_width': fields.selection(df_report_style_utils.seleccion_border_width, _('Borders Width'),required=True),
        'borders_color': fields.selection(df_report_style_utils.seleccion_color, _('Borders Color'),required=True),
        'text_font_name': fields.selection(df_report_style_utils.seleccion_font_name, _('Font Name'),required=True),
        'text_font_size': fields.selection(df_report_style_utils.seleccion_font_size, _('Font Size'),required=True),
        'text_color': fields.selection(df_report_style_utils.seleccion_color, _('Font Color'),required=True),
    }    
   # _constraints = [
   #  (_validate_report_style_name, 'Error! \nYou can not save the report table style with invalid characters!', ['name'])
   # ]
    _sql_constraints = [('name_uniq', 'unique(name)', _('The title must be unique!'))]
    _defaults = {
         'borders_style': lambda *a: 'NoLines',
         'borders_width': lambda *a: '0.5' ,
         'borders_color': lambda *a: '#000000',
         'text_font_name': lambda *a: 'Helvetica',
         'text_font_size': lambda *a: '10',        
         'text_color': lambda *a: '#000000',
       #  'name': lambda *a: _('?')        
    }
    
    def _validate_report_style_name(self,cr,uid,values,context=None):
        title_ok = True
        if values.has_key('name'):                
           obj = values['name']
        
           if obj==None:
              title_ok = False
           elif obj==False:
              title_ok = False
           elif obj.replace(" ","")=="":
              title_ok = False
           elif obj.find("\\")!=-1:
              title_ok = False
           elif obj.find("/")!=-1:
              title_ok = False
           elif obj.find(":")!=-1:
              title_ok = False
           elif obj.find("*")!=-1:
              title_ok = False
           elif obj.find("?")!=-1:
              title_ok = False
           elif obj.find("<")!=-1:
              title_ok = False
           elif obj.find(">")!=-1:
              title_ok = False
           elif obj.find("|")!=-1:
              title_ok = False
           elif obj.find("$")!=-1:
              title_ok = False
           elif obj.find("%")!=-1:
              title_ok = False
           elif obj.find("&")!=-1:
              title_ok = False
        
        if title_ok == False:
           raise osv.except_osv(_('Error'), _('You can not save the report table style with empty title or invalid characters!'))
        return True 
        
    def create(self, cr, uid, values, context=None):
        if self._validate_report_style_name(cr, uid, values, context):
             return super(df_table_style, self).create(cr, uid, values, context=context)
         
    def write(self, cr, uid, ids, values, context=None):
         if self._validate_report_style_name(cr, uid, values, context):
             return super(df_table_style, self).write(cr, uid, ids, values, context)
                     
    #--------------------------------------------------------      
    # By Nelson. 2013 - 04 - 22  
    #    Show easy message for user
    #    Mantis Bug Tracker ID - 0003023   
    #--------------------------------------------------------
        
    def unlink(self, cr, uid, ids, context=None):        
        
        any_error = False
        msg_idem = "Sorry, delete operation not allowed ! \n"
        msg_error = msg_idem + "This table style is being used by some reports style"
        if len(ids) > 1 :
           msg_error = msg_idem + "Some table style selected is being used by some reports style"
        
        for id_style in ids:
            cr.execute("select * from df_report_style where ( header_table_id = %s or detail_table_id = %s ) " % ( id_style , id_style ))
            if not(cr.fetchall() == []):
               any_error = True
               break
        
        if any_error:
           raise osv.except_osv(_("Integrity Error"), _(msg_error))             

        return super(df_table_style, self).unlink(cr, uid, ids, context)
        
    
    def automatic_title(self , cr, uid, ids, context={}):
        item = self.browse( cr, uid, ids[0] )
        result = _('DETAILS - ')
        if float(item.borders_width) >=1 : 
           result = _('HEADER - ')
        result = result + _(df_report_style_utils.get_desc_for_seleccion_borders_style(item.borders_style)) + ' '   
        if item.borders_style!='NoLines':
           #result = result + item.borders_style + ' Line '
           result = result + _(df_report_style_utils.get_desc_for_seleccion_color(item.borders_color)) + ' - '        
           #result = result + 'No Line - '
        result = result + item.text_font_name
        result = result + ' ' + _(df_report_style_utils.get_desc_for_seleccion_color(item.text_color))
                 
        result = result + ' ' + _(df_report_style_utils.get_desc_for_seleccion_color(item.text_color))
        
        if item.name==False:
           result = result
        else:
           result = item.name + ' ' + result
        
        self.write(cr, uid, [ids[0]],{'name': result})
        
          
df_table_style()