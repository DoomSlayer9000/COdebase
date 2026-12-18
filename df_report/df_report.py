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

import df_report_utils
import addons
import os
import openerp.tools as tools
from openerp.tools.safe_eval import safe_eval as eval
from lxml import etree
import io
import random
from tools.translate import _


UID_ROOT = 1

class df_report(osv.osv):

    _name = "df.report"
    _description = "Report"
    model_set_id = False

    def _path_get(self, cr, uid, models, filter_ids=[],context=None):
        """
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param models: List of object.
        """
        if not context:                              # desde aqui
            context={}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid)
        context.update({'lang': user.context_lang})  # hasta aqui por NC 5429
        self.model_set_id = False
        model_dict = {}
        from_list = []
        where_list = []
        filter_list = []
        for model in models:
            model_dict[model.model] = self.pool.get(model.model)._table

        model_list = model_dict.keys()
        reference_model_dict = {}
        for model in model_dict:
            from_list.append(model_dict.get(model))
            rest_list = model_dict.keys()
            rest_list.remove(model)
            model_pool = self.pool.get(model)
            fields_get = model_pool.fields_get(cr, uid)
            model_columns = {}

            def _get_inherit_fields(obj):
                pool_model = self.pool.get(obj)
                #Adding the columns of the model itself
                model_columns.update(pool_model._columns)
                #Adding the columns of its _inherits
                for record in pool_model._inherits.keys():
                    _get_inherit_fields(record)

            _get_inherit_fields(model)

            fields_filter = dict(filter(lambda x:x[1].get('relation', False)
                                        and x[1].get('relation') in rest_list
                                        and ( (x[1].get('type') == 'many2one') or (x[1].get('type') == 'many2many')) 
                                        and not (isinstance(model_columns[x[0]], fields.function) or isinstance(model_columns[x[0]], fields.related)), fields_get.items()))
            
            
            
            if fields_filter:
                model in model_list and model_list.remove(model)
            model_count = reference_model_dict.get(model, False)
            if model_count:
                reference_model_dict[model] = model_count + 1
            else:
                reference_model_dict[model] = 1
            for k, v in fields_filter.items():
                v.get('relation') in model_list and model_list.remove(v.get('relation'))
                relation_count = reference_model_dict.get(v.get('relation'), False)
                if relation_count:
                    reference_model_dict[v.get('relation')] = relation_count + 1
                else:
                    reference_model_dict[v.get('relation')] = 1
                if k in self.pool.get(model)._columns:
                    str_where = model_dict.get(model) + "." + k + "=" + model_dict.get(v.get('relation')) + '.id'
                    where_list.append(str_where)

        if reference_model_dict:
            self.model_set_id = model_dict.get(reference_model_dict.keys()[reference_model_dict.values().index(min(reference_model_dict.values()))])
        if model_list and not len(model_dict.keys()) == 1:
            raise osv.except_osv(_('No Related Models!!'), _('These is/are model(s) (%s) in selection which is/are not related to any other model') % ','.join(model_list))
        
        if filter_ids and where_list <> []:
            filter_list.append(' and ')
            filter_list.append(' ')

        for filter_id in filter_ids:
            filter_list.append(filter_id.expression)
            filter_list.append(' ')
            filter_list.append(filter_id.condition)

        if len(from_list) == 1 and filter_ids:
            from_list.append(' ')
            ret_str = "\n where \n".join(from_list)
        else:
            ret_str = ",\n".join(from_list)

        if where_list:
            where_list = list(set(where_list))
            ret_str += "\n where \n" + " and\n".join(where_list)
            ret_str = ret_str.strip()
        if filter_list:
            ret_str += "\n".join(filter_list)
            if ret_str.endswith('and'):
                ret_str = ret_str[0:len(ret_str) - 3]
            if ret_str.endswith('or'):
                ret_str = ret_str[0:len(ret_str) - 2]
            ret_str = ret_str.strip()
        
        return ret_str % {'uid': uid}
    
    def _id_get(self, cr, uid, id, context):
        """
        Get Model id
        """
        return self.model_set_id and 'min(' + self.model_set_id + '.id)'
    
    def _sql_query_get(self, cr, uid, ids, prop, unknow_none, context=None, where_plus=[], limit=None, offset=None):
        """
        Get sql query which return on sql_query field.
        @return: Dictionary of sql query.
        """
        result = {}
        for obj in self.browse(cr, uid, ids, context=context):
            fields = []
            groupby = []
            i = 0
            for f in obj.field_ids:
                # Allowing to use count(*)
                if not f.field_id.model and f.group_method == 'count':
                    fields.insert(0, ('count(*) as column_count'))
                    continue
                t = self.pool.get(f.field_id.model_id.model)._table
                if f.group_method == 'group':
                    fields.append('\t' + t + '.' + f.field_id.name + ' as field' + str(i))
                    groupby.append(t + '.' + f.field_id.name)
                else:
                    fields.append('\t' + f.group_method + '(' + t + '.' + f.field_id.name + ')' + ' as field' + str(i))

                i += 1
            models = self._path_get(cr, uid, obj.model_ids, [])        
            check = self._id_get(cr, uid, ids[0], context)
            if check <> False:
                fields.insert(0, (check + ' as id'))

            if models:
                result[obj.id] = """select
    %s
    from
    %s
                """ % (',\n'.join(fields), models)
                if groupby:
                    result[obj.id] += "group by\n\t" + ', '.join(groupby)
                if where_plus:
                    result[obj.id] += "\nhaving \n\t" + "\n\t and ".join(where_plus)
                if limit:
                    result[obj.id] += " limit " + str(limit)
                if offset:
                    result[obj.id] += " offset " + str(offset)
            else:
                result[obj.id] = False                
        return result   
    
    def _rml_get(self, cr, uid, ids, field_name, arg, context=None):
        return df_report_utils.report_simple_list_single_model(self, cr, uid, ids, context)  
    
    def on_change_models(self, cr, uid, ids, model_ids, field_ids, main_model_id, context=None):
    
        main_model_value= main_model_id # by nelson
               
        model_field_ids = []        
        report_model_ids = model_ids[0][2] # para el caso many2many
        
        # BY Nelson - SET default value to main model id
        if report_model_ids == [] :
           main_model_value = False
        else:
           if isinstance(main_model_id, bool) and (not main_model_id)  :
              main_model_value = report_model_ids[0]
           else:   
              if not ( main_model_id in report_model_ids ) :
                 main_model_value = report_model_ids[0]
        
        # End Nelson
           
        if ids.__len__() == 0:
            if field_ids.__len__() == 0:
                     result = {'main_model_id': main_model_value}       
                     return {'value': result }
                           #return{}
                 
            for fieldL in field_ids:                     
                model_field_ids.append(fieldL[2].get('field_id'))
             
            instance = self.pool.get('ir.model.fields')    
            fields = instance.browse(cr, uid, model_field_ids, context) 
            
            for field in fields:
                if field.model_id.id not in report_model_ids:
                    for fieldL in field_ids:                   
                        if fieldL[2].get('field_id') == field.id:
                            field_ids.remove(fieldL)   
        else:
            rpt_field_ids = []
            rpt_fields = [] 
            
            for field in field_ids:                     
                if isinstance(field[2], dict):               
                    model_field_ids.append(fieldL[2].get('field_id'))
                else:                    
                    rpt_field_ids.append(field[1])
            
            obj = self.pool.get('df.report.fields')
            for report_field in obj.browse(cr, uid, rpt_field_ids, context): 
                if report_field.field_id.model_id.id not in report_model_ids:
                    for field in field_ids:                     
                        if not isinstance(field[2], dict):     
                            if field[1] == report_field.id:
                               field[0] = 2 

            obj = self.pool.get('ir.model.fields')
            for model_field in obj.browse(cr, uid, model_field_ids, context): 
                if model_field.model_id.id not in report_model_ids:
                    for field in field_ids:
                        if isinstance(field[2], dict):                        
                            if field[2].get('field_id') == model_field.id:
                                field_ids.remove(field)
                            
        #result = {'field_ids': field_ids, }       
        #return {'value': result }
        
        result = {'field_ids': field_ids, 'main_model_id': main_model_value}       
        return {'value': result }
        
    
    def _default_style(self, cr, uid, context=None):
        ids = self.pool.get('df.report.style').search(cr, uid, [], None, None, 'id', context)
        if len(ids) == 0:
            return None
        else:
            return ids[0]
        
    def _validate_report_name(self,cr,uid,ids,context=None):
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
        'name': fields.char('Report Name', size=100, required=True , help="Name Report"),
        'type': fields.selection([('list', 'Rows And Columns Report')], 'Report Type', required=True),
        'is_active': fields.boolean('Active', help="If the active field is set to False, it will allow you to hide the report without removing it." ),
        'report_title': fields.char('Report Title', size=200, help="The title to show in the top of the report."),
        'action_label': fields.char('Link Description', size=100, help="The label to describe the action that launch the report." , required=True),      
        'output_format': fields.selection([('pdf', 'Portable Document Format (PDF)')], 'Output format', required=True),
        'model_ids': fields.many2many('ir.model', 'df_report_model_rel', 'report_id', 'model_id', 'Reported Objects'),
        'field_ids': fields.one2many('df.report.fields', 'report_id', 'Fields to Display'),
        'sql_query': fields.function(_sql_query_get, method=True, type="text", string='SQL Query', store=True),
        'rml_generated': fields.function(_rml_get, method=True, type="text", string='RML', store=True),
        'generation_mode': fields.selection([('Template with objects', 'Rows And Columns Report'), ('Template with data', 'Template with data')], 'Generation Mode'),
        'report_style_id': fields.many2one('df.report.style', 'Report Style',ondelete='restrict',required=True),
        'paper_format': fields.selection([('a4', 'A4'), ('us_letter', 'US Letter')], "Paper Format",required=True),
        'paper_orientation': fields.selection([('portrait', 'Portrait'), ('landscape', 'Landscape')], "Paper Orientation",required=True),
        'include_header': fields.boolean('Include corporative header', help="This field allow you to include the corporative header and footer to your report."),
        'repeat_header': fields.boolean('Repeat report header', help="This field allow you to repeat the report header in each page."),
        'auto_load': fields.boolean('Auto Loadble Report', help="If is set, the report will be available when the App get installed."),
        'action_id': fields.integer('Id'),
        'use_columns_width': fields.boolean('Use columns widths', help="Allow to customize columns widths"),
        'mode_list': fields.selection([('1', 'Only primary data'), 
                                       ('2', 'Only grouped')], 'Mode List',required=True),

        'top_margin':fields.float('Top Margin'),
        'left_margin':fields.float('Left Margin'),
        'bottom_margin':fields.float('Bottom Margin'),
        'right_margin':fields.float('Right Margin'),
        'include_border_frame':fields.boolean('Include border frame', help="This field allow shows a black border around any frames on the page"),
        'main_model_id': fields.many2one('ir.model', 'Main model',ondelete='restrict',required=True,help="Modelo principal a partir del cual se comenzará la evaluación para conformar el informe"),
        'break_nivel': fields.selection([('0', 'Not breaks '), 
                                         ('1', 'Breaks for field 1'       ),
                                         ('2', 'Breaks for field 1 and 2'),
                                         ('3', 'Breaks for field 1, 2 and 3')
                                          ], 
                                         'Breaks',required=True),
        'columns_width_mode': fields.selection([('0','Automatic. Column width according to type of field'),
                                                ('1','Automatic. The same width for all columns'),
                                                ('2','By user')
                                               ],'Column width specification',required=True),
        'columns_width_str': fields.char('Columns width', size=150, help="Column width separated by comma. Example: for three columns it would be 60,64,62"),                
                
                        
    }
    
    
    
    def _check_models(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        reports = self.browse(cr, uid, ids, context=context)
        for report in reports:
            if not report.model_ids:
                return False
        return True
    
    def _check_fields(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        reports = self.browse(cr, uid, ids, context=context)
        for report in reports:
            if not report.field_ids:
                return False
        return True
    
    def _check_break_vs_fields(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        reports = self.browse(cr, uid, ids, context=context)
        for report in reports:
           cant_break  = int(report.break_nivel)
           cant_fields = len(report.field_ids)  
        
           if cant_break > cant_fields:
              return False
        
        return True
    
    
    
    _constraints = [
        (_check_models, 'Error! \nYou can not save the report without define a model! ', ['model_ids']),
        (_check_fields, 'Error! \nYou can not save the report without selecting at least one field! ', ['field_ids']),
        (_validate_report_name, 'Error! \nYou can not save the report with invalid characters!', ['name']),
        (_check_break_vs_fields, 'Error! \nCant fields < cant grouped fields for show!', ['name']),
    ]
    _sql_constraints = [('name' , 'unique(name)','You can not save the report with the same name')]
        
    _defaults = {
        'type': 'list',
        'action_label': 'Imprimir',
        'output_format': 'pdf',
        'paper_format': 'a4',
        'paper_orientation': 'portrait',
        'include_header': False,
        'is_active': True,
        'report_style_id': _default_style,
        'top_margin':2,
        'left_margin':2,
        'bottom_margin':2,
        'right_margin':2,
        'include_border_frame': False,
        'mode_list':'2',
        'repeat_header':True,
        'break_nivel':'0',
        'columns_width_mode':'0', 
    }
    
    
    #def on_change_tree(self, cr, uid, ids, field_ids, context=None):
    #    
    #    return True
    
    #def on_change_mode_list(self, cr, uid, ids, mode_list, context=None):
        
    #    result = {'mode_list': mode_list}
    #    return {'value': result }
 

#    
#    def on_change_mode_list(self, cr, uid, ids, mode_list,field_ids, context=None):
#        
#        fieldsN = []
#        field_idsT = []
#        
#        for fieldL in field_ids:    
#            field_idsT.append(fieldL[1])
#        
#        report_field_obj = []
#        report_field_osv = self.pool.get('df.report.fields')  
#        report_field_obj = report_field_osv.browse(cr, uid, field_idsT, context) 
#        
#        dicc = {}  
#        if mode_list == '1' :
#           dicc = {'group_method':[('none', _('None'),True)]}
#        else:
#           dicc = {'group_method':[('group', _('Grouped'),True),('sum'  , _('Sum')),('min',_('Minimum')),
#                   ('count', _('Count')),('max',_('Maximum')),('avg',_('Average'))]}
#                     
#        for fieldL in report_field_obj:            
#            dict= {}
#            dict['column_header']= fieldL.column_header
#            dict['column_width']= fieldL.column_width
#            dict['summary_method']= fieldL.summary_method
#            dict.update(dicc)
#            fieldsN.append([1,fieldL.id,dict])              
#        
#        return {'value':{'field_ids':fieldsN}}
#        
    def get_module_name(self,cr,uid,obj, context=None):
        model_data_related = self.pool.get('ir.model.data') 
        search_result = model_data_related.search(cr, uid, ['&', ('model', '=', 'ir.model'), ('res_id', '=', obj.model_ids[0])])
        search_result = model_data_related.browse(cr, uid, search_result[0], context=context)
        return search_result.module
    
    def create_xsl_xml_files(self,cr, uid, report_name,obj, context=None):
        cant=len(obj.field_ids)
        lista_campos=obj.field_ids
        style=obj.report_style_id.rml_style_sheet
        titulo=obj.report_title
        module_name=self.get_module_name(cr, uid, obj, context)    
                           
        if not os.path.exists(addons.get_module_path(module_name) + "/report/") :
            os.mkdir(addons.get_module_path(module_name) + "/report/")
           
        path_xsl=addons.get_module_path(module_name) + "/report/" + report_name + ".xsl"    
        report_xsl = open(path_xsl, "wb")
        
        col_withs_str="""colWidths=\"%s\"""" % df_report_utils._get_col_width(obj,cr,uid,context)        
        report_xsl.write(df_report_utils.report_generate_xsl(cr,uid,cant,style,titulo,lista_campos,obj,col_withs_str))
        report_xsl.close()
            
        path_xml=addons.get_module_path(module_name) + "/report/" + report_name + ".xml" 
        report_xml = open(path_xml, "wb")
        
        #report_xml.write(df_report_utils.report_generate_xml(obj, cr, uid, [], context))                 obj.main_model_id.model 
        report_xml.write(df_report_utils.report_generate_xml(obj, cr, uid, obj.field_ids, obj.model_ids,  obj.main_model_id,context))
        
        report_xml.close()
    
    def get_relative_path_xsl_xml(self,cr, uid, report_name,obj, context=None):
        name=self.get_module_name(cr, uid, obj, context)
        relative_path_xsl = name + "/report/" + report_name + ".xsl"
        relative_path_xml = name + "/report/" + report_name + ".xml"
        return relative_path_xsl,relative_path_xml
    
    def create_report_designer_init_load(self,path,report_dic):
        if not os.path.exists(path+'\\report_designer_init_load.xml') :
            openerp = etree.Element('openerp')
            #Create a child element
            data = etree.Element('data')
            report = etree.Element('report')

            #This is how you set an attribute on an element
            report.attrib['name']   = report_dic.get('name','default')           
            report.attrib['id']     = report_dic.get('id','default')
            report.attrib['xml']    = report_dic.get('xml','default')
            report.attrib['xsl']    = report_dic.get('xsl','default')
            report.attrib['string'] = report_dic.get('string','default')           
            report.attrib['multi']  = report_dic.get('multi','False')
            report.attrib['model']  = report_dic.get('model','default')
    
            data.append(report)
            openerp.append(data)
            file = open(path+'\\report_designer_init_load.xml', 'wb')
            etree.ElementTree(openerp).write(file,encoding="utf-8", xml_declaration=True,pretty_print=True)
          
            file.close()         
    
        else:
           
            parser = etree.XMLParser(remove_blank_text=True)
            tree = etree.parse(path+'\\report_designer_init_load.xml', parser)           
            rootElement = tree.getroot()          
            data = rootElement.find("data")
            single_report = data.find("report")    
            report = etree.Element('report')

           
            report.attrib['name']   = report_dic.get('name','default')
            report.attrib['auto']   = report_dic.get('auto','True')
            report.attrib['id']     = report_dic.get('id','default')
            report.attrib['xml']    = report_dic.get('xml','default')
            report.attrib['xsl']    = report_dic.get('xsl','default')
            report.attrib['string'] = report_dic.get('string','default')            
            report.attrib['multi']  = report_dic.get('multi','False')
            report.attrib['model']  = report_dic.get('model','default')
          
            data.append(report)            
            file = open(path+'\\report_designer_init_load.xml', 'w')               
            etree.ElementTree(rootElement).write(file,encoding='utf-8',xml_declaration=True,pretty_print=True)            
            file.close()
    
    def create_init_load(self,cr,uid,context,obj):
        module_name=self.get_module_name(cr, uid, obj, context)
        module_path=addons.get_module_path(module_name)
        path=module_path+"\\__openerp__.py"
        info={}
        f = tools.file_open(path)
        try:
            info.update(eval(f.read()))
        finally:
                f.close()
        
        report_dic={'name':obj.name,                       
                        'id':"id_"+str(random.random()).replace(".","_"),
                        'xml':module_name+"/report/"+obj.name+".xml",
                        'xsl':module_name+"/report/"+obj.name+".xsl",
                        'string':obj.report_title,                        
                        'multi':'1',
                        'model':obj.model_ids[0].model
                        }
        self.create_report_designer_init_load(module_path,report_dic)
        
                
        if "report_designer_init_load.xml" not in info["update_xml"]:
            update_list=info["update_xml"]
            update_list.append("report_designer_init_load.xml")
            info["update_xml"]=update_list
            
            with open(path,'w') as handle:
                handle.write(str(info))
                    
        return path
    
    #  
    #  
    # 
    
        
    def create(self, cr, uid, vals, context=None): 
        uid=UID_ROOT       
        result = super(df_report, self).create(cr, uid, vals, context)
        obj = self.browse(cr, uid, result, context)
        
        # Probando la funcionalidad de Reporte Auto cargable
        if obj.auto_load:
            self.create_init_load(cr,uid,context,obj)
            
        #Probando copiar logo   
        module_name=self.get_module_name(cr, uid, obj, context)     
        df_report_utils.copy_report_logo(cr,uid,self.pool.get('res.company'),module_name,context)
        
        relative_path_xsl, relative_path_xml=self.get_relative_path_xsl_xml(cr,uid,vals['name'],obj,context)
        self.create_xsl_xml_files(cr,uid,vals['name'],obj,context)
                  
        main_model = obj.main_model_id.model
                         
        if obj.is_active and obj.model_ids:            
            report_data = {'name': obj.action_label,
                           'type': "ir.actions.report.xml",
                           'model': main_model,
                           'report_name': obj.name,                        
                           'header': obj.include_header,
                           'report_type': obj.output_format,
                           'report_xml':relative_path_xml,
                           'report_xsl':relative_path_xsl
                           }
            
            report = self.pool.get('ir.actions.report.xml')
            report_id = report.create(cr, uid, report_data, context)
            
            action_data = {'name': obj.name,
                           'key': 'action',
                           'model': main_model,
                           'value': 'ir.actions.report.xml,%s' % (report_id),
                           'key2': "client_print_multi"
                           } 
                 
            action_id = self.pool.get('ir.values').create(cr, uid, action_data, context)
            
            report.register_all(cr)
            cr.execute('update df_report set action_id=%s where id = %s', (action_id, obj.id))
            
        return result
            
    def write(self, cr, uid, ids, vals, context=None):
        uid=UID_ROOT
        result = super(df_report, self).write(cr, uid, ids, vals, context)
        obj = self.browse(cr, uid, ids[0], context)       
        relative_path_xsl, relative_path_xml=self.get_relative_path_xsl_xml(cr,uid,obj.name,obj,context)
        self.create_xsl_xml_files(cr,uid,obj.name,obj,context)
        
        main_model = obj.main_model_id.model        
        
        if obj.is_active: 
            if obj.action_id and obj.model_ids:
                action_data = {'name': obj.name,
                               'model': main_model
                               }                
               
                ir_value = self.pool.get('ir.values')
                action = ir_value.browse(cr, uid, obj.action_id, context)
                report_xml_id = int(action.value.split(',')[1])
                ir_value.write(cr, uid, obj.action_id, action_data, context)
                
                report_data = {'name': obj.action_label,
                               'model': main_model,
                               'report_name': obj.name,                       
                               'header': obj.include_header,
                               'report_type': obj.output_format,
                               'report_xml':relative_path_xml,
                               'report_xsl':relative_path_xsl
                               }
            
                #self.pool.get('ir.actions.report.xml').write(cr, uid, report_xml_id, report_data, context)
                # BY NELSON
                # UPDATE IN PARENT TABLE COLUM NAME 
                
                report = self.pool.get('ir.actions.report.xml')
                report_id = report.write(cr, uid, report_xml_id, report_data, context)
                
                report_action = {'name': obj.action_label}
                
                report = self.pool.get('ir.actions.actions')
                report_id = report.write(cr, uid, report_xml_id, report_action, context)
               
                
            else:
                report_data = {'name': obj.action_label,
                               'type': "ir.actions.report.xml",
                               'model': main_model,
                               'report_name': obj.name,
                               'report_rml_content_data': obj.rml_generated,
                               'header': obj.include_header,
                               'report_type': obj.output_format
                               }
            
                report = self.pool.get('ir.actions.report.xml')
                report_id = report.create(cr, uid, report_data, context)
                
                action_data = {'name': obj.name,
                               'key': 'action',
                               'model': main_model,
                               'value': 'ir.actions.report.xml,%s' % (report_id),
                               'key2': "client_print_multi"
                               } 
                     
                action_id = self.pool.get('ir.values').create(cr, uid, action_data, context)
                cr.execute('update df_report set action_id=%s where id = %s', (action_id, obj.id))
        else:
            if obj.action_id:
                action = self.pool.get('ir.values').browse(cr, uid, obj.action_id, context)
                report_xml_id = int(action.value.split(',')[1])                                                
                self.pool.get('ir.actions.report.xml').unlink(cr, uid, report_xml_id, context)
                cr.execute('update df_report set action_id=%s where id = %s', (None, obj.id))
        
        # El servicio se crea con el report + nombre del reporte e incluye
        # el modelo con el cual se hizo la primera vez
        # Este modelo podria ser otro por tanto hay que crear el servicio
        # nuevamente. para ello lo eliminamos para que register all
        # lo realice 
        from report.interface import report_int as report_interface
        report_interface.remove("report." + obj.name ) 
          
        self.pool.get('ir.actions.report.xml').register_all(cr)        
        return result
                        
    def unlink(self, cr, uid, ids, context=None):
        #----------------------------------
        #Find Report Admin module by Nelson
        #----------------------------------
        tmp_pool = self.pool.get('ir.module.module')
        tmp_module = tmp_pool.search(cr, uid,[('name','=','df_report_admin'),('state','=','installed')])
        adm_module = len(tmp_module)>0 
        any_error = False
        name_rpt  = ''

        for report in self.browse(cr, uid, ids, context):
            if report.action_id:
                action = self.pool.get('ir.values').browse(cr, uid, report.action_id, context)
                report_xml_id = int(action.value.split(',')[1])    
                report_pool=self.pool.get('ir.actions.report.xml')
                report_data=report_pool.browse(cr, uid, report_xml_id, context)
                xml_path=report_data.report_xml
                xsl_path=report_data.report_xsl

                #-----------------------------------------------------
                #If report found in notify_report NOT DELETE By Nelson
                #-----------------------------------------------------
                found_notify = False
                if adm_module:
                   cr.execute("select * from df_notify_report_rel where report_id = %d" % ( report_xml_id ,))
                   if not(cr.fetchall() == []):
                      found_notify = True
                      any_error = True
                      name_rpt = name_rpt + report.name[:20] +  '...\n'


                if found_notify == False:

                    if xml_path:               
                       path_xml=addons.get_module_path(xml_path.split('/')[0])+xml_path.replace(xml_path.split('/')[0],"").replace('/','\\')
                       if os.path.isfile(path_xml):
                          os.remove(path_xml)
                    if xsl_path:   
                       path_xsl=addons.get_module_path(xsl_path.split('/')[0])+xsl_path.replace(xsl_path.split('/')[0],"").replace('/','\\')
                       if os.path.isfile(path_xsl):
                          os.remove(path_xsl)

                    report_pool.unlink(cr, UID_ROOT, report_xml_id, context)

        if any_error:
           raise osv.except_osv(_(name_rpt), _("This reports is in use! \n Try to delete first this report from scheduled reports sending in Report Admin Module."))             

        return super(df_report, self).unlink(cr, uid, ids, context)
    
    #Solution NC 5022 (same name file ) By Nelson      
    def copy(self, cr, uid, ids, default=None, context=None):
        report = self.browse(cr, uid, ids, context=context)
        if not default:
           default = {}
           default = default.copy()
           default.update({'name': report['name'] + ' _copia ',
                           'action_label': report['action_label'] + ' _copia '})                 
     
        return super(df_report, self).copy(cr, uid, ids, default, context)
    
df_report()
