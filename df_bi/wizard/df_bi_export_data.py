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
import tools
from tools.translate import _
import time
import zipfile
import StringIO
import base64


class df_bi_schema_data(osv.osv_memory):
    _name = 'df.bi.schema.data'

    _columns = {
                
        'module_file': fields.binary('Data File', filename="module_filename",readonly=True),
        'module_filename': fields.char('Filename', size=64),
        'state':fields.selection([('init','init'),('done','done'),('cancel','cancel')], 'state', readonly=True),
    }
    
    _defaults = {
                 
        'state':'init'
    }
    def _add(self,args,data):
        for d in data:
            if args[2] == d[1][2] and args[4] == d[1][4]:
                return
        data.append(('query', args, {},args[4]))
    
    def _get_objects(self, cr, uid, ids, context=None):
        
        mod = self.pool.get('df.bi.data.record')
        mod.recording_data = []
        schema = self.pool.get('df.bi.schema')
        schema_ids = schema.search(cr,uid,[('id','=',ids)])
        schemas = schema.browse(cr,uid, schema_ids)
        for s in schemas:
            #Database
            args=(cr.dbname,uid,'df.bi.fact.database','copy', s.database_id.id,{}, context)
            self._add(args,mod.recording_data)
            #Schemas
            args=(cr.dbname,uid,'df.bi.schema','copy', s.id,{}, context)
            mod.recording_data.append(('query', args, {}, s.id))
            
            cube = self.pool.get('df.bi.cube')
            cube_ids = cube.search(cr,uid,[('schema_id.id', '=',s.id)])
            cubes = cube.browse(cr,uid, cube_ids)
            for c in cubes:
            
                #Fact table
                args=(cr.dbname,uid,'df.bi.database.tables','copy', c.fact_table.id,{}, context)
                self._add(args,mod.recording_data)
                #Cubes
                args=(cr.dbname,uid,'df.bi.cube','copy', c.id,{}, context)
                mod.recording_data.append(('query', args, {}, c.id))
                
                dimension_usage = self.pool.get('df.bi.dimension.usage')
                dimension_usage_ids = dimension_usage.search(cr,uid,[('cube_id.id', '=',c.id)])
                dimension_usages = dimension_usage.browse(cr,uid, dimension_usage_ids)
                for d_u in dimension_usages:
                    d = d_u.dimension
                    #Database table
                    args=(cr.dbname,uid,'df.bi.database.tables','copy', d.table.id,{}, context)
                    self._add(args,mod.recording_data)
                    #Database column
                    args=(cr.dbname,uid,'df.bi.database.columns','copy', d.primary_key.id,{}, context)
                    self._add(args,mod.recording_data)
                    #Database columns
                    args=(cr.dbname,uid,'df.bi.database.columns','copy', d_u.foreign_key.id,{}, context)
                    self._add(args,mod.recording_data)
                    #Dimension
                    args=(cr.dbname,uid,'df.bi.dimension','copy', d.id,{}, context)
                    mod.recording_data.append(('query', args, {},d.id))
                    #Dimension usage
                    args=(cr.dbname,uid,'df.bi.dimension.usage','copy', d_u.id,{}, context)
                    mod.recording_data.append(('query', args, {},d_u.id))
                    
                    hierarchy = self.pool.get('df.bi.hierarchy')
                    hierarchy_ids = hierarchy.search(cr,uid,[('dimension_id.id', '=',d.id)])
                    hierarchys = hierarchy.browse(cr,uid, hierarchy_ids)
                    
                    for h in hierarchys:
                        #Hierarchy
                        args=(cr.dbname,uid,'df.bi.hierarchy','copy', h.id,{}, context)
                        mod.recording_data.append(('query', args, {},h.id))
                        
                        level = self.pool.get('df.bi.level')
                        level_ids = level.search(cr,uid,[('hierarchy_id.id', '=',h.id)])
                        levels = level.browse(cr,uid, level_ids)
                
                        for l in levels:
                            #Level
                            args=(cr.dbname,uid,'df.bi.level','copy', l.id,{}, context)
                            mod.recording_data.append(('query', args, {},l.id))
                            for a in l.attribute:
                                #Database columns
                                args=(cr.dbname,uid,'df.bi.database.columns','copy', a.columns.id,{}, context)
                                self._add(args,mod.recording_data)
                                #Attribute
                                args=(cr.dbname,uid,'df.bi.attribute','copy', a.id,{}, context)
                                mod.recording_data.append(('query', args, {},a.id))

                measure = self.pool.get('df.bi.measure')
                measure_ids = measure.search(cr,uid,[('cube_id.id', '=',c.id)])
                measures = measure.browse(cr,uid, measure_ids)
                for m in measures:
                    #Database columns
                    args=(cr.dbname,uid,'df.bi.database.columns','copy', m.value_column.id,{}, context)
                    self._add(args,mod.recording_data)
                    #Measures
                    args=(cr.dbname,uid,'df.bi.measure','copy', m.id,{}, context)
                    mod.recording_data.append(('query', args, {},m.id))
        
   
    def record_objects(self, cr, uid, ids, context=None):
        
        context={'default_state':'cancel'}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang']= user.context_lang
        
        self._get_objects(cr, uid, ids, context)
        mod = self.pool.get('df.bi.data.record')
        res = {
              
            'res_model' : 'df.bi.schema.data',
            'res_id': None,
            'views' : [[False, 'form']],
            'type' : 'ir.actions.act_window',
            'flags' : {
                'search_view': False,
                'sidebar' : False,
                'views_switcher' : False,
                'action_buttons' : False,
                'pager': False,
                'display_title' : False,
            },
            'target': 'new',
            'context': context
            
        }
        if len(mod.recording_data):
            res_xml = mod.generate_xml(cr, uid)
            s = StringIO.StringIO()
            zip = zipfile.ZipFile(s, 'w')
            info = zipfile.ZipInfo('data.xml')
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 2175008768
            if not res_xml:
                res_xml = ''
            zip.writestr(info, res_xml)
            zip.close()
            context.update({'default_module_file': base64.encodestring(s.getvalue()),
                                  'default_module_filename': 'schema%s.data' % time.strftime('%Y-%m-%d'),
                                  'default_state':'done'})
            res['context'] =context
        return res
        
df_bi_schema_data()

class df_bi_job_data(osv.osv_memory):
    _name = 'df.bi.job.data'

    _columns = {
                
        'module_file': fields.binary('Data File', filename="module_filename",readonly=True),
        'module_filename': fields.char('Filename', size=64),
        'state':fields.selection([('init','init'),('done','done'),('cancel','cancel')], 'state', readonly=True),
    }
    
    _defaults = {
                 
        'state':'init'
    }
    
    def _get_objects(self, cr, uid, ids, context=None):
        
        mod = self.pool.get('df.bi.data.record')
        mod.recording_data = []
        job = self.pool.get('df.bi.etl.tool.jobs')
        jobs_ids = job.browse(cr,uid, ids)
        for j in jobs_ids:
            for n in j.nodos.split(','):
                node_id = n.split('||')[0].split('-')[-1]
                print node_id + "\n"
                
    
            
        
   
    def record_objects(self, cr, uid, ids, context=None):
        
        context={'default_state':'cancel'}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang']= user.context_lang
        
        self._get_objects(cr, uid, ids, context)
        mod = self.pool.get('df.bi.data.record')
        res = {
              
            'res_model' : 'df.bi.job.data',
            'res_id': None,
            'views' : [[False, 'form']],
            'type' : 'ir.actions.act_window',
            'flags' : {
                'search_view': False,
                'sidebar' : False,
                'views_switcher' : False,
                'action_buttons' : False,
                'pager': False,
                'display_title' : False,
            },
            'target': 'new',
            'context': context
            
        }
        if len(mod.recording_data):
            res_xml = mod.generate_xml(cr, uid)
            s = StringIO.StringIO()
            zip = zipfile.ZipFile(s, 'w')
            info = zipfile.ZipInfo('data.xml')
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 2175008768
            if not res_xml:
                res_xml = ''
            zip.writestr(info, res_xml)
            zip.close()
            context.update({'default_module_file': base64.encodestring(s.getvalue()),
                                  'default_module_filename': 'jobs%s.data' % time.strftime('%Y-%m-%d'),
                                  'default_state':'done'})
            res['context'] =context
        return res
        
df_bi_job_data()

