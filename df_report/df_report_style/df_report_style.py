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

import os 
import df_report_style_utils
import addons
from tools.translate import _

def path_module(name_module):
    return addons.get_module_path(name_module)

def save_file( name_full, content_file ):
    try:
        #f1 = tools.file_open( name_full )
        f = open( name_full, "w" )        
        try:    
            f.write( content_file )
        finally:
            f.close()   
    except:
        pass   

def get_style_table_for_rml(table_id, table_style, color_name, width):
      
    st = """
       <blockTableStyle id="%s">
       """ % table_id
    
    if table_style == 'Complete': 
       st = st + """
       <lineStyle kind="LINEABOVE"  colorName="%s" start="0,0" stop="-1,0"  thickness="%s"/> 
       <lineStyle kind="LINEBELOW"  colorName="%s" start="0,0" stop="-1,-1" thickness="%s"/>
       <lineStyle kind="LINEBEFORE" colorName="%s" start="0,0" stop="-1,-1" thickness="%s"/>
       <lineStyle kind="LINEAFTER"  colorName="%s" start="0,0" stop="-1,-1" thickness="%s"/>
       """ % (color_name, width, color_name, width, color_name, width, color_name, width)
    
    if table_style == 'Below':  
       st = st + """
       <lineStyle kind="LINEBELOW" colorName="%s" start="0,0" stop="-1,-1" thickness="%s"/>
       """ % (color_name, width)
       
    if table_style == 'AboveBelow':  
       st = st + """
       <lineStyle kind="LINEABOVE" colorName="%s" start="0,0" stop="-1,-1" thickness="%s"/>
       <lineStyle kind="LINEBELOW" colorName="%s" start="0,0" stop="-1,-1" thickness="%s"/>
       """ % (color_name , width , color_name , width)
       
    if table_style == 'Borders':    
       st = st + """
       <lineStyle kind="LINEABOVE"  colorName="%s" start="0,0"   stop="-1,0"  thickness="%s"/> 
       <lineStyle kind="LINEBELOW"  colorName="%s" start="0,0"   stop="-1,-1" thickness="%s"/>
       <lineStyle kind="LINEBEFORE" colorName="%s" start="0,0"   stop="0,0"   thickness="%s"/>
       <lineStyle kind="LINEAFTER"  colorName="%s" start="-1,-1" stop="-1,-1" thickness="%s"/>
       """ % (color_name, width, color_name, width, color_name, width, color_name, width)
       
    st = st + """
       </blockTableStyle>
       """   
    
    return st

class df_report_style(osv.osv):   
     
    _name = 'df.report.style'   
    _description = 'Report Style'
    _order = 'name asc'
    
    #--------------------------------------------------------      
    # By Nelson. 2013 - 04 - 22  
    #    Show easy message for user
    #    Mantis Bug Tracker ID - 0003023   
    #--------------------------------------------------------
    
    def unlink(self, cr, uid, ids, context=None):
        
        any_error = False
        msg_idem = "Sorry, delete operation not allowed ! \n"
        msg_error = msg_idem + "This report style is being used by some reports!"
        if len(ids) > 1 :
           msg_error = msg_idem + "Some report style selected is being used by some reports!"
        
        for id_style in ids:
            cr.execute("select * from df_report where report_style_id = %d " % ( id_style ) )
            if not(cr.fetchall() == []):
               any_error = True
               break
        
        if any_error:
           raise osv.except_osv(_("Integrity Error"), _(msg_error))             
               
        result = super(df_report_style, self).unlink(cr, uid, ids, context=context)
        self.gen_rml_all_style(cr, uid, ids, None)
        return result
        
    def _rml_style_sheet_method(self, cr, uid, ids, field_name, arg=None, context=None):
        #
        obj = self.browse(cr, uid, ids[0], context=context)      
        result = {}

        rml = """<stylesheet> 
                  <blockTableStyle id="Standard_Outline"><blockAlignment value="LEFT"/><blockValign value="TOP"/>
                  </blockTableStyle>
        """
             
        para_text = """   
                   <paraStyle name="%s" fontName="%s" fontSize="%s" textColor="%s"/>
        """
        
        para_title = """   
                   <paraStyle name="%s" fontName="%s" fontSize="%s" textColor="%s" alignment="%s"/>
        """
        
        para_group = """   
                   <paraStyle name="%s" fontName="%s" fontSize="%s" textColor="%s" leftIndent="%s"/>
        """
         
        rml = rml + get_style_table_for_rml('tablePageHeader', obj.header_table_id.borders_style, obj.header_table_id.borders_color, obj.header_table_id.borders_width)  
        rml = rml + get_style_table_for_rml('tablePageDetails', obj.detail_table_id.borders_style, obj.detail_table_id.borders_color, obj.detail_table_id.borders_width)
        rml = rml + get_style_table_for_rml('tablePageTotals', 'AboveBelow', obj.header_table_id.borders_color, obj.header_table_id.borders_width) 
        
        rml = rml + """
                <initialize>
                   <paraStyle name="all" alignment="justify"/>
                </initialize>
        """
        
        font_t = 'Courier-Bold'
        
        if 'Helvetica' in obj.detail_table_id.text_font_name: 
            font_t = 'Helvetica-Bold'
        if 'Times' in obj.detail_table_id.text_font_name: 
            font_t = 'Times-Bold'
                
        rml = rml + (para_title % ('titleReport', obj.title_font_name, obj.title_font_size, obj.title_color, obj.title_alignment))        
        rml = rml + (para_title % ('pNumber', obj.detail_table_id.text_font_name, obj.detail_table_id.text_font_size, obj.detail_table_id.text_color, 'RIGHT'))
        rml = rml + (para_title % ('pString', obj.detail_table_id.text_font_name, obj.detail_table_id.text_font_size, obj.detail_table_id.text_color, 'LEFT'))
        rml = rml + (para_title % ('pTotalNumber', font_t, obj.detail_table_id.text_font_size, obj.detail_table_id.text_color , 'RIGHT'))
        rml = rml + (para_title % ('pTotalString', font_t, obj.detail_table_id.text_font_size, obj.detail_table_id.text_color , 'LEFT'))        
        rml = rml + (para_text % ('pHeader', obj.header_table_id.text_font_name, obj.header_table_id.text_font_size, obj.header_table_id.text_color))           
        rml = rml + (para_title % ('pHeaderR', obj.header_table_id.text_font_name, obj.header_table_id.text_font_size, obj.header_table_id.text_color,'RIGHT'))
        rml = rml + (para_text % ('pDetails', obj.detail_table_id.text_font_name, obj.detail_table_id.text_font_size, obj.detail_table_id.text_color))
        rml = rml + (para_title % ('pCenter', font_t, obj.detail_table_id.text_font_size, obj.detail_table_id.text_color , 'CENTER'))
                
        i = 0 
        for item in obj.group_id.break_style_ids:
            i = i + 1            
            rml = rml + (para_group % ('pGroup' + str(i), item.title_font_name, item.title_font_size, item.title_color, item.left_indent)) 
        
        rml = rml + """
             </stylesheet>
        """
        
        result[obj.id] = rml
        
        self.gen_rml_all_style(cr, uid, ids, None)
        
        return result
        
    def _default_group(self, cr, uid, context=None):
        ids = self.pool.get('df.report.group.style').search(cr, uid, [], None, None, 'id', context)
        if len(ids) == 0:
            return None
        else:
            return ids[0]
   
        
    def _validate_report_style_name(self,cr,uid,ids,context=None):
        obj=self.browse(cr,uid,ids)[0]
        if obj.name.replace(" ","")=="":
            return False
        elif obj.name.find("\\")!=-1:
            return False
        elif obj.name.find("/")!=-1:
            return False
        elif obj.name.find(":")!=-1:
            return False
        elif obj.name.find("*")!=-1:
            return False
        elif obj.name.find("?")!=-1:
            return False
        elif obj.name.find("<")!=-1:
            return False
        elif obj.name.find(">")!=-1:
            return False
        elif obj.name.find("|")!=-1:
            return False
        elif obj.name.find("$")!=-1:
            return False
        elif obj.name.find("%")!=-1:
            return False
        elif obj.name.find("&")!=-1:
            return False
        
        return True
    
    _columns = {
        'name': fields.char('Title', size=100, required=True, help='Title associate for combinations the properties for report style'),
        'title_font_name': fields.selection(df_report_style_utils.seleccion_font_name, 'Font Name', required=True),
        'title_font_size': fields.selection(df_report_style_utils.seleccion_font_size, 'Font Size', required=True),
        'title_color': fields.selection(df_report_style_utils.seleccion_color , _('Font Color'), required=True),
        'title_alignment': fields.selection(df_report_style_utils.seleccion_text_alignment, 'Font Alignment', required=True),
        'header_table_id': fields.many2one('df.report.table.style', 'Header Table', required=True,help="Style for header table",ondelete='restrict' ),
        'detail_table_id': fields.many2one('df.report.table.style', 'Detail Table', required=True,help="Style for detail table",ondelete='restrict' ),
        'group_id': fields.many2one('df.report.group.style', 'Group Style', required=True),
        'rml_style_sheet': fields.function(_rml_style_sheet_method, method=True, type="text", string='RML Style Sheet', store=True),
    }
    _constraints = [
     (_validate_report_style_name, 'Error! \nYou can not save the report style with invalid characters!', ['name'])
    ]
    _sql_constraints = [('name_uniq', 'unique(name)', _('The title must be unique!'))]    
    _defaults = { 
         'title_font_name': lambda * a: 'Helvetica',
         'title_font_size': lambda * a: '12',
         'title_color': lambda * a: '#000000',
         'title_alignment': lambda * a: 'CENTER',
         'group_id': _default_group
         }
          

    def gen_rml_all_style(self, cr, uid, ids, context={}):
               
        items = self.browse(cr, uid, self.search(cr, uid, []))
        
        spacer = """
        <spacer length="15"/>
        """
       
        table_header = """
         <blockTable colWidths="60.0,60.0,60.0,60.0,60.0,60.0,60.0,60.0" style="%s">
            <tr>
               <td><para style="%s">Col1</para></td>
               <td><para style="%s">Col2</para></td>
               <td><para style="%s">Col3</para></td>
               <td><para style="%s">Col4</para></td>
               <td><para style="%s">Col5</para></td>
               <td><para style="%s">Col6</para></td>
               <td><para style="%s">Col7</para></td>    
               <td><para style="%s">Col8</para></td>    
            </tr>
            </blockTable>
        """
                   
        rml = """<?xml version="1.0"?>
           <document filename="preview_report.pdf">
           <template pageSize="(595.0,842.0)" title="Preview Report" author="Desoft s.a" allowSplitting="20">
           <pageTemplate id="first">
           <frame id="first" x1="57.0" y1="57.0" width="481" height="728"/>
           </pageTemplate>
           </template>
             """
        
        rml = rml + """<stylesheet> 
                  <blockTableStyle id="Standard_Outline"><blockAlignment value="LEFT"/><blockValign value="TOP"/>
                  </blockTableStyle>
        """
             
        para_text = """   
                   <paraStyle name="%s" fontName="%s" fontSize="%s" textColor="%s"/>
        """
        
        para_title = """   
                   <paraStyle name="%s" fontName="%s" fontSize="%s" textColor="%s" alignment="%s"  />
        """
        
        para_small = """
                   <paraStyle name="%s" fontName="Courier" fontSize="8" textColor="%s" alignment="%s"/>
        """           
        
        para_group = """   
                   <paraStyle name="%s" fontName="%s" fontSize="%s" textColor="%s" leftIndent="%s" />
        """
        
        rml_record = """
        
        <blockTable colWidths="60.0,60.0,60.0,60.0,60.0,60.0,60.0,60.0" style="%s">
          <tr>
           <td><para style="%s">%s</para></td>
           <td><para style="%s">%s</para></td>
           <td><para style="%s">%s</para></td>
           <td><para style="%s">%s</para></td>
           <td><para style="%s">%s</para></td>
           <td><para style="%s">%s</para></td>
           <td><para style="%s">%s</para></td>
           <td><para style="%s">%s</para></td>
          </tr>
       </blockTable>
        """
                            
        i = 1
        c = 0 
        
        for obj in items:
            
            c = c + 1 
            
            rml = rml + get_style_table_for_rml('T' + str(i), obj.header_table_id.borders_style, obj.header_table_id.borders_color, obj.header_table_id.borders_width)  
            rml = rml + get_style_table_for_rml('T' + str(i + 1), obj.detail_table_id.borders_style, obj.detail_table_id.borders_color, obj.detail_table_id.borders_width)
            rml = rml + (para_small % ('small' + str(c), obj.title_color , obj.title_alignment))   
            rml = rml + (para_title % ('titleReport' + str(c), obj.title_font_name, obj.title_font_size, obj.title_color, obj.title_alignment))        
            rml = rml + (para_text % ('P' + str(i), obj.header_table_id.text_font_name, obj.header_table_id.text_font_size, obj.header_table_id.text_color))           
            rml = rml + (para_text % ('P' + str(i + 1), obj.detail_table_id.text_font_name, obj.detail_table_id.text_font_size, obj.detail_table_id.text_color))
            
            i = i + 2
                  
        i = 1
        c = 0 
        
        rml = rml + """
                </stylesheet>
                <story>
        """
           
        for obj in items:
            
            title_rml = """
                <para style="titleReport%s">%s</para> 
                """ % (str(c + 1), 'Ejemplo de informe con ' + obj.name)
            
            title_rml = title_rml + """
                <spacer length="15" />            
            """

            title_rml = title_rml + """
                <para style="small""" + str(c + 1) + '">' + obj.header_table_id.name + ' ' + obj.detail_table_id.name + """ 
                </para> 
            """    
                           
            rml = rml + title_rml  
            rml = rml + spacer
            rml = rml + (table_header % ('T' + str(i), 'P' + str(i) , 'P' + str(i), 'P' + str(i), 'P' + str(i), 'P' + str(i), 'P' + str(i), 'P' + str(i), 'P' + str(i))) 
            rml = rml + spacer
        
            dinamic_data = ''    
            
            for j in range(1, 5):
                p1 = 'T' + str(i + 1)
                p2 = 'P' + str(i + 1)
                celda = 'cell ' + str(j)  
                dinamic_data = dinamic_data + (rml_record % (p1, p2, celda + ',1', \
                p2 , celda + ',2' , p2 , celda + ',3' , p2 , celda + ',4' , \
                p2 , celda + ',5' , p2 , celda + ',6' , p2 , celda + ',7' , \
                p2 , celda + ',8'))
                
            i = i + 2
            
            if c == 0:
               rml = rml + """
                  <section>
               """
               
            c = c + 1   
                           
            rml = rml + dinamic_data
            rml = rml + spacer
                        
        rml = rml + """
            </section>
          </story>     
        </document>
        """
       
        #file_destino = os.path.join( 'df_report', 'df_report_style', 'report', 'report_aplicate_style.rml' )
        file_destino = path_module('df_report') + '/df_report_style/report/report_aplicate_style.rml' 
        save_file( file_destino, rml )
        
          
df_report_style()
