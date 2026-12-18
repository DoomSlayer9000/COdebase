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
import sys
import addons
import base64
from osv import fields, osv
from lxml.html import _transform_result
from tools.translate import _

def _obtener_lista(field_ids):
    lista=[]
    for i in field_ids:
        if (i.column_header):
           lista.append(i.column_header)
        else:
           lista.append(i.field_id.field_description)   
    return lista

def _obtener_cant_filas(lista):
    cant_fil = 0 
    for i in range(len(lista)): 
        elem = lista[i]
        if elem.count('|')+1 > cant_fil:
           cant_fil = elem.count('|') + 1
    return cant_fil

def _obtener_columnas_padre(c,padre,lista):
     cp = 0
     for i in range( c, len(lista)):
         current  = lista[i]
         p        = current.find('|')
         compare  = current[0:p]
         if ( p > -1) and ( padre==compare):
            cp = cp + 1
         else:
           break   
     return cp
    
def _get_blockspan(field_ids):
    lista = _obtener_lista(field_ids)
    cf = _obtener_cant_filas(lista)
    cc = len(lista)
    matriz = [[None] * cc for i in range(cf)]
    prof_x_col=[]
    for i in range(cc):
        elem = lista[i]
        prof_x_col.append(elem.count('|'))
        
    template=''    
    for f in range(cf):
        c = 0
        while c<=cc-1:
           elem = lista[c]
           if elem=='':
              c= c + 1
              continue
           prof = elem.count('|')
           if prof==0:
              matriz[f][c]=elem
              lista[c]='' 
              template= template + """
              <blockSpan start="%s,%s" stop="%s,%s" />"""  % (c , f , c , cf-1 )
              c = c + 1
              continue
           
           p = elem.find('|')
           padre = elem[0:p]
           matriz[f][c]=padre
           colpadre = _obtener_columnas_padre(c,padre,lista)
           end_c = c + colpadre - 1
           template= template + """
           <blockSpan start="%s,%s" stop="%s,%s" />"""  % (c , f , end_c , f )
           #Quitar padre              
           for aux in range(c , end_c + 1 ):
               elem = lista[aux]
               lista[aux] = elem[p+1:]
           c = end_c + 1  
                
    cadmatriz=""""""
    for f in range(cf):
        cadmatriz=cadmatriz+"""<tr>
        """
        for c in range(cc):
            if matriz[f][c]==None:
               cadmatriz=cadmatriz+"""<td></td>
               """ 
            else:
               if prof_x_col[c]==0:
                  cadmatriz=cadmatriz+"""<td><para style="pTotalString">""" + matriz[f][c] + """</para></td>
                 """
               else:     
                 cadmatriz=cadmatriz+"""<td><para style="pCenter">""" + matriz[f][c] + """</para></td>
                 """    
        cadmatriz=cadmatriz + """</tr>
               """                  

    if cf > 1:                
       return template , cadmatriz , 1
    else:
       return template , cadmatriz , 0 

def _transform_xls_data(cadena,veces):
     i=1
     while i <=veces: 
       p1 = cadena.find('<td>')
       p2 = cadena.find('</td>')
       
       
       if (p1>-1) and (p2>-1):
           result = cadena[p2+5:]
           cadena = '****' * i + result
           
       i = i + 1            
     
     cadena = cadena.replace('****' * veces ,'<td></td>'*veces)
     
     return cadena
 
def _transform_resumen2group(cadgroup,cadresumen):
     #Determinar si hay algun resumen
     p1 = cadresumen.find('<tr>')
     if p1 ==-1:
        return cadgroup
     #Reemplazar el model para totales del llave
     cadresumen = cadresumen.replace('model/','$llave/') 
     result=''
     p1 = cadresumen.find('<td>')
     p2 = cadresumen.find('</td>')
     while p1>-1: 
           cadinside1 = cadresumen[p1+4:p2].strip()
           if cadinside1 == """<para style="pTotalString"><xsl:call-template name="records_count"/></para>""":
              cadinside1 = """<para style="pTotalString"><xsl:value-of select="format-number(count($llave/campo1),'#')"></xsl:value-of></para>"""
           
           cadresumen = cadresumen[p2+5:]
           p1 = cadgroup.find('<td>')
           p2 = cadgroup.find('</td>')
           if p1 >-1:              
              cadinside2 = cadgroup[p1+4:p2].strip()
              cadgroup   = cadgroup[p2+5:]
              result=result + '<td>' + cadinside2 + '</td>' 
           else:
              result=result + '<td>' + cadinside1 + '</td>'

           p1 = cadresumen.find('<td>')
           p2 = cadresumen.find('</td>')
     
     return result

def _get_min_max(type):
    min = -sys.maxint - 1
    max = sys.maxint
    if type == "float":
        min = sys.float_info.min
        max = sys.float_info.max
    return str(min), str(max)
            
def _calc_width_col(type, size, total_w, strmax, col_widths_list):
    s = 0          
    if type in ('date'):  
        s = 80                        
        strmax -= s      
    elif type in ('time', 'float', 'integer'):
        s = 60                        
        strmax -= s
    else:
        total_w += size / 28 + 1  
    col_widths_list.append(s)
    return total_w, strmax

def _get_element_not_numeric_in_list( lista):
    i=0
    invalid_colum=''
    for n in lista:
        i=i+1
        if not n.isdigit():            
            if len(invalid_colum) > 0:
                invalid_colum= invalid_colum + ',' + str(i)
            else:
                invalid_colum= invalid_colum + str(i)
    return invalid_colum           
#---------------------------------------------------------------            
#---------------------------------------------------------------
def _get_col_width(report_obj,cr,uid,context=None):     
    result = {}
    cant_columnas_visibles = len(report_obj.field_ids)
    
    if len(report_obj.model_ids) < 1 or len(report_obj.field_ids) < 1:
        return result
           
    page_width,page_height,include_border,frame_x,frame_y,frame_width,frame_height = report_calculate_size_init(report_obj)
    strmax = frame_width
    
    # CALCULATE FOR IDEM COLWIDTH
    if report_obj.columns_width_mode=='1':  
       idem_width = frame_width / cant_columnas_visibles   
       col_widths_str = ',' + str(idem_width)
       col_widths_str = col_widths_str * cant_columnas_visibles
       col_widths_str = col_widths_str[1:] 
       return col_widths_str
   
    # CALCULATE FOR TYPE FIELD    
    col_widths_list = [] 
    fields_size_type=[] 
    total_w = 0.0 
    i=0  
    for field in report_obj.field_ids:
        
#       if field.isvisible==True:
        field.field_id.model_id.model    
            #dict_field_prop = report_obj.pool.get(report_obj.model_ids[0].model).fields_get(cr, uid, field.field_id.name, context=context)
            
        dict_field_prop = report_obj.pool.get(field.field_id.model_id.model).fields_get(cr, uid, field.field_id.name, context=context)
                
        size = dict_field_prop[field.field_id.name].get('size', 56)
        type = dict_field_prop[field.field_id.name]['type']
        fields_size_type.append((size , type))
        i+=1
        total_w , strmax = _calc_width_col(type, size, total_w, strmax, col_widths_list)
            
        
    for f in range(i):
        size, type = fields_size_type[f]                               
        if not col_widths_list[f]:
            size = size / 28 + 1
            col_widths_list[f] = strmax * size / total_w  
    
    col_widths_str = ','.join(map(str, col_widths_list))
    
    # ESPECIFICACTION BY USER
    if report_obj.columns_width_mode=='2':
       user_col_widths_str = report_obj.columns_width_str if report_obj.columns_width_str!=False else ''  
       lista = user_col_widths_str.split(',') if user_col_widths_str <>'' else []
       elem_lista = len(lista)
       invalid_colum = _get_element_not_numeric_in_list(lista) 
       if len(invalid_colum) > 0:  raise osv.except_osv(_('Error!'), _('Some element of the list is not numerical. Columns: %s') % ( invalid_colum ) )
       if elem_lista<>cant_columnas_visibles:
          str_cc = str(cant_columnas_visibles) 
          str_uc = str(elem_lista)
          cad = str_cc + _(' fields and ') + str_uc + _(' column width specification')     
          raise osv.except_osv(_('Missing column width!!'), _(cad) )
#       else: # IDEM ELEMENT CHECK NUMERIC
#          error_number = False 
#          invalid_colum=''
#          i = 0
#          for n in lista:
#              i=i+1
#              if not n.isdigit():
#                 error_number = True
#                 if len(invalid_colum) > 0:
#                    invalid_colum= invalid_colum + ',' + str(i)
#                 else:
#                    invalid_colum= invalid_colum + str(i)
#                                        
#          if len(invalid_colum) > 0:
#             raise osv.except_osv(_('Error!'), _('Some element of the list is not numerical. Columns: %s') % ( invalid_colum ) )      
      
       col_widths_str = user_col_widths_str
    
    return col_widths_str
   
#def _get_col_width(report_obj,cr,uid,context=None):     
#    result = {}
#    if len(report_obj.model_ids) < 1 or len(report_obj.field_ids) < 1:
#        return result    
#    page_width,page_height,include_border,frame_x,frame_y,frame_width,frame_height = report_calculate_size_init(report_obj)
#    strmax = frame_width
#        
#    col_widths_list = [] 
#    fields_size_type=[] 
#    total_w = 0.0 
#    i=0  
#    for field in report_obj.field_ids:
#        field.field_id.model_id.model    
#        #dict_field_prop = report_obj.pool.get(report_obj.model_ids[0].model).fields_get(cr, uid, field.field_id.name, context=context)
#        
#        dict_field_prop = report_obj.pool.get(field.field_id.model_id.model).fields_get(cr, uid, field.field_id.name, context=context)
#            
#        size = dict_field_prop[field.field_id.name].get('size', 56)
#        type = dict_field_prop[field.field_id.name]['type']
#        fields_size_type.append((size , type))
#        i+=1
#        total_w , strmax = _calc_width_col(type, size, total_w, strmax, col_widths_list)
#        
#    for f in range(i):
#        size, type = fields_size_type[f]                               
#        if not col_widths_list[f]:
#            size = size / 28 + 1
#            col_widths_list[f] = strmax * size / total_w  
#    
#    col_widths_str = ','.join(map(str, col_widths_list))
#    return col_widths_str           
                               
def _get_align_format(type):
    format = ""       
    align = "LEFT"         
    if type == 'integer':
        format = "\"%i\" %"
        align = "RIGHT"
    elif type == 'float':
        format = "\"%.2f\" %" 
        align = "RIGHT"
    return format, align  

def _get_style_table_for_rml(table_id, table_style, color_name, width):
    """  Result the blockTableStyle for RML TableStyle
    --------------------------------------------------------|
    | Borders  |    Below   |    Complete    |   AboveBelow | 
    | ---------|------------|----------------|--------------|   
    |  ______  |            |   ___________  |  __________  |
    | |      | |            |  |     |     | |              |
    | |      | |            |  |     |     | |              |
    | |______| |   ________ |  |_____|_____| |  __________  |
    |          |            |                |              |
    -----------|------------|----------------|--------------|
    """  
    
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
       """ % (color_name, width, color_name, width)
       
    if table_style == 'Borders':    
       st = st + """
       <lineStyle kind="LINEABOVE"  colorName="%s" start="0,0"   stop="-1,0"  thickness="%s"/> 
       <lineStyle kind="LINEBELOW"  colorName="%s" start="0,0"   stop="-1,-1" thickness="%s"/>
       <lineStyle kind="LINEBEFORE" colorName="%s" start="0,0"   stop="0,0"   thickness="%s"/>
       <lineStyle kind="LINEAFTER"  colorName="%s" start="-1,-1" stop="-1,-1" thickness="%s"/>
       """ % (color_name, width, color_name, width, color_name, width, color_name , width)
       
    st = st + """
       </blockTableStyle>
       """   
    
    return st

def _default_table_style():
     
     rml = """<stylesheet> 
               <blockTableStyle id="Standard_Outline"><blockAlignment value="LEFT"/><blockValign value="TOP"/>
               </blockTableStyle>
     """
     para_text = """
        <paraStyle name="%s" fontName="%s" fontSize="%s" textColor="%s"/>
     """
     para_title = """   
        <paraStyle name="%s" fontName="%s" fontSize="%s" textColor="%s" alignment="%s" />
     """
     para_group = """   
        <paraStyle name="%s" fontName="%s" fontSize="%s" textColor="%s" leftIndent="%s"/>
     """
     rml = rml + _get_style_table_for_rml('tablePageHeader' , 'AboveBelow', '#000000', '1')  
     rml = rml + _get_style_table_for_rml('tablePageDetails', 'Below' , '#C0C0C0', '0.3')
     rml = rml + _get_style_table_for_rml('tablePageTotals' , 'AboveBelow', '#000000', '1') 
     rml = rml + """
                  <initialize>
                     <paraStyle name="all" alignment="justify"/>
                  </initialize>
     """
     rml = rml + (para_title % ('titleReport', 'Helvetica-Bold', '14', '#000000', 'CENTER'))        
     rml = rml + (para_title % ('pNumber', 'Helvetica', '10', '#000000', 'RIGHT'))
     rml = rml + (para_title % ('pString', 'Helvetica', '10', '#000000', 'LEFT'))
     rml = rml + (para_title % ('pTotalNumber', 'Helvetica-Bold', '10', '#000000' , 'RIGHT'))
     rml = rml + (para_title % ('pTotalString', 'Helvetica-Bold', '10', '#000000' , 'LEFT'))
     rml = rml + (para_text % ('pHeader', 'Helvetica-Bold', '10', '#000000'))           
     rml = rml + (para_group % ('pGroup1', 'Helvetica-Bold', '10', '#0000FF', '1in'))
     rml = rml + (para_group % ('pGroup2', 'Helvetica-Bold', '10', '#0000FF', '3in'))
     rml = rml + (para_group % ('pGroup3', 'Helvetica-Bold', '10', '#0000FF', '4in'))
     rml = rml + (para_group % ('pGroup4', 'Helvetica-Bold', '10', '#0000FF', '6in')) 
     rml = rml + """
             </stylesheet>
     """
     return rml

##---------------------------------- NLM
 
def report_rml_size_init(page_width,page_height, show_boundary, frame_x, frame_y, frame_width, frame_height):
    
    return """<?xml version="1.0" encoding ="utf-8"?> 
        <document filename="report.pdf"> 
           <template pageSize="(%s,%s)"
             showBoundary="%s"                          
             author="Desoft SA" allowSplitting="20"> 
             <pageTemplate id="template_page"> 
                 <frame id="first_frame" x1="%s" y1="%s" width="%s" height="%s"/>
             </pageTemplate>
           </template>""" % (page_width,page_height,show_boundary,frame_x,frame_y,frame_width,frame_height)
    
def report_convert_cm_2_point( cm ):
    return cm * 28.8 

def report_calculate_size_init(report_obj):
            
    if (report_obj.paper_format == 'a4'):
        page_width = 595
        page_height= 842
    else:
        page_width = 612
        page_height= 792
                  
    if(report_obj.paper_orientation == 'landscape'):
        page_pivot = page_width
        page_width = page_height
        page_height = page_pivot

    # paint black border line in frame
    
    include_border='0' #        
    if (report_obj.include_border_frame):
        include_border='1'        
         
    point_lm = report_convert_cm_2_point(report_obj.left_margin)
    point_bm = report_convert_cm_2_point(report_obj.bottom_margin)
    point_tm = report_convert_cm_2_point(report_obj.top_margin)
    point_rm = report_convert_cm_2_point(report_obj.right_margin)
                
    frame_x = point_lm
    frame_y = point_bm
    
    frame_width = page_width -  point_lm - point_rm
    frame_height = page_height -  point_tm - point_bm
        
    return page_width,page_height,include_border,frame_x,frame_y,frame_width,frame_height

##END --------------------------------- NLM

# ADD BY NEO

def explore_display_field(obj,cr,uid,model_name):
    model=obj.pool.get(model_name)   
    fields_pool=obj.pool.get("ir.model.fields")    
    fields_obj=fields_pool.browse(cr,uid,fields_pool.search(cr,uid,[('model',"=",model_name)]))    
    result="None"
    for field in fields_obj:
        if field.name=="name":
            result="name"
            break
        if field.ttype=="char":
            result= field.name             
    return result
  
def _path2docs():
        return addons.get_module_path('df_report') + "/report/"
    
def copy_report_logo(cr,uid,company_pool,module_name,context):
    id=company_pool.search(cr,uid,[])
    logo=company_pool.browse(cr,uid,id)[0].logo
    path=addons.get_module_path('base') + "/res/res_company_logo.png"
    
    with open(path,'wb') as handle:
                handle.write(base64.decodestring(logo))
    return logo
    
# ---------------------------------------------        
# By Nelson. Make template for selection field 
# Use for XML - XLS   
# ---------------------------------------------
     
def report_xml_field_seleccion(obj, cr, uid, ids, context=None):       
    i=0
    xml=''
    for field in obj.field_ids:
        
        model = obj.pool.get(field.field_id.model_id.model)
        
        fields_dic=model.fields_get(cr, uid, field.field_id.name, context=context)
        field_type=fields_dic[field.field_id.name]['type']
        display_name=field.field_id.name
        i+=1
        if field_type=="selection":
            
            lista = fields_dic[display_name]['selection']
           
            
            xml=xml +"""  
                <xsl:template name="selection_"""  +  str(i) + """">                          
                   <xsl:param name="valor_selec"/>
                   
                <xsl:choose> """
                 
            s_choose=""" """
                 
            for elemento in lista:
                cod = elemento[0]  # key selection
                des = elemento[1]  # value
                
                des = translate_field_desc(cr,uid, obj , des, 'selection', model)
                
                s_keyvalue = """  
                   <xsl:when test="$valor_selec='%s'">%s</xsl:when>
                """ % (cod,des)       
                s_choose= s_choose + s_keyvalue
                                                               
            xml = xml + s_choose + """                           
            </xsl:choose>
                 </xsl:template>"""
              
    return xml

# ----------------------------------------
# Add by NELSON.  Selection for many model   
# ----------------------------------------

def explore_from_main_model(obj,cr,uid,model_main,model_compare,campo_selec, list_model):
            
    model_name = model_compare.model
    
    if model_main == model_name :       
       return campo_selec
    
    temp = obj.pool.get("ir.model.fields")
    #result = temp.browse(cr,uid,temp.search(cr,uid,['&',('model','=',model_main),('relation','=',model_name)] ))
    result = temp.browse(cr,uid,temp.search(cr,uid,['&',('model','=',model_main),('relation','=',model_name), ('ttype','in',['many2one','one2many']) ]))
             

    if result != [] :
       return result[0].name + "." + campo_selec
    else:
       result = temp.browse(cr,uid,temp.search(cr,uid,['&',('model','=',model_main),('relation','!=','')]))
       
       if result == []:          
           return ''
       else :
           
           for item in result:
               if item.relation in list_model :
                  #by nelson 
                  if item.ttype in ['many2one','one2many']:                    
                     tmp_explore = explore_from_main_model(obj,cr,uid,item.relation,model_compare,campo_selec,list_model)
                     if tmp_explore != '':
                        return item.name + "." + tmp_explore                     
                                         
    return ''

def test_explorer(obj, cr, uid, ids, model_ids, main_model_id , context=None):  
   
    main_model = main_model_id.model    
    
    list_model=[]                      
                
    for campo in model_ids:                       
        list_model.append(campo.model)                 

    x=''
    
    dicc_field_xml={}
    
    i = 1
    
    for campo in ids:
                               
        select_model = campo.field_id.model_id
        select_campo = campo.field_id.name
                                          
        dicc_field_xml[str(i)]  = explore_from_main_model(obj,cr,uid,main_model, select_model, select_campo, list_model)
        
        i=i+1                
       
                  
    return dicc_field_xml    

# ------------------------------------------------------------------------------------------
# End by NELSON.  Selection for many model. 
# USE : report report_generate_xml first line code  
# ------------------------------------------------------------------------------------------
         
def report_generate_xml(obj, cr, uid, ids, model_ids, main_model_id, context=None):  
             
    name_fld_xml = test_explorer(obj, cr, uid, ids, model_ids, main_model_id , context=None)
        
    xml_date="""
    <itemsDate type="call" name="get_number_date" args="" model="df.report.base.utils">
         <numberDate value="format_date_number" ></numberDate>
    </itemsDate>
    """
    
    any_date = False
                 
    xml="""<?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE models>
    <models>
        <model type="fields" name="id">
    """
                
    i=0
    
    for field in obj.field_ids:
        
        model=obj.pool.get(field.field_id.model_id.model)
        fields_dic=model.fields_get(cr, uid, field.field_id.name, context=context)
        field_type=fields_dic[field.field_id.name]['type']
        display_name=field.field_id.name
        
        if field_type=='datetime' or field_type=='date': 
           any_date = True
               
        i+=1
     
            
        xml+="""      <campo%d type="field" name="%s"></campo%d>""" % (i,name_fld_xml[str(i)],i)
        
        xml= xml + """
           """
    
    
    if any_date==True:
       xml= xml + xml_date 
            
        
    xml+="""</model>
    </models>""" 
    
    
        
    return xml    


def translate_field_desc(cr,uid, report_obj,str_find,str_type,in_model):
    result = str_find
    model_t = report_obj.pool.get('ir.translation') 
  #  search_result = model_t.search(cr, uid, [('type', '=', 'field'), ('src', '=', str_find),(in_model, 'in', 'name')])
    search_result = model_t.search(cr, uid, [('type', '=', str_type), ('src', '=', str_find)])
    if search_result:
       obj = model_t.browse(cr, uid, search_result[0], context=None)
       result = obj.value
    return result      
    
    return result
def report_generate_headers_columns(cr,uid,report_obj,field_ids):
    xsl=""
    for i in field_ids:
        str_find = i.field_id.field_description
        in_model = i.field_id.model
        new_value = translate_field_desc(cr,uid, report_obj , str_find, 'field', in_model)
        if i.field_id.ttype=="integer" or i.field_id.ttype=="float" or i.field_id.ttype=='date' or i.field_id.ttype=='datetime':
            if (i.column_header):
                xsl+="""<td><para style="pHeaderR">%s</para></td>""" %(i.column_header)
            else:
              # xsl+="""<td><para style="pHeaderR">%s</para></td>""" %( i.field_id.field_description)
              xsl+="""<td><para style="pHeaderR">%s</para></td>""" % ( new_value )
        else:
            if (i.column_header):
                xsl+="""<td><para style="pHeader">%s</para></td>""" %(i.column_header)
            else:
              #  xsl+="""<td><para style="pHeader">%s</para></td>""" %( i.field_id.field_description)
                xsl+="""<td><para style="pHeader">%s</para></td>""" % ( new_value )
                
        xsl=xsl + """
        """ 
                                      
    return xsl

def report_generate_compount_key(field_ids):
    xsl=""
    cant=len(field_ids)
    if cant==1:
        xsl="campo1"
    else:
        xsl=""
        for i in range(0,cant):
             #if field_ids[i].group_method=='group':
             if field_ids[i].group_method=='group' or field_ids[i].group_method=='none':
                if xsl == "":
                    xsl="""campo%d""" %(i+1)
                else:
                    xsl+=""",'+',campo%d""" %(i+1)              
    return xsl
    
def report_generate_columns_widths(field_ids):
    xsl="colWiths='"
    cant=len(field_ids)
    if cant==1:
        xsl+=str(field_ids[0].column_width)
    else:        
        for i in field_ids:
            xsl+=","+str(i.column_width)
    xsl+=""                      
    return xsl

def report_generate_summarize_fields_xsl(field_ids,col_withs):
    table="""<blockTable  style="tablePageTotals" %s >
         <tr>
         %s
         </tr>        
         </blockTable>"""
    xsl=""
    flag=0
    cant=len(field_ids)
    for i in range(0,cant):
        style="pTotalNumber"
        if field_ids[i].field_id.ttype=="char":
            style="pTotalString"
            
        if field_ids[i].summary_method=='sum':
            flag=1
            if field_ids[i].field_id.ttype=="float":
                xsl+="""<td><para style="%s"><xsl:value-of select="format-number(sum(model/campo%d), '#.00')"></xsl:value-of></para></td>""" %(style,i+1)
            else:
                xsl+="""<td><para style="%s"><xsl:value-of select="sum(model/campo%d)"></xsl:value-of></para></td>""" %(style,i+1)                
        else:
            if field_ids[i].summary_method=='count':
                flag=1
                xsl+="""<td><para style="%s"><xsl:call-template name="records_muenchian"/></para></td>"""%(style)
            else:
                if field_ids[i].summary_method=='min':
                    flag=1
                    xsl+="""<td><para style="%s">
                                    <xsl:call-template name="minimun">
                                    <xsl:with-param name="pSequence" select="model/campo%d"/>
                                    </xsl:call-template>
                                </para></td>"""%(style,i+1)
                    
                else:
                    if field_ids[i].summary_method=='max':
                        flag=1
                        xsl+="""<td><para style="%s">
                                    <xsl:call-template name="maximun">
                                    <xsl:with-param name="pSequence" select="model/campo%d"/>
                                    </xsl:call-template>
                                </para></td>"""%(style,i+1)
                    else:
                        if field_ids[i].summary_method=='avg':
                            flag=1
                            xsl+="""<td><para style="%s"><xsl:value-of select="format-number(sum(model/campo%d) div count(model/campo%d), '#.00')"></xsl:value-of></para></td>"""%(style,i+1,i+1) 
                        else:
                            xsl+="""<td><para style="pString"></para></td>"""

        xsl=xsl + """
        """ 
                                 
    if flag==1: return table %(col_withs,xsl)
    return ""
#-----------------------------------------------------------
def report_transform_expresion(field_ids):
    return ""
#-----------------------------------------------------------
def report_generate_fields_xsl_general(field_ids,mode_list):
    if mode_list=='2':
       return report_generate_fields_xsl(field_ids)
    elif mode_list=='1':
       return report_generate_fields_xsl_primary_data(field_ids)
    elif mode_list=='3':
       return report_generate_fields_xsl_subtotal(field_ids)
  
def report_generate_fields_xsl_primary_data(field_ids):
    xsl=""
    cant=len(field_ids)       
    for i in range(0,cant):
        style="pNumber"
        if field_ids[i].field_id.ttype=="char":
            style="pString"
        if field_ids[i].field_id.ttype=="selection":
            style="pString"
            xsl+="""<td><para style="%s">
                        <xsl:call-template name="selection_%d">             
                        <xsl:with-param name="valor_selec" select="campo%d"/>                
                        </xsl:call-template>
                        </para></td>""" %(style,i+1,i+1)
        elif field_ids[i].field_id.ttype=="float":
            xsl+="""<td><para style="%s"><xsl:value-of select="format-number(campo%d, '#.00')"></xsl:value-of></para></td>""" %(style,i+1)
        elif field_ids[i].field_id.ttype=="datetime" or field_ids[i].field_id.ttype=="date" :
            xsl+="""<td><para style="%s"><xsl:call-template name="formato_fecha"><xsl:with-param name="valor" select="campo%d"/><xsl:with-param name="formato" select="itemsDate/numberDate"/></xsl:call-template></para></td>""" %(style,i+1)
        else:
            xsl+="""<td><para style="%s"><xsl:value-of select="campo%d"></xsl:value-of></para></td>""" %(style,i+1)

        xsl=xsl + """
            """ 
            
    return xsl
     
def report_generate_fields_xsl_subtotal(field_ids):
    xsl=""
    cant=len(field_ids)       
    for i in range(0,cant):
        style="pNumber"
        if field_ids[i].field_id.ttype=="char":
            style="pString"
        if field_ids[i].group_method=='sum':
            if field_ids[i].field_id.ttype=="float":
                xsl+="""<td><para style="%s"><xsl:value-of select="format-number(sum($vkeyGroup/campo%d), '#.00')"></xsl:value-of></para></td>""" %(style,i+1)
            else:
                xsl+="""<td><para style="%s"><xsl:value-of select="sum($vkeyGroup/campo%d)"></xsl:value-of></para></td>""" %(style,i+1)
        else:
                if field_ids[i].group_method=='count':
                    xsl+="""<td><para style="%s"><xsl:value-of select="count($vkeyGroup)"></xsl:value-of></para></td>"""%(style)
                else:
                        if field_ids[i].group_method=='min':
                            xsl+="""<td><para style="%s">
                                    <xsl:call-template name="minimun">
                                    <xsl:with-param name="pSequence" select="$vkeyGroup/campo%d"/>
                                    </xsl:call-template>
                                </para></td>"""%(style,i+1)
                        else:
                                    if field_ids[i].group_method=='max':
                                        xsl+="""<td><para style="%s">
                                        <xsl:call-template name="maximun">
                                        <xsl:with-param name="pSequence" select="$vkeyGroup/campo%d"/>
                                        </xsl:call-template>
                                        </para></td>"""%(style,i+1)
                                    else:
                                            if field_ids[i].group_method=='avg':
                                                xsl+="""<td><para style="%s"><xsl:value-of select="format-number(sum($vkeyGroup/campo%d) div count($vkeyGroup), '#.00')"></xsl:value-of></para></td>"""%(style,i+1)
                                            else:
                                                    xsl+="""<td></td>"""
                                                    
        xsl=xsl + """
        """                                              
                                                         
    return xsl

def report_generate_fields_xsl(field_ids):  
    xsl=""
    cant=len(field_ids)       
    for i in range(0,cant):
        tipo = field_ids[i].field_id.ttype
        style="pNumber"
        if field_ids[i].field_id.ttype=="char":
            style="pString"
        if field_ids[i].field_id.ttype=="selection":
            style="pString"
            xsl+="""<td><para style="%s">
                        <xsl:call-template name="selection_%d">             
                        <xsl:with-param name="valor_selec" select="campo%d"/>                
                        </xsl:call-template>
                        </para></td>""" %(style,i+1,i+1)
        elif field_ids[i].group_method=='sum':
            if field_ids[i].field_id.ttype=="float":
                xsl+="""<td><para style="%s"><xsl:value-of select="format-number(sum($vkeyGroup/campo%d), '#.00')"></xsl:value-of></para></td>""" %(style,i+1)
            else:
                xsl+="""<td><para style="%s"><xsl:value-of select="sum($vkeyGroup/campo%d)"></xsl:value-of></para></td>""" %(style,i+1)
        else:
                if field_ids[i].group_method=='count':
                    xsl+="""<td><para style="%s"><xsl:value-of select="count($vkeyGroup)"></xsl:value-of></para></td>"""%(style)
                else:
                        if field_ids[i].group_method=='min':
                            xsl+="""<td><para style="%s">
                                    <xsl:call-template name="minimun">
                                    <xsl:with-param name="pSequence" select="$vkeyGroup/campo%d"/>
                                    </xsl:call-template>
                                </para></td>"""%(style,i+1)
                        else:
                                    if field_ids[i].group_method=='max':
                                        xsl+="""<td><para style="%s">
                                        <xsl:call-template name="maximun">
                                        <xsl:with-param name="pSequence" select="$vkeyGroup/campo%d"/>
                                        </xsl:call-template>
                                        </para></td>"""%(style,i+1)
                                    else:
                                            if field_ids[i].group_method=='avg':
                                                xsl+="""<td><para style="%s"><xsl:value-of select="format-number(sum($vkeyGroup/campo%d) div count($vkeyGroup), '#.00')"></xsl:value-of></para></td>"""%(style,i+1)
                                            else:
                                               if field_ids[i].field_id.ttype=="datetime" or field_ids[i].field_id.ttype=="date":
                                                   xsl+="""<td><para style="%s"><xsl:call-template name="formato_fecha"><xsl:with-param name="valor" select="campo%d"/><xsl:with-param name="formato" select="itemsDate/numberDate"/></xsl:call-template></para></td>""" %(style,i+1)                                                    
                                               else:     
                                                   xsl+="""<td><para style="%s"><xsl:value-of select="campo%d"/></para></td>""" %(style,i+1)
                                                    
        xsl=xsl + """
        """                                             
    return xsl

def define_header_corporative(module_name,page_size_x,page_size_y,frame_x):
    line_x1=frame_x
    line_y1=page_size_y-43.2
    line_x2=page_size_x-57.6
    line_y2=line_y1
    text1_x=frame_x
    text1_y=line_y1-10
    text2_x=line_x2
    text2_y=text1_y
    logo_y=page_size_y / 30.07
    header=""" <!-- ==================================================================
   PLANTILLA PARA HEADER CORPORATIVO
 ====================================================================== -->
<xsl:template name="corporate_header">
    <xsl:variable name="h_full_left">                                                   
      <xsl:value-of select="//models/corporate-header/corporation/name"/>
      <xsl:value-of select="' '"/>                                            
    </xsl:variable>
    <xsl:variable name="h_full_right">                                                   
         <xsl:value-of select="//models/corporate-header/corporation/rml_header1"/>                      
    </xsl:variable>      
    <pageGraphics> 
        <image file="addons/base/res/res_company_logo.png"  x="1.3cm" y="%scm" height="40" />      
        <setFont name="DejaVu Sans" size="8"/><fill color="black"/> <stroke color="black"/> 
        <lines>%s %s %s %s</lines> 
        <drawString      x="%s" y="%s"> <xsl:value-of select="$h_full_left"></xsl:value-of></drawString> 
        <drawRightString x="%s"  y="%s"> <xsl:value-of select="$h_full_right"></xsl:value-of>- Pag: <pageNumber/>/<pageCount/></drawRightString> 
    </pageGraphics>
</xsl:template> """%(logo_y,line_x1,line_y1,line_x2,line_y2,text1_x,text1_y,text2_x,text2_y)
    return header


#----------------------------------------------------------------------------------
#----------------------------------------------------------------------------------
def _report_template_breaks_primary_data(data_in_tr):
    template = """
 <!-- ==================================================================
      PLANTILLA PARA DATOS PRIMARIOS CON Y SIN ROMPIMIENTOS
  ====================================================================== -->
<xsl:template name="breaks_primary_data">
            <xsl:choose>
                <!-- No hay rompimientos -->
                
                <xsl:when test="$mode_break=0">
                    <xsl:for-each select="model">
                       <xsl:sort/> 
                       <tr>
                         %(xls_data_fields)s
                       </tr>
                   </xsl:for-each>
                </xsl:when> 
                
                <!-- Romper por primera columna -->
                
                <xsl:when test="$mode_break=1">
                
                         <xsl:for-each select="model[generate-id()=generate-id(key('keyH1', campo1)[1])]">
                             <xsl:sort/> 
                             <xsl:variable name="vkeyGroup" select="key('keyH1', campo1)"/>
                              <xsl:call-template name="HeaderBreak"> 
                                  <xsl:with-param name="llave" select="$vkeyGroup"/> 
                                  <xsl:with-param name="nivel" select="1"/> 
                              </xsl:call-template>  
                              <xsl:call-template name="DetailsBreak"> 
                                  <xsl:with-param name="llave" select="$vkeyGroup"/>                                   
                              </xsl:call-template>  
                         </xsl:for-each>                        
                        
                </xsl:when> 
                
                <!-- Romper por primera y segunda columna -->
                
                <xsl:when test="$mode_break=2">

                     <xsl:for-each select="model[generate-id() = generate-id(key('keyH1', concat(generate-id(model),campo1))[1])]">
                     <xsl:sort/>                     
                             <xsl:variable name="vkeyGroup1" select="key('keyH1',campo1)" />
                              <xsl:call-template name="HeaderBreak"> 
                                 <xsl:with-param name="llave" select="$vkeyGroup1"/>
                                 <xsl:with-param name="nivel" select="1"/>
                              </xsl:call-template>  
                             <xsl:for-each select="$vkeyGroup1[generate-id()=generate-id(key('keyH2', concat(generate-id(model),   campo1,'+',campo2))[1])]">
                                   <xsl:variable name="vkeyGroup2" select="key('keyH2', concat(generate-id(model),  campo1,'+',campo2))"/>
                                   <xsl:call-template name="HeaderBreak">
                                       <xsl:with-param name="llave" select="$vkeyGroup2"/>
                                       <xsl:with-param name="nivel" select="2"/>
                                   </xsl:call-template>  
                                    <xsl:call-template name="DetailsBreak"> 
                                    <xsl:with-param name="llave" select="$vkeyGroup2"/>                                   
                                    </xsl:call-template>  
                             </xsl:for-each>
                     </xsl:for-each>
                </xsl:when> 
                
                <!-- Romper por primera , segunda y 3era columna -->
                
                <xsl:when test="$mode_break=3">

                     <xsl:for-each select="model[generate-id() = generate-id(key('keyH1', concat(generate-id(model),campo1))[1])]">
                     <xsl:sort/>                     
                             <xsl:variable name="vkeyGroup1" select="key('keyH1',campo1)" />
                              <xsl:call-template name="HeaderBreak"> 
                                 <xsl:with-param name="llave" select="$vkeyGroup1"/>
                                 <xsl:with-param name="nivel" select="1"/>
                              </xsl:call-template>  
                             <xsl:for-each select="$vkeyGroup1[generate-id()=generate-id(key('keyH2', concat(generate-id(model),   campo1,'+',campo2))[1])]">
                                   <xsl:variable name="vkeyGroup2" select="key('keyH2', concat(generate-id(model),  campo1,'+',campo2))"/>
                                   <xsl:call-template name="HeaderBreak">
                                       <xsl:with-param name="llave" select="$vkeyGroup2"/>
                                       <xsl:with-param name="nivel" select="2"/>
                                   </xsl:call-template>  
                                   <xsl:for-each select="$vkeyGroup2[generate-id()=generate-id(key('keyH3', concat(generate-id(model),   campo1,'+',campo2,'+',campo3 ))[1])]">
                                         <xsl:variable name="vkeyGroup3" select="key('keyH3', concat(generate-id(model),  campo1,'+',campo2,'+',campo3))"/>                                   
                                         <xsl:call-template name="HeaderBreak">
                                         <xsl:with-param name="llave" select="$vkeyGroup3"/>
                                         <xsl:with-param name="nivel" select="3"/>
                                         </xsl:call-template>  
                                         <xsl:call-template name="DetailsBreak"> 
                                         <xsl:with-param name="llave" select="$vkeyGroup3"/>                                   
                                         </xsl:call-template>  
                                    </xsl:for-each>                                                                      
                             </xsl:for-each>
                     </xsl:for-each>
                </xsl:when> 
           </xsl:choose>
</xsl:template> """
    return template

#----------------------------------------------------------------------------------
#----------------------------------------------------------------------------------

def _report_template_breaks_groups_no_details(key_compount,data_in_tr0,data_in_tr1,data_in_tr2,data_in_tr3):
    idemKeyH1 ="""
      <xsl:variable name="vkeyGroup1"  select="key('keyH1', campo1)"/>
         <xsl:call-template name="HeaderBreak"> 
            <xsl:with-param name="llave" select="$vkeyGroup1"/>
            <xsl:with-param name="nivel" select="1"/> 
         </xsl:call-template>
    """
    idemKeyH2 ="""
      <xsl:variable name="vkeyGroup2" select="key('keyH2', concat(generate-id(model),  campo1,'+',campo2))"/>  
      <xsl:call-template name="HeaderBreak">
         <xsl:with-param name="llave" select="$vkeyGroup2"/>
         <xsl:with-param name="nivel" select="2"/>
      </xsl:call-template>
    """
    idemKeyH3 ="""
      <xsl:variable name="vkeyGroup3" select="key('keyH3', concat(generate-id(model),  campo1,'+',campo2 ,'+',campo3))"/>
      <xsl:call-template name="HeaderBreak">
         <xsl:with-param name="llave" select="$vkeyGroup3"/>
         <xsl:with-param name="nivel" select="3"/>
      </xsl:call-template>
    """
    
    dict ={'key_compount': key_compount,
           'data_in_tr0': data_in_tr0,
           'data_in_tr1': data_in_tr1,
           'data_in_tr2': data_in_tr2,
           'data_in_tr3': data_in_tr3,
           'idem_key_h1': idemKeyH1,
           'idem_key_h2': idemKeyH2,
           'idem_key_h3': idemKeyH3}
  
    template = """
    <!-- ==================================================================
     PLANTILLA PARA DATOS AGRUPADOS SIN/ROMPIMIENTOS
 ====================================================================== --> 
    <xsl:template name="breaks_grouping_no_detail">
            <xsl:choose>
            
                <!-- No hay rompimientos -->
                
                <xsl:when test="$mode_break=0">
                         <xsl:for-each select="model[generate-id() = generate-id(key('key1', concat(generate-id(model), %(key_compount)s))[1])]">
                         <xsl:sort/>   
                         <xsl:variable name="vkeyGroup" select="key('key1', concat(generate-id(model),  %(key_compount)s))"/>
                         <tr>
                            %(data_in_tr0)s
                         </tr>        
                         </xsl:for-each>        
               </xsl:when>
                
                <!-- Romper por primera columna -->
                
                <xsl:when test="$mode_break=1">
                         <xsl:for-each select="model[generate-id()=generate-id(key('keyH1', campo1)[1])]">
                             <xsl:sort/>
                             %(idem_key_h1)s 
                              <xsl:for-each select="$vkeyGroup1[generate-id() = generate-id(key('key1', concat(generate-id(model), %(key_compount)s))[1])]">
                              <xsl:sort/>   
                              <xsl:variable name="vkeyGroup2" select="key('key1', concat(generate-id(model), %(key_compount)s))"/>
                              <tr>
                                %(data_in_tr1)s 
                              </tr>        
                              </xsl:for-each>                                 
                        </xsl:for-each>                            
                </xsl:when>
                
                <!-- Rompen por 1 y 2 columnas -->
                
                <xsl:when test="$mode_break=2">
                
                    <xsl:for-each select="model[generate-id() = generate-id(key('keyH1', concat(generate-id(model),campo1))[1])]">
                        <xsl:sort/>
                             %(idem_key_h1)s                 
                             <xsl:for-each select="$vkeyGroup1[generate-id() = generate-id(key('keyH2', concat(generate-id(model), campo1,'+',campo2))[1])]">
                                   <xsl:sort/>
                                   %(idem_key_h2)s
                                   <xsl:for-each select="$vkeyGroup2[generate-id() = generate-id(key('key1', concat(generate-id(model), %(key_compount)s))[1]) ]">                                                                
                                       <xsl:sort/>   
                                       <xsl:variable name="vkeyGroup3" select="key('key1', concat(generate-id(model), %(key_compount)s))"/>
                                       <tr>
                                          %(data_in_tr2)s
                                       </tr>        
                                   </xsl:for-each>                                 
                             </xsl:for-each>
                    </xsl:for-each>
                     
                </xsl:when>
                
                <!-- Rompen por 1, 2 y 3 columnas -->
                
                <xsl:when test="$mode_break=3">

                     <xsl:for-each select="model[generate-id() = generate-id(key('keyH1', concat(generate-id(model),campo1))[1])]">
                         <xsl:sort/>
                             %(idem_key_h1)s                     
                             <xsl:for-each select="$vkeyGroup1[generate-id() = generate-id(key('keyH2', concat(generate-id(model), campo1,'+',campo2))[1])]">
                                   %(idem_key_h2)s
                                   <xsl:for-each select="$vkeyGroup2[generate-id() = generate-id(key('keyH3', concat(generate-id(model), campo1,'+',campo2,'+',campo3))[1])]">
                                      %(idem_key_h3)s
                                      <xsl:for-each select="$vkeyGroup3[generate-id() = generate-id(key('key1', concat(generate-id(model), %(key_compount)s))[1]) ]">                                                                
                                          <xsl:sort/>   
                                          <xsl:variable name="vkeyGroup4" select="key('key1', concat(generate-id(model), %(key_compount)s))"/>
                                          <tr>
                                             %(data_in_tr3)s
                                          </tr>        
                                     </xsl:for-each>                                   
                                   </xsl:for-each>                                 
                             </xsl:for-each>
                     </xsl:for-each>
                     
                </xsl:when> 
           </xsl:choose>
</xsl:template> """ % dict
    return template
#----------------------------------------------------------------------------------
#----------------------------------------------------------------------------------
def _report_template_header_breaks(value1, value2, value3):
    template = """
 <!-- ==================================================================
 PLANTILLA PARA MOSTRAR LOS ENCABEZADOS DEL ROMPIMIENTO hasta 3 niveles
 ====================================================================== -->
 <xsl:template name="HeaderBreak">                          
    <xsl:param name="llave"/> 
    <xsl:param name="nivel"/> 
    <xsl:for-each select="$llave">            
       <xsl:if test="position()=1">    
             <xsl:choose>
                 <xsl:when test="$nivel=1">
                        <xsl:variable name="valueCampo">
                            <xsl:choose>
                               <xsl:when test="string-length(campo1) &gt; 0"><xsl:value-of select="campo1"></xsl:value-of></xsl:when>
                               <xsl:otherwise>Sin definir</xsl:otherwise>
                           </xsl:choose>    
                        </xsl:variable>
                        <tr>      
                           %s
                        </tr> 
                 </xsl:when> 
             <xsl:when test="$nivel=2">
                        <xsl:variable name="valueCampo">
                            <xsl:choose>
                               <xsl:when test="string-length(campo2) &gt; 0"><xsl:value-of select="campo2"></xsl:value-of></xsl:when>
                               <xsl:otherwise>Sin definir</xsl:otherwise>
                           </xsl:choose>    
                        </xsl:variable>
                        <tr>
                          %s
                        </tr>
             </xsl:when> 
             
             <xsl:when test="$nivel=3">
                        <xsl:variable name="valueCampo">
                            <xsl:choose>
                               <xsl:when test="string-length(campo3) &gt; 0"><xsl:value-of select="campo3"></xsl:value-of></xsl:when>
                               <xsl:otherwise>Sin definir</xsl:otherwise>
                           </xsl:choose>    
                        </xsl:variable>
                        <tr>      
                          %s
                        </tr>
             </xsl:when> 
         </xsl:choose>
      </xsl:if>        
  </xsl:for-each>                
 </xsl:template> """ % ( value1, value2 , value3 )
  
    return template  

#----------------------------------------------------------------------------------
#----------------------------------------------------------------------------------
def _report_template_details_breaks(data_in_tr1,data_in_tr2,data_in_tr3):
    template = """
    <!-- ==================================================================
    PLANTILLA PARA MOSTRAR RESTO DE LOS DETALLES SEGUN NIVEL DE ROMPIMIENTO
    ====================================================================== -->
    <xsl:template name="DetailsBreak">
        <xsl:param name="llave"/>                          
        <xsl:for-each select="$llave">            
           <xsl:choose>
               <xsl:when test="$mode_break=1">
                    <tr>
                       %s
                    </tr>
               </xsl:when> 
               <xsl:when test="$mode_break=2">
                    <tr>
                       %s
                   </tr>
               </xsl:when> 
               <xsl:when test="$mode_break=3">
                    <tr>
                       %s
                    </tr>
               </xsl:when>
          </xsl:choose>                
        </xsl:for-each>
    </xsl:template>""" % (data_in_tr1,data_in_tr2,data_in_tr3)
    return template
#----------------------------------------------------------------------------------
#----------------------------------------------------------------------------------
def report_template_td_empty():
    template = """
    <!--==================================================================
     PLANTILLA PARA MOSTRAR RESTO DE TD VACIAS SEGUN PARAMETRO 
    ====================================================================== -->
    <xsl:template name="EmptyTable">                          
       <xsl:param name="td"/>
       <xsl:if test="$td=1"> <td></td> </xsl:if>         
       <xsl:if test="$td=2"> <td></td> <td></td> </xsl:if>         
       <xsl:if test="$td=3"> <td></td> <td></td> <td></td> </xsl:if>         
       <xsl:if test="$td=4"> <td></td> <td></td> <td></td> <td></td> </xsl:if>         
       <xsl:if test="$td=5"> <td></td> <td></td> <td></td> <td></td> <td></td> </xsl:if>         
       <xsl:if test="$td=6"> <td></td> <td></td> <td></td>  <td></td> <td></td> <td></td> </xsl:if>             
       <xsl:if test="$td=7"> <td></td> <td></td> <td></td> <td></td>  <td></td> <td></td> <td></td> </xsl:if>
       <xsl:if test="$td=8"> <td></td> <td></td> <td></td> <td></td> <td></td><td></td> <td></td> <td></td> </xsl:if>
       <xsl:if test="$td=9"> <td></td> <td></td> <td></td> <td></td> <td></td><td></td> <td></td> <td></td> <td></td></xsl:if>
       <xsl:if test="$td=10"><td></td> <td></td> <td></td> <td></td> <td></td><td></td> <td></td> <td></td> <td></td><td></td></xsl:if>
       <xsl:if test="$td=11"><td></td> <td></td> <td></td> <td></td> <td></td><td></td> <td></td> <td></td> <td></td><td></td><td></td></xsl:if>
       <xsl:if test="$td=12"><td></td> <td></td> <td></td> <td></td> <td></td><td></td> <td></td> <td></td> <td></td><td></td><td></td><td></td></xsl:if>
       <xsl:if test="$td=13"><td></td> <td></td> <td></td> <td></td> <td></td><td></td> <td></td> <td></td> <td></td><td></td><td></td><td></td><td></td></xsl:if>                               
    </xsl:template>"""
    return template
#----------------------------------------------------------------------------------
#----------------------------------------------------------------------------------
def report_generate_xsl(cr,uid,cant,style,titulo,field_ids,report_obj,col_withs_str): 
    # get the module name
    model_data_related = report_obj.pool.get('ir.model.data') 
    search_result = model_data_related.search(cr, uid, ['&', ('model', '=', 'ir.model'), ('res_id', '=', report_obj.model_ids[0])])
    search_result = model_data_related.browse(cr, uid, search_result[0], context=None)
    module_name = search_result.module
        
    key_compount=report_generate_compount_key(field_ids)   
    page_size_x,page_size_y,include_border,frame_x,frame_y,frame_width,frame_height = report_calculate_size_init(report_obj)
    mode_list = report_obj.mode_list
     
    cant_break = int(report_obj.break_nivel)
    
    if mode_list =='3': 
       cant_break =0
              
    template_selection = report_xml_field_seleccion(report_obj, cr, uid, None, None)
    template_header=define_header_corporative(module_name,page_size_x,page_size_y,frame_x)
    
    xls_group_if_details = report_generate_fields_xsl_general(field_ids,'3')
    if mode_list=='3':
       xls_group_if_details = str(xls_group_if_details).replace('pNumber','pTotalNumber')
    
    with_corporate_header= """
    """
    if report_obj.include_header==True:
       with_corporate_header= """<xsl:call-template name="corporate_header"/>"""                    
    
                        
    xls_sumarize_fields = report_generate_summarize_fields_xsl(field_ids,col_withs_str)
    xls_sumarize_fields = str(xls_sumarize_fields).replace('records_muenchian','records_count')
    xls_data_fields =  report_generate_fields_xsl_general(field_ids,mode_list)
    cant_field = len(field_ids)
        
    new_data_fields1 = _transform_xls_data(xls_data_fields,1)
    new_data_fields2 = _transform_xls_data(xls_data_fields,2)
    new_data_fields3 = _transform_xls_data(xls_data_fields,3)
    new_data_fields  = _transform_xls_data(xls_data_fields,cant_break)     
    
    template_breaks_primary_data = _report_template_breaks_primary_data(xls_data_fields)
    
    header_colum = report_generate_headers_columns(cr,uid, report_obj,field_ids)
    
    template_blockspan , header_colum_span , span_header = _get_blockspan( field_ids )
            
    idemValue ="""<td><para style="pTotalString"><xsl:value-of select="$valueCampo"></xsl:value-of></para></td>"""
    
    idemSeleccion= """<td>
                        <para style="pTotalString">
                          <xsl:call-template name="selection_%s"><xsl:with-param name="valor_selec" select="campo%s"/>                
                          </xsl:call-template>
                        </para>
                     </td>"""
    value1 = idemValue
    value2 = "<td></td>"          + idemValue
    value3 = "<td></td><td></td>" + idemValue
           
    if field_ids[0].field_id.ttype=="selection":  
       value1 = idemSeleccion % ('1','1')
    if cant_field > 1: 
       if field_ids[1].field_id.ttype=="selection":  
          value2 = "<td></td>" + idemSeleccion % ('2','2')
    if cant_field > 2:                   
        if field_ids[2].field_id.ttype=="selection": 
           value3 = "<td></td><td></td>" + idemSeleccion % ('3','3')
                
    if xls_sumarize_fields.find('<td>')>-1:     
       value1 =  _transform_resumen2group(value1 , xls_sumarize_fields)
       value2 =  _transform_resumen2group(value2 , xls_sumarize_fields)
       value3 =  _transform_resumen2group(value3 , xls_sumarize_fields)
    else:
       value1 = value1 + ("""<xsl:call-template name="EmptyTable"> <xsl:with-param name="td" select="%d"/></xsl:call-template>""") % (cant_field-1) 
       value2 = value2 + ("""<xsl:call-template name="EmptyTable"> <xsl:with-param name="td" select="%d"/></xsl:call-template>""") % (cant_field-2)
       value3 = value3 + ("""<xsl:call-template name="EmptyTable"> <xsl:with-param name="td" select="%d"/></xsl:call-template>""") % (cant_field-3)
               
    template_header_breaks  = _report_template_header_breaks(value1,value2,value3)
    template_details_breaks = _report_template_details_breaks(new_data_fields1,new_data_fields2,new_data_fields3) + report_template_td_empty()
   
    xls_data_fields1 = _transform_xls_data( xls_data_fields , 1)
    xls_data_fields1 = xls_data_fields1.replace('$vkeyGroup', '$vkeyGroup2')
    
    xls_data_fields2 = _transform_xls_data( xls_data_fields , 2)
    xls_data_fields2 = xls_data_fields2.replace('$vkeyGroup', '$vkeyGroup3')
    
    xls_data_fields3 = _transform_xls_data( xls_data_fields , 3)
    xls_data_fields3 = xls_data_fields3.replace('$vkeyGroup', '$vkeyGroup4')
            
    template_group_breaks_nodetail  = _report_template_breaks_groups_no_details(key_compount, xls_data_fields, xls_data_fields1, xls_data_fields2, xls_data_fields3)
    
    
    with_pto_header="""
    """
    if report_obj.repeat_header==True:
       if span_header==0: 
          with_pto_header = """
                         <pto_header>
                            <para  style="titleReport">%s</para>
                             <spacer length="15"/>
                            <xsl:call-template name="head_column"/>
                            </pto_header>
                        """ % ( titulo )
       else:
          with_pto_header = """
                         <pto_header>
                            <para  style="titleReport">%s</para>
                             <spacer length="15"/>
                            <xsl:call-template name="head_column_span"/>
                            </pto_header>
                        """ % ( titulo )
    
#End by Nelson    

    if span_header==1:
       p1 = style.find('<blockTableStyle id="tablePageHeader">')
       p2 = style.find('</blockTableStyle>',p1)
       old_style = style[p1:p2+18]
       copia     = old_style
       old_style = old_style.replace('</blockTableStyle>','')
       new_style = old_style + template_blockspan + '</blockTableStyle>'
       style = style.replace(copia,new_style)        
       
               
    xsl= """<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:fo="http://www.w3.org/1999/XSL/Format">
<!-- ==================================================================
     Definir cantidad de rompimientos 
 ====================================================================== -->
<xsl:variable name="mode_break">
     <xsl:value-of select="%(mode_break)s"/>
 </xsl:variable>
 
 <xsl:variable name="header_span">
     <xsl:value-of select="%(span_header)s"/>
 </xsl:variable>
 
 <!-- ==================================================================
    Definir cantidad de campos agrupados
 ====================================================================== -->
<xsl:key name="key1"  match="model" use="concat(generate-id(model), %(key_compount)s)"/>
 <!-- ==================================================================
    Definir variable para rompimientos (hasta 4)
 ====================================================================== -->
<xsl:key name="keyH1"  match="model" use="concat(generate-id(model), campo1)"/>
<xsl:key name="keyH2"  match="model" use="concat(generate-id(model), campo1,'+',campo2)"/>
<xsl:key name="keyH3"  match="model" use="concat(generate-id(model), campo1,'+',campo2,'+',campo3)"/>
<xsl:key name="keyH4"  match="model" use="concat(generate-id(model), campo1,'+',campo2,'+',campo3,'+',campo4)"/>
<xsl:template match="/">
     <xsl:apply-templates select="models"/>
</xsl:template>
<xsl:template match="models">
    <document>
         <template pageSize="(%(page_size_x)s,%(page_size_y)s)"
             showBoundary="%(include_border)s"                          
             author="Desoft SA" allowSplitting="20"> 
             <pageTemplate id="template_page"> 
                 <frame id="first_frame" x1="%(frame_x)s" y1="%(frame_y)s" width="%(frame_x_real)s" height="%(frame_height)s"/>
    """ + with_corporate_header + """        
             </pageTemplate>
           </template>
            %(style)s
        <story>
        <!-- ==================================================================
                                 MODO LIST
              mode_report = 1 ==> Datos primarios sin agrupamientos
              mode_report = 2 ==> Agrupados sin datos primarios
              mode_report = 3 ==> Agrupados con datos primarios
             ====================================================================== -->
                
        <xsl:variable name="mode_report">
          <xsl:value-of select="%(mode_list)s"/>
        </xsl:variable> 
        <para  style="titleReport">%(titulo)s</para>
        <spacer length="15"/>
        <pto>
           <xsl:choose>
                <xsl:when test="$header_span=0">
                       <xsl:call-template name="head_column"/> """     + with_pto_header + """
                </xsl:when>                
                <xsl:when test="$header_span=1">
                       <xsl:call-template name="head_column_span"/>""" + with_pto_header + """             
                </xsl:when>     
          </xsl:choose>
         <spacer length="2"/>         
         <xsl:choose>
                <xsl:when test="$mode_report=1">
                    <xsl:call-template name="primary_data"></xsl:call-template>           
                   </xsl:when> 
                <xsl:when test="$mode_report=2">
                    <xsl:call-template name="grouping_no_detail"></xsl:call-template>           
                </xsl:when>     
                <xsl:when test="$mode_report=3">
                    <xsl:call-template name="grouping_detail"></xsl:call-template>           
                   </xsl:when> 
          </xsl:choose>
      </pto>          
    </story>
    </document>
</xsl:template>

<!-- ==================================================================
   PLANTILLA nueva AGRUPADOS SIN DATOS PRIMARIOS MODE LIST = 2
 ====================================================================== --> 
<xsl:template name="grouping_no_detail">
    <blockTable style="tablePageDetails" %(col_withs_str)s >
        <xsl:call-template name="breaks_grouping_no_detail"></xsl:call-template>                    
    </blockTable>            
    %(xls_sumarize_fields)s
</xsl:template>


<!-- ==================================================================
   PLANTILLA DE ENCABEZADO 
 ====================================================================== -->
<xsl:template name="head_column">
    <blockTable  style="tablePageHeader" %(col_withs_str)s >
         <tr>
              %(header_columns)s
         </tr>        
         </blockTable>   
   </xsl:template>
   
<!-- ==================================================================
   PLANTILLA DE ENCABEZADO 
 ====================================================================== -->
<xsl:template name="head_column_span">
    <blockTable  style="tablePageHeader" %(col_withs_str)s >
          %(header_columns_span)s
    </blockTable>   
 </xsl:template>
 <!-- ==================================================================
   PLANTILLA PARA CONTADOR TOTAL 
 ====================================================================== -->
<xsl:template name="records_muenchian">
       <xsl:for-each select="model[generate-id() = generate-id(key('key1', concat(generate-id(model),  %(key_compount)s))[1]) ]">   
            <xsl:if test="position()=last()">
                   <xsl:value-of select="position()"/>
            </xsl:if>
       </xsl:for-each>
   </xsl:template>
 <!-- ==================================================================
   PLANTILLA PARA MINIMO 
 ====================================================================== -->
    <xsl:template name="minimun">
        <xsl:param name="pSequence"/>
        <xsl:for-each select="$pSequence">
            <xsl:sort select="." data-type="number" order="ascending"/>
            <xsl:if test="position()=1">
                <xsl:value-of select="format-number(., '#.00')"/>
            </xsl:if>
        </xsl:for-each>
    </xsl:template>
 <!-- ==================================================================
   PLANTILLA PARA MAXIMO 
 ====================================================================== -->
    <xsl:template name="maximun">
        <xsl:param name="pSequence"/>
        <xsl:for-each select="$pSequence">
            <xsl:sort select="." data-type="number" order="descending"/>
            <xsl:if test="position()=1">
                <xsl:value-of select="format-number(., '#.00')"/>
            </xsl:if>
        </xsl:for-each>
    </xsl:template>
<!-- ==================================================================
   PLANTILLA PARA DATOS PRIMARIOS MODE LIST = 1 
 ====================================================================== -->
    <xsl:template name="primary_data"> 
         <blockTable style="tablePageDetails" %(col_withs_str)s >
               %(template_breaks_primary_data)s                    
        </blockTable>        
        %(xls_sumarize_fields)s
    </xsl:template>  
 <!-- ==================================================================
   PLANTILLA PARA AGRUPAMIENTOS CON DETALLES
 ====================================================================== -->
  <xsl:template name="grouping_detail">
 <blockTable style="tablePageDetails" %(col_withs_str)s >
         <xsl:for-each select="model[generate-id() = generate-id(key('key1', concat(generate-id(model),  %(key_compount)s))[1]) ]">
         <xsl:sort/>   
         <xsl:variable name="vkeyGroup" select="key('key1', concat(generate-id(model),  %(key_compount)s))"/>
         <xsl:call-template name="detailswithparam">             
                <xsl:with-param name="llave" select="$vkeyGroup"/>                
         </xsl:call-template>         
         <tr>
             %(xls_group_if_details)s
         </tr>        
        </xsl:for-each>        
        </blockTable>
        %(xls_sumarize_fields)s
</xsl:template>
 <!-- ==================================================================
   PLANTILLA PARA FILTRAR POR LLAVES
 ====================================================================== -->
<xsl:template name="detailswithparam">                          
    <xsl:param name="llave"/>
    <xsl:for-each select="$llave">            
           <tr>
           %(xls_fields_mode_1)s
           </tr>
    </xsl:for-each>
</xsl:template>
 <!-- ==================================================================
   PLANTILLA PARA CONTAR DETALLES
 ====================================================================== -->
<xsl:template name="records_count">
       <xsl:for-each select="model">   
            <xsl:if test="position()=last()">
                   <xsl:value-of select="position()"/>
            </xsl:if>
       </xsl:for-each>
</xsl:template>
%(template_header)s
<!-- ==================================================================
   PLANTILLA PARA CAMPOS SELECCTION
 ====================================================================== -->
 %(template_selection)s

<!-- ==================================================================
   PLANTILLA PARA CAMPOS FECHAS
 ====================================================================== -->
 <xsl:template name="formato_fecha">                          

   <xsl:param name="valor"/>
   <xsl:param name="formato"/>
       <xsl:choose>    
           <xsl:when test="string-length($valor)=0"><xsl:value-of select="$valor"></xsl:value-of></xsl:when>
           <xsl:when test="string-length($valor) &gt; 0">
               <xsl:choose>    
                <xsl:when test="$formato=1"><xsl:value-of select="concat(substring($valor,1,3),'-',substring($valor,6,2),'-',substring($valor,9,2))"></xsl:value-of></xsl:when>
                <xsl:when test="$formato=2"><xsl:value-of select="concat(substring($valor,1,4),'/',substring($valor,6,2),'/',substring($valor,9,2))"></xsl:value-of></xsl:when>
                <xsl:when test="$formato=3"><xsl:value-of select="concat(substring($valor,9,2),'-',substring($valor,6,2),'-',substring($valor,1,4))"></xsl:value-of></xsl:when>
                <xsl:when test="$formato=4"><xsl:value-of select="concat(substring($valor,9,2),'/',substring($valor,6,2),'/',substring($valor,1,4))"></xsl:value-of></xsl:when>
                <xsl:when test="$formato=5"><xsl:value-of select="concat(substring($valor,6,2),'-',substring($valor,9,2),'-',substring($valor,1,4))"></xsl:value-of></xsl:when>
                <xsl:when test="$formato=6"><xsl:value-of select="concat(substring($valor,6,2),'/',substring($valor,9,2),'/',substring($valor,1,4))"></xsl:value-of></xsl:when>
                <xsl:when test="$formato=11"><xsl:value-of select="concat(substring($valor,3,2),'-',substring($valor,6,2),'-',substring($valor,9,2))"></xsl:value-of></xsl:when>
                <xsl:when test="$formato=21"><xsl:value-of select="concat(substring($valor,3,2),'/',substring($valor,6,2),'/',substring($valor,9,2))"></xsl:value-of></xsl:when>
                <xsl:when test="$formato=31"><xsl:value-of select="concat(substring($valor,9,2),'-',substring($valor,6,2),'-',substring($valor,3,2))"></xsl:value-of></xsl:when>
                <xsl:when test="$formato=41"><xsl:value-of select="concat(substring($valor,9,2),'/',substring($valor,6,2),'/',substring($valor,3,2))"></xsl:value-of></xsl:when>
                <xsl:when test="$formato=51"><xsl:value-of select="concat(substring($valor,6,2),'-',substring($valor,9,2),'-',substring($valor,3,2))"></xsl:value-of></xsl:when>
                <xsl:when test="$formato=61"><xsl:value-of select="concat(substring($valor,6,2),'/',substring($valor,9,2),'/',substring($valor,3,2))"></xsl:value-of></xsl:when>
                <xsl:otherwise><xsl:value-of select="concat(substring($valor,9,2),'/',substring($valor,6,2),'/',substring($valor,3,2))"></xsl:value-of></xsl:otherwise>
             </xsl:choose>
           </xsl:when> 
       </xsl:choose>
 </xsl:template>
<!-- ==================================================================
   PLANTILLA PARA RESUMIR
 ====================================================================== -->
<xsl:template name="totalresumen">
   %(xls_sumarize_fields)s
</xsl:template> """ + template_breaks_primary_data + template_header_breaks  + template_details_breaks + template_group_breaks_nodetail + """ 
    </xsl:stylesheet> """ 
    
    if titulo==False:
       titulo=''
    
    dict ={'mode_break':cant_break,
           'span_header': span_header,
           'key_compount': key_compount,
           'page_size_x': page_size_x,
           'page_size_y': page_size_y,
          'include_border':include_border,
          'frame_x':frame_x,
          'frame_y':frame_y,
          'frame_x_real': frame_width + frame_x/3,
         'frame_height': frame_height,
         'style':style,
         'mode_list':mode_list,
         'titulo':titulo,
         'col_withs_str':col_withs_str,
         'xls_data_fields':xls_data_fields,
         'xls_sumarize_fields':xls_sumarize_fields,
         'header_columns': header_colum,
         'header_columns_span':header_colum_span,
         'template_breaks_primary_data':'<xsl:call-template name="breaks_primary_data"></xsl:call-template>',           
         'xls_group_if_details':xls_group_if_details,
         'xls_fields_mode_1': report_generate_fields_xsl_general(field_ids,'1'),
         'template_header': template_header,
         'template_selection': template_selection }

    
    result =  xsl % dict  
    return result

def report_generate_it(obj, cr, uid, ids, context=None):
            
    report_obj = obj.browse(cr, uid, ids[0], context)

    model_data_related = report_obj.pool.get('ir.model.data') 
    search_result = model_data_related.search(cr, uid, ['&', ('model', '=', 'ir.model'), ('res_id', '=', report_obj.model_ids[0])])
    search_result = model_data_related.browse(cr, uid, search_result[0], context=None)
        
    col_withs_str="""colWidths=\"%s\"""" % _get_col_width(report_obj,cr,uid,context) 
    
    style=report_obj.report_style_id.rml_style_sheet
    rml=report_generate_xsl(cr,uid,len(report_obj.field_ids),style,report_obj.report_title,report_obj.field_ids,report_obj,col_withs_str) 
    
    result = {}
    if len(report_obj.model_ids) < 1 or len(report_obj.field_ids) < 1:
        return result
    result[report_obj.id] = rml
    return result 

def report_simple_list_single_model(obj, cr, uid, ids, context=None):
    return report_generate_it(obj, cr, uid, ids, context)
