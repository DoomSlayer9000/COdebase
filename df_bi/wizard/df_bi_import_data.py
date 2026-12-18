from osv import osv, fields
import tools
from tools.translate import _
import time
import zipfile
import StringIO
import base64
from lxml import etree
import os.path
from tools.config import config

class df_bi_import_schema(osv.osv_memory):
    
    _name = "df.bi.import.schema"
    _description = "Import Module"

    _columns = {
          'module_file': fields.binary('Data file to import', required=True),
          'state':fields.selection([('init','init'),('done','done')], 'state', readonly=True),
    }

    _defaults = {  
        'state': 'init',
    }
    
    
    def import_schema(self, cr, uid, ids, context):
        
        data = self.browse(cr, uid, ids[0], context=context)
        module_data = data.module_file
#        try:
        val = base64.decodestring(module_data)
        fp = StringIO.StringIO()
        fp.write(val)
        fdata = zipfile.ZipFile(fp, 'r')
        xml_string = fdata.read('data.xml')
#        except:
#            raise osv.except_osv(_('Error !'), _('La fuente de datos es incorrecta.') )
        tools.convert_xml_import(cr, 'base', StringIO.StringIO(xml_string), {}, "init")
        
#        doc = etree.parse(StringIO.StringIO(xml_string))
#        relaxng = etree.RelaxNG(
#            etree.parse(os.path.join(config['root_path'],'import_xml.rng' )))
#        try:
#            relaxng.assert_(doc)
#        except Exception:
#            _logger.error('The XML file does not fit the required schema !')
#            _logger.error(misc.ustr(relaxng.error_log.last_error))
#            raise
#    
#        
#        obj = tools.xml_import(cr, 'df_sica_base', {}, 'update')
#        obj.parse(doc.getroot())

#        yaml_interpreter = tools.YamlInterpreter(cr, 'df_sica_base', {}, 'init', 'data.yml')
#        yaml_interpreter.process(yaml_string)
        return {
               'name': _('Import Data'),
               'context': {'default_state':'done'},
               'view_type': 'form',
               'view_mode': 'form',
               'res_model': 'df.bi.import.schema',
               'type': 'ir.actions.act_window',
               'target': 'new',
           }
    
df_bi_import_schema() 
 
class df_bi_import_dashboard(osv.osv_memory):
    
    _name = "df.bi.import.dashboard"
    _description = "Import dashboard"

    _columns = {
          'module_file': fields.binary('Data file to import', required=True),
          'state':fields.selection([('init','init'),('done','done')], 'state', readonly=True),
    }

    _defaults = {  
        'state': 'init',
    }
    
    
    def import_dashboard(self, cr, uid, ids, context):
        
        data = self.browse(cr, uid, ids[0], context=context)
        module_data = data.module_file
#        try:
        val = base64.decodestring(module_data)
        fp = StringIO.StringIO()
        fp.write(val)
        fdata = zipfile.ZipFile(fp, 'r')
        xml_string = fdata.read('data.xml')
#        except:
#            raise osv.except_osv(_('Error !'), _('La fuente de datos es incorrecta.') )
        tools.convert_xml_import(cr, 'base', StringIO.StringIO(xml_string), {}, "init")
        
#        doc = etree.parse(StringIO.StringIO(xml_string))
#        relaxng = etree.RelaxNG(
#            etree.parse(os.path.join(config['root_path'],'import_xml.rng' )))
#        try:
#            relaxng.assert_(doc)
#        except Exception:
#            _logger.error('The XML file does not fit the required schema !')
#            _logger.error(misc.ustr(relaxng.error_log.last_error))
#            raise
#    
#        
#        obj = tools.xml_import(cr, 'df_sica_base', {}, 'update')
#        obj.parse(doc.getroot())

#        yaml_interpreter = tools.YamlInterpreter(cr, 'df_sica_base', {}, 'init', 'data.yml')
#        yaml_interpreter.process(yaml_string)
        return {
               'name': _('Import Data'),
               'context': {'default_state':'done'},
               'view_type': 'form',
               'view_mode': 'form',
               'res_model': 'df.bi.import.dashboard',
               'type': 'ir.actions.act_window',
               'target': 'new',
           }
    
df_bi_import_schema()              