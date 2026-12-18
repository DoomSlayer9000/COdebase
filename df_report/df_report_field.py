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

class df_report_field(osv.osv):

    _name = "df.report.fields"
    _description = "Display Fields"
    _rec_name = 'field_id'
    _order = "sequence,id"
      
    _columns = {
        'sequence': fields.integer('Sequence', help="Gives the sequence order when displaying a list of fields."),        
        'field_id': fields.many2one('ir.model.fields', 'Field'),
        'report_id': fields.many2one('df.report', 'Report', ondelete='cascade'),
        'group_method': fields.selection([('group', 'Grouped'),
                                           ('sum', 'Sum'),
                                          ('min', 'Minimum'),
                                          ('count','Count'),
                                          ('max', 'Maximum'),
                                          ('avg', 'Average'),
                                          ('none', 'None')], 'Grouping Method',required=True),
         'summary_method': fields.selection([('sum', 'Sum'),
                                             ('min', 'Minimum'),
                                             ('count', 'Count'),
                                             ('max', 'Maximum'),
                                             ('avg', 'Average'),
                                             ('none', 'None')], 'Summary Method', required=True),       
        'column_header': fields.char('Column Header', size=100),
        'column_width': fields.integer('Column Width', help="Gives the width for the column."),
        'model_name':  fields.related('field_id','model_id','name', type='char', string='Modelo',size=64,store=True)
            
    }
    _constraints = [
    ]
    _sql_constraints = [
    ]
    _defaults = {
        'group_method': lambda *args:  'group',
        'summary_method': lambda *args: 'none'
    }
    #By Nelson    
    def on_interchange_record(self, cr, uid, ids, mov , context=None):
         ok = False
         
         id_is_number = str(ids[0])
         
         if not id_is_number.isdigit():
            return False 
         
         obj = self.browse(cr, uid, ids, context=context)[0]
         
         if obj:
            current_fld_id = ids[0] 
            report_id = obj.report_id.id
            fields_pool = self.pool.get('df.report.fields')
            fields_obj  = fields_pool.browse(cr,uid,fields_pool.search(cr,uid,[('report_id',"=",report_id)]))
            other_obj = None
            find_current = False
            cant_element = len(fields_obj)
            
            if cant_element<=1:
               return True 
            
            i = 0 
            rotar = False
#           Asignar en obj_x objeto field para primer o ultimo elemento movimiento arriba o abajo              
            for obj in fields_obj:
                i = i + 1
                if ( i==1 and mov=='Arriba') or ( i==cant_element and mov=='Abajo' ):
                    obj_x = obj
                    break
#           Asignar en other_obj el objeto field que esta adyacente segun el caso                 
            i = 0                
            for obj in fields_obj:
                i = i + 1
                if find_current== True and mov=='Abajo':
                   other_obj = obj
                   ok = True
                   break 
               
                if obj.id == current_fld_id:
                   find_current = True
                   cur_obj = obj   
                   if ( i==1 and mov=='Arriba') or ( i==cant_element and mov=='Abajo'):
                       rotar = True
                       ok = True
                
                if find_current== True and mov=='Arriba':
                   ok = True
                   break 
                
                other_obj = obj
                
            if ok==True: 
               if rotar==True:
#                 Realizar intercambio con rotacion de elementos
                  other_obj = obj_x
                  if mov=='Arriba':
                     i = 0 
                     for obj in fields_obj:
                         i = i + 1
                         if i==1:
                            other_obj = obj
                            continue
                         cur_obj = obj
                         self.write(cr, uid, [other_obj.id]  , {'group_method': cur_obj.group_method, 'field_id': cur_obj.field_id.id , 'column_header': cur_obj.column_header, 'column_width': cur_obj.column_width, 'summary_method': cur_obj.summary_method},context)              
                         other_obj = obj
#                    Salvar el elemento (1er o ultimo) de la rotacion                           
                     self.write(cr, uid, [other_obj.id]  , {'group_method': obj_x.group_method, 'field_id': obj_x.field_id.id , 'column_header': obj_x.column_header, 'column_width': obj_x.column_width, 'summary_method': obj_x.summary_method},context)
                     
                  if mov=='Abajo':
                     i = 0 
                     for obj in fields_obj:
                         self.write(cr, uid, obj.id , {'group_method': obj_x.group_method, 'field_id': obj_x.field_id.id , 'column_header': obj_x.column_header, 'column_width': obj_x.column_width, 'summary_method': obj_x.summary_method},context)              
                         obj_x = obj
                  
                  report_pool = self.pool.get('df.report')
                  report_pool.write(cr, uid, [report_id],{})
                  
                  return True

#           Realizar intercambio con elementos adyacentes si no es rotacion                          
               if other_obj != None:
                   self.write(cr, uid, [cur_obj.id]  , {'group_method': other_obj.group_method, 'field_id': other_obj.field_id.id , 'column_header': other_obj.column_header, 'column_width': other_obj.column_width, 'summary_method': other_obj.summary_method},context)
                   self.write(cr, uid, [other_obj.id], {'group_method': cur_obj.group_method, 'field_id': cur_obj.field_id.id , 'column_header': cur_obj.column_header, 'column_width': cur_obj.column_width, 'summary_method': cur_obj.summary_method},context)
                   report_pool = self.pool.get('df.report')
                   report_pool.write(cr, uid, [report_id],{})
         
         return True
     
    def on_interchange_up(self, cr, uid, ids, context=None):
        self.on_interchange_record(cr, uid, ids, 'Arriba' , context)
        return True
    
    def on_interchange_down(self, cr, uid, ids, context=None):
        self.on_interchange_record(cr, uid, ids, 'Abajo' , context)
        return True        
        
    
df_report_field()