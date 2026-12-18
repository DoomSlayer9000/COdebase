'''
Herramienta ETL
'''
import subprocess
import time
import brewery
import brewery.streams as streams
import math
from brewery.nodes.record_nodes import Aggregate
from brewery.nodes.target_nodes import DatabaseTableTargetNode
import brewery.ds as ds
import brewery.metadata as m
import sys
import os
import base64
import datetime
import re
import logging
from osv import osv
from osv import fields, osv
import string
from tools.translate import _
from random import Random
from heapq import merge
from sqlalchemy import create_engine
from sqlalchemy.engine.base import RowProxy
from dateutil.relativedelta import *
from dateutil.easter import *
from dateutil.rrule import *
from dateutil.parser import *
from datetime import date,timedelta
from openerp.osv.fields import function
from openerp.tools.parse_version import replace
from df_nodes.df_custom_SQLSourceNode import CustomSQLSourceNode
from df_nodes.df_custom_SQLSourceNode import CustomSQLDataSource
from df_nodes.df_custom_DeriveNode import CustomDeriveNode
from df_nodes.df_custom_ClearCacheNode import ClearCacheNode
from df_nodes.df_custom_CSVSource import CustomCSVSourceNode
from df_nodes.df_custom_CSVTarget import CustomCSVTargetNode
from df_nodes.df_custom_DateGeneratorNode import DateGeneratorNode
import tempfile
try:
    import gtk
    import pygtk
    pygtk.require('2.0')
except:
    from brewery.utils import MissingPackage
    gtk = MissingPackage("gtk", "GTK", "http://www.sqlalchemy.org/",
        comment = "Recommended version is 2.0 or greater")
    pygtk = MissingPackage("pygtk", "PyGTK", "http://www.sqlalchemy.org/",
        comment = "gtk 2.0 should be installed.")

_logger = logging.getLogger(__name__)


# get temporary files path
tmp_path = tempfile.gettempdir()+"/"

class df_bi_etl_tool_filter_row_fields(osv.osv):
    _name = "df.bi.etl.tool.filter.row.fields"
    _description = ""
    _columns = {
        'name': fields.char(_('Field name'), size=256, required=True),
        'filter_row_id': fields.many2one('df.bi.etl.tool.filter.row','Select Value Id',ondelete = 'cascade',required = True),
        }

    _defaults = {
    }
df_bi_etl_tool_filter_row_fields()

class df_bi_etl_tool_select_value_fields_keep(osv.osv):
    _name = "df.bi.etl.tool.select.value.fields.keep"
    _description = ""
    _columns = {
        'name': fields.char(_('Field name'), size=256, required=True),
        'select_value_id': fields.many2one('df.bi.etl.tool.select.value','Select Value Id',ondelete = 'cascade',required = True),
        }
    _defaults = {
    }
df_bi_etl_tool_select_value_fields_keep()

class df_bi_etl_tool_select_value_fields_drop(osv.osv):
    _name = "df.bi.etl.tool.select.value.fields.drop"
    _description = ""
    _columns = {
        'name': fields.char(_('Field name'), size=256, required=True),
        'select_value_id': fields.many2one('df.bi.etl.tool.select.value','Select Value Id',ondelete = 'cascade',required = True),
        }
    _defaults = {
    }
df_bi_etl_tool_select_value_fields_drop()

class df_bi_etl_tool_select_value_fields_rename(osv.osv):
    _name = "df.bi.etl.tool.select.value.fields.rename"
    _description = ""
    _columns = {
        'name': fields.char(_('Field name'), size=256, required=True),
        'value': fields.char(_('Rename to'), size=256, required=True),
        'select_value_id': fields.many2one('df.bi.etl.tool.select.value','Select Value Id',ondelete = 'cascade',required = True),
        }
    _defaults = {
    }
df_bi_etl_tool_select_value_fields_rename()

class df_bi_etl_tool_csv_source(osv.osv):
    _name = "df.bi.etl.tool.csv.source"
    _description = _("Data Source from CSV files ")
    _columns = {
        'name': fields.char(_('Step name'), size=100, required=True),
        'path': fields.binary(string='Path'),
        'read_headers': fields.boolean(_('Read headers ?')),
        }
    _defaults = {
        'read_headers': True,
        }

    def get_object(self, cr, uid, csvid):

        """
        Get Brewery node CustomCSVSourceNode.
        :param cr: Current row database pointer
        :param uid: User logged
        :param csvid: Given id to get the element
        :return:CustomCSVSourceNode object
        """
        import base64

        obj = self.browse(cr, uid, csvid)

        name = obj.name

        path = obj.path

        read_headers = obj.read_headers

        file_path = tmp_path+name+".csv"

        temp = open(file_path,'w')

        temp.write(base64.decodestring(path))

        temp.close()

        return CustomCSVSourceNode(resource=file_path)

    def delete_element(self, cr, uid, idt):
        """
        Delete an element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            csv_in = self.pool.get('df.bi.etl.tool.csv.source')
            csv_in_ids = csv_in.search(cr, uid, [])
            csv_source = csv_in.browse(cr, uid, csv_in_ids)
            for csv in csv_source:
                if(csv.id == int(idt)):
                    self.unlink(cr, uid, csv.id)
        except:
            _logger.info(idt)

df_bi_etl_tool_csv_source()

class df_bi_etl_tool_csv_target(osv.osv):
    _name = "df.bi.etl.tool.csv.target"
    _description = _("Data Target to CSV files")
    _columns = {
        'name': fields.char(_('Step Name'), size=100, required=True),
        'file_name': fields.char(_('File Name'), size=103),
        'file': fields.binary(string=_('File')),
        'write_headers': fields.boolean(_('Write headers?')),
    }
    _defaults = {
        'write_headers': True,
        }

    def delete_element(self, cr, uid, idt):
        """
        Delete an element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            csv_out = self.pool.get('df.bi.etl.tool.csv.target')
            csv_out_ids = csv_out.search(cr, uid, [])
            csv_target = csv_out.browse(cr, uid, csv_out_ids)
            for csv in csv_target:
                if(csv.id == int(idt)):
                    self.unlink(cr, uid, csv.id)
        except:
            _logger.info(idt)

df_bi_etl_tool_csv_target()

class df_bi_etl_tool_sql_source(osv.osv):

    _name = "df.bi.etl.tool.source"
    _description = _("Creates a relational database data source stream.")

    def onChangeDatabase(self, cr, uid, ids, database):

        """
        Apply domain and values to the fields table and schema
        :param cr: current row database pointer
        :param uid: user logged
        :param ids: ids that referenced in the view.
        :param database: database reference
        :return: Dictionary with domain and values to apply to the fields.
        """
        if database:
            v = {}

            z = {}

            v['table'] = [('fact_database_id', '=',database)]

            z['table'] = 0

            z['schema'] = ""

            return {'value':z,'domain':v}
        return

    def onChangeTable(self, cr, uid, ids, table):

        """
        Apply value to field schema
        :param cr: current row database pointer.
        :param uid: user logged.
        :param ids: ids that referenced in the view.
        :param table: table reference.
        :return: Dictionary with the value to be applied to field schema.
        """
        if table:
            v = {}
            schema = self.pool.get('df.bi.database.tables')
            schema_ids = schema.search(cr,uid,[('id', '=',table)])
            schemas = schema.browse(cr,uid, schema_ids)

            v['schema'] = schemas[0].db_schema

            return {'value':v}
        return

    def _get_schema(self, cr, uid, ids, field_name, arg, context=None):
        """
        Get schema associated to the table.
        :param cr: current row database pointer.
        :param uid: user logged.
        :param ids: ids that referenced in the view.
        :param field_name: field name.
        :param arg: unused fields.function stuff.
        :param context: context arguments.
        :return: schema.
        """
        res = {}
        table_id = 0
        for task in self.browse(cr, uid, ids, context=context):
            res[task.id] = task.table.db_schema
        return res

    _columns = {
        'name': fields.char(_('Step name'), size=100, required=True),
        'database': fields.many2one('df.bi.fact.database', _('Database'), required=True, ondelete='cascade'),
        'table': fields.many2one('df.bi.database.tables',_('Table'), required=False),
        'schema': fields.function(_get_schema, store=True, string=_('Schema'), type='char', readonly=True),
        'query' : fields.text("Query", help="SQL query, allowing queries select only"),
        }

    _defaults = {
    }

    def delete_element(self, cr, uid, idt):
        """
        Delete an element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            sql_in = self.pool.get('df.bi.etl.tool.source')
            sql_in_ids = sql_in.search(cr, uid, [])
            sql_source = sql_in.browse(cr, uid, sql_in_ids)
            for sql in sql_source:
                if(sql.id == int(idt)):
                    self.unlink(cr, uid, sql.id)
        except:
            _logger.info(idt)

df_bi_etl_tool_sql_source()

class df_bi_etl_tool_sql_target(osv.osv):
    _name = "df.bi.etl.tool.target"
    _description = _("Feed data rows into a relational database table.")

    _columns = {
        'name': fields.char(_('Step name'), size=100, required=True),
        'database': fields.many2one('df.bi.fact.database', _('Database'), required=True, ondelete='cascade'),
        'table': fields.char(_('Table'), size = 64 ,required=True),
        'schema': fields.char(_('Schema'), size = 64 ,required=True),
        'create': fields.boolean(_('Create table'),help=('Set to True if you want to create the table if it does not exist.'), required=False),
        'truncate': fields.boolean(_('Truncate table'),help=('Set to True if you want to truncate the table.'),required=False),
        'replace': fields.boolean(_('Replace table'),help=("Set to True if creation should replace existing table or not, otherwise node will fail on attempt to create a table which already exists"),required=False),
    }

    _defaults={
        'truncate':False,
        'create':True,
        'replace': True
    }

    def delete_element(self, cr, uid, idt):
        """
        Delete an element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            sql_out = self.pool.get('df.bi.etl.tool.target')
            sql_out_ids = sql_out.search(cr, uid, [])
            sql_target = sql_out.browse(cr, uid, sql_out_ids)
            for sql in sql_target:
                if(sql.id == int(idt)):
                    self.unlink(cr, uid, sql.id)
        except:
            _logger.info(idt)

df_bi_etl_tool_sql_target()

class df_bi_etl_tool_calculator(osv.osv):
    _name = "df.bi.etl.tool.derive"
    _description = _("Especificar")

    def _get_selection_type(self,cr, uid, context=None):
        """
        Get a tuple with storage types used in field types
        :param cr: current row database pointer.
        :param uid: user logged.
        :param context: context arguments.
        :return: tuple with storage types.
        """
        return (
            ('string', 'string'),
            ('float', 'float'),
            ('date', 'date'),
            ('integer', 'integer'),
            ('boolean', 'boolean'),
            ('text', 'text'),
            ('time', 'time'),
            )

    _columns = {
        'name': fields.char(_('Step name'), size=100, required=True),
        'new_field': fields.char(_('New field'), size=250, required=True),
        'type': fields.selection(_get_selection_type, _('Storage Type'), required=True),
        'formula': fields.char(_('Formula'), size=1024, help='Formula, Ex: importemlc + importemn', required=True),
        }

    def delete_element(self, cr, uid, idt):
        """
        Delete an element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            calculator = self.pool.get('df.bi.etl.tool.derive')
            calculator_ids = calculator.search(cr, uid, [])
            calc = calculator.browse(cr, uid, calculator_ids)
            for c in calc:
                if(c.id == int(idt)):
                    self.unlink(cr, uid, c.id)
        except:
            _logger.info(idt)

df_bi_etl_tool_calculator()

class df_bi_etl_tool_filter_row(osv.osv):
    _name = "df.bi.etl.tool.filter.row"
    _description = _("Especificar")

    _columns = {
        'name': fields.char(_('Step name'), size=100, required=True),
        'fields_ids': fields.one2many('df.bi.etl.tool.filter.row.fields','filter_row_id','Fields'),
        'condition': fields.char(_('Condition'),help='Condition, Ex: > 1000', size=100, required=True),
        'discard': fields.boolean(_('Discard'),help='Control if the selection is discarded or included'),
        }
    _defaults = {
        'discard': False,
        }

    def filtrar(self,*value,**args):
        """
        Filter fields
        :param value: stream field(s) value(s).
        :param args: stream fields.
        :return: True or False
        """
        for v in value:

            if isinstance(v, basestring):

                v = "'"+ v + "'"

            if not eval(str(v) + args['expression']):

                return False

        return True

    def get_object(self, cr, uid, frid):
        """
        Get Brewery node FunctionSelectNode
        :param cr: current row database pointer.
        :param uid: user logged.
        :param frid: given id to get the element
        :return: FunctionSelectNode object.
        """
        obj = self.browse(cr, uid, frid)

        name = obj.name

        condition = obj.condition

        discard = obj.discard

        fields_ids = obj.fields_ids

        fields = []

        for field in fields_ids:

            fields.append(field.name)

        return brewery.nodes.FunctionSelectNode(function=self.filtrar, fields=fields, discard=discard,expression=str(condition))

    def delete_element(self, cr, uid, idt):
        """
        Delete an element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            select = self.pool.get('df.bi.etl.tool.filter.row')
            sv_ids = select.search(cr, uid, [])
            svs = select.browse(cr, uid, sv_ids)
            for s in svs:
                if(s.id == int(idt)):
                    self.unlink(cr, uid, s.id)
        except:
            _logger.info(idt)

df_bi_etl_tool_filter_row()

class df_bi_etl_tool_select_value(osv.osv):
    _name = "df.bi.etl.tool.select.value"
    _description = _("Especificar")

    _columns = {
        'name': fields.char(_('Step name'), size=100, required=True),
        'fields_ids': fields.one2many('df.bi.etl.tool.select.value.fields.rename','select_value_id','Fields'),
        'drop_fields_ids': fields.one2many('df.bi.etl.tool.select.value.fields.drop','select_value_id',_('Drop fields')),
        'keep_fields_ids': fields.one2many('df.bi.etl.tool.select.value.fields.keep','select_value_id',_('Keep')),
        }

    def get_object(self, cr, uid, grid):

        """
        Get Brewery node FieldMapNode
        :param cr: current row database pointer.
        :param uid: user logged.
        :param grid: given id to get the element.
        :return: FieldMapNode object.
        """
        obj = self.browse(cr, uid, grid)

        t_obj = self.pool.get('df.bi.etl.tool.transformation')

        name = obj.name

        drop_fields_ids = obj.drop_fields_ids

        keep_fields_ids = obj.keep_fields_ids

        fields_id = obj.fields_ids

        fields = []

        n_fields = []

        keep = []

        drop = []

        for d in drop_fields_ids:

            drop.append(d.name)

        for k in keep_fields_ids:

            keep.append(k.name)

        for field in fields_id:

            fields.append(field.name)

            n_fields.append(field.value)

        if ( len(fields) > 0 and len(n_fields) > 0 ):

            map_fields = t_obj.rename_option(fields, n_fields)

        else:

            map_fields = {}

        return brewery.nodes.FieldMapNode(map_fields=map_fields, drop_fields=drop, keep_fields=keep)

    def delete_element(self, cr, uid, idt):
        """
        Delete element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            select = self.pool.get('df.bi.etl.tool.select.value')
            sv_ids = select.search(cr, uid, [])
            svs = select.browse(cr, uid, sv_ids)
            for s in svs:
                if(s.id == int(idt)):
                    self.unlink(cr, uid, s.id)
        except:
            _logger.info(idt)

df_bi_etl_tool_select_value()

class df_bi_etl_tool_clear_cache(osv.osv):
    _name = "df.bi.etl.tool.clear.cache"
    _description = _("Especificar")
    _columns = {
        'name' : fields.char(_('Step name'), size=250, required=True),
        }
    def delete_element(self, cr, uid, idt):
        """
        Delete element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            select = self.pool.get('df.bi.etl.tool.clear.cache')
            sv_ids = select.search(cr, uid, [])
            svs = select.browse(cr, uid, sv_ids)
            for s in svs:
                if(s.id == int(idt)):
                    self.unlink(cr, uid, s.id)
        except:
            pass

df_bi_etl_tool_clear_cache()

class df_bi_etl_tool_date_generator(osv.osv):
    _name = "df.bi.etl.tool.date.generator"
    _description = _("Generate Date")
    _columns = {
        'name' : fields.char(_('Step Name'), size=250, required=True),
        'start_date': fields.date(_('Start Date'), required=True),
        'end_date': fields.date(_('End Date'), required=True),
        }
    _defaults = {
    }
    def validate_date(self, cr, uid, ids):
        """
        Validate fields start_date and end_date
        :param cr: current row database pointer.
        :param uid: user logged.
        :param ids: ids that referenced in the view.
        :return: True or False.
        """
        for objeto in self.browse(cr, uid, ids):
            if objeto.end_date < objeto.start_date:
                return False
            return True
        
        
    _constraints = [(validate_date,'The start date can not be greatter than end date.', ['end_date'])]

    def delete_element(self, cr, uid, idt):
        """
        Delete element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            select = self.pool.get('df.bi.etl.tool.date.generator')
            sv_ids = select.search(cr, uid, [])
            svs = select.browse(cr, uid, sv_ids)
            for s in svs:
                if(s.id == int(idt)):
                    self.unlink(cr, uid, s.id)
        except:
            pass

df_bi_etl_tool_date_generator()

class df_bi_etl_tool_transformation(osv.osv):
    _name = "df.bi.etl.tool.transformation"
    _description = _("Transformations")
    _columns = {
        'name' : fields.char(_('Name'), size=250, required=True),
        'state' : fields.char('State', size=250),
        'description': fields.text('Description', size=250),
        'relations': fields.char('Relations',size=20000),
        'connections': fields.char('Connection',size=20000),
        'type': fields.char('Type', size=250),
        'nodos': fields.char('Nodes', size=1024),
        }

    _defaults = {
        'state': 'unsaved',
        }

    #Structure adapted to Brewery

    def str2list(self, cr, uid, param):

        """
        Convert a string to list type
        :param cr: current row database pointer.
        :param uid: user logged.
        :param param: string to convert.
        :return: list.
        """
        if type(param) == str:

            return eval(param)

        return param

    def validate_time(self, cr, uid, time1):
        """
        Time in ir.cron must be >= current time
        :param cr: current database pointer
        :param uid: user logged
        :param time1: time selected
        :return: True or False
        """
        import time
        from tools import DEFAULT_SERVER_DATETIME_FORMAT
        now = time.strftime(DEFAULT_SERVER_DATETIME_FORMAT)
        print time1
        print now
        if time1 <= str(now):
            return False
        return True

    def main_execute(self, cr, uid, transformations):
        """
        Execute transformations
        :param cr: current row.
        :param uid: user logged.
        :param transformations: transformations to execute.
        :return: True or error if it exist.
        :raise:
        """
        start_time = time.time()

        transformations = self.str2list(cr, uid, transformations)

        if len(transformations) > 0:

            for i in transformations:

                try:
                    os.remove(tmp_path + self.transformation_name(cr, uid, int(i)) + ".log")
                except:
                    logging.info("No LogFile in system")

                log = df_bi_etl_tool_logs(self.transformation_name(cr, uid, int(i)))

                result = self.execute_brewery_transformation(cr, uid, int(i), log=log, start_time=start_time)

                if result != True:

                    return result

        else:

            raise osv.except_osv(_('Error'),_('No Transformations specified'))

        log.close()

        return True


    def connections_and_nodes_keys(self, cr, uid, connection):
        """
        Create connections between nodes
        :param cr: current row.
        :param uid: user logged.
        :param connection: connections.
        :return: dictionary with the keys of the nodes and the relationships between them or False if no connections.
        """
        conn = eval(connection)

        connections = []

        keys = []

        if len(conn) > 0:

            for i in conn:

                source = i.split("|")[0].replace(" ","")

                target = i.split("|")[1].replace(" ","")

                if not keys.__contains__(source):

                    keys.append(source)

                if not keys.__contains__(target):

                    keys.append(target)

                connections.append((str(source),str(target)))

            return {'keys':keys,'connections':connections}
        return False

    def execute_brewery_transformation(self, cr, uid, transf,log, start_time):
        """
        Execute transformation
        :param cr: current row database pointer.
        :param uid: user logged.
        :param transf: transformation to execute.
        :param log: log file.
        :param start_time: transformation start time.
        :return: True or error if exists.
        """
        log.msg("Initializing Transformation " + self.transformation_name(cr, uid, transf))

        transformation = self.pool.get('df.bi.etl.tool.transformation')

        transformation_row = transformation.browse(cr, uid, transf)

        datas = self.connections_and_nodes_keys(cr,uid,transformation_row.connections)

        if datas == False:

            log.setLevel('error')

            log.msg('Error, no connections provided.')

            return

        connections = datas['connections']

        log.msg("Getting nodes connections "+str(connections))

        log.msg("We have " + str(len(connections)) + " connection(s)")

        keys = datas['keys']

        node_definition = self.node_definition()

        nodes = {}

        log.msg("Nodes to execute :")

        for i in keys:

            splits = i.split('-')

            if len(splits) > 1:
                name = splits[0]

                id = splits[1]

                if node_definition.has_key(name):

                    nodes[i] = node_definition[name](cr, uid, id)

                    log.msg("Node " + str(nodes[i].__class__.__name__))

                    log.msg("Node Info " + str(nodes[i].__dict__))

            else:

                log.setLevel('error')

                log.msg("Node " + str(i) + " cannot be empty")

                return i

        log.msg("Reading " + str(len(nodes.keys())) + " steps")

        try:

            stream = brewery.Stream(nodes, connections)
    
            log.msg("Initializing stream")

        except Exception,e:

            log.setLevel('error')

            log.msg(e)

        try:

            log.msg("Running stream")
    
            stream.run()
    
            log.msg("Run finished sucessfully")
    
            log.msg("Finalizing nodes")
    
            final = time.time()
    
            log.msg("The transformation was executed in " + str(final - start_time) + " seconds")

            return True

        except Exception,e:

            log.setLevel('error')

            log.msg(e)

            return self.get_node_error_id(e, nodes)


    def node_definition(self):
        """
        Definition of the objects in each node.
        :return: dictionary with each definition.
        """
        return {
            'sql_source': self.node_sql_source,
            'sql_target': self.node_sql_target,
            'fil': self.node_filter_row,
            'derive': self.node_derive,
            'csv_source': self.node_csv_source,
            'csv_target': self.node_csv_target,
            'select': self.node_select_value,
            'cache': self.node_clear_cache,
            'date_generator': self.node_date_generator,
            'rows': self.node_row_list_target,
        }

    def node_sql_source(self, cr, uid, i):
        """
        Get brewery node CustomSQLSourceNode.
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: CustomSQLSourceNode object.
        """
        obj = self.pool.get('df.bi.etl.tool.source')

        obj_row = obj.browse(cr, uid, int(i))

        url = self.get_database_url(cr, uid, obj_row.database)

        table = obj_row.table.table_db_name or None

        schema = obj_row.table.db_schema or None
        
        statement= obj_row.query or None

        return CustomSQLSourceNode(url=url, table=table, schema=schema ,statement=statement)

    def node_sql_target(self, cr, uid, i):
        """
        Get brewery node SQLTableTargetNode.
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: SQLTableTargetNode object.
        """
        obj = self.pool.get('df.bi.etl.tool.target')

        obj_row = obj.browse(cr, uid, int(i))

        url = self.get_database_url(cr, uid, obj_row.database)

        table = obj_row.table or None

        schema = obj_row.schema or Nonej_row.schema

        truncate = obj_row.truncate

        replace = obj_row.replace

        create = obj_row.create

        try:

            if self.create_schema(url=url, sch=schema):

                logging.info("Creating new schema: %s", schema)

        except:

            raise osv.except_osv(_('Error'),_('Unable to connect to the database'))

        return brewery.nodes.SQLTableTargetNode(url=url, table=table, schema=schema, create=create, truncate=truncate, replace=replace)

    def node_csv_source(self, cr, uid, i):
        """
        Get brewery node CSVSourceNode
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: CSVSourceNode object.
        """
        obj = self.pool.get('df.bi.etl.tool.csv.source')

        return obj.get_object(cr,uid,int(i))

    def node_csv_target(self, cr, uid, i):
        """
        Get brewery node CustomCSVTargetNode
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: CustomCSVTargetNode object.
        """
        obj = self.pool.get('df.bi.etl.tool.csv.target')

        obj_row = obj.browse(cr, uid, int(i))

        path = obj_row.file

        write_headers = obj_row.write_headers

        return CustomCSVTargetNode(write_headers=write_headers, id=obj_row.id,file_name=obj_row.name + '.csv',db_name=cr.dbname)

    def node_date_generator(self, cr, uid, i):
        """
        Get node DateGeneratorNode
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: DateGeneratorNode object.
        """
        obj = self.pool.get('df.bi.etl.tool.date.generator')

        obj_row = obj.browse(cr, uid, int(i))

        start_date = self.str2date(obj_row.start_date)

        end_date = self.str2date(obj_row.end_date)

        return DateGeneratorNode(start_date=start_date, end_date=end_date)

    def node_select_value(self, cr, uid, i):
        """
        Get brewery node FunctionSelectNode
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: FunctionSelectNode object.
        """
        obj = self.pool.get('df.bi.etl.tool.select.value')

        return obj.get_object(cr, uid,int(i))

    def node_filter_row(self, cr, uid, i):
        """
        Get object Filter Row
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: Filter Row object.
        """
        obj = self.pool.get('df.bi.etl.tool.filter.row')

        return obj.get_object(cr, uid,int(i))

    def node_derive(self, cr, uid, i):
        """
        Get brewery node CustomDeriveNode
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: CustomDeriveNode object.
        """
        obj = self.pool.get('df.bi.etl.tool.derive')

        obj_row = obj.browse(cr, uid, int(i))

        new_field = obj_row.new_field

        storage_type = obj_row.type

        formula = obj_row.formula

        return CustomDeriveNode(field_name=new_field, formula=formula, storage_type=storage_type)

    def node_clear_cache(self, cr, uid, i):
        """
        Get brewery node ClearCacheNode
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: ClearCacheNode object.
        """
        return ClearCacheNode()

    def node_string_strip(self, cr, uid, i):
        """
        Get brewery node StringStripNode
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: StringStripNode object.
        """
        obj = self.pool.get('df.bi.etl.tool.string.strip.node')

        obj_row = obj.browse(cr, uid, int(i))

        fields = obj_row.fields

        chars = obj_row.chars

        return brewery.nodes.StringStripNode(fields,chars)

    def node_audit(self, cr, uid, i):
        """
        Get brewery node AuditNode
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: AuditNode object.
        """
        return brewery.nodes.AuditNode()

    def node_row_list_target(self, cr, uid, i):
        """
        Get brewery node RowListTargetNode
        :param cr: current row database pointer.
        :param uid: user logged.
        :param i: given id to get the element.
        :return: RowListTargetNode object.
        """
        return brewery.nodes.RowListTargetNode()

    def exist_transformation(self, cr, uid, ids=[]):
        """
        Know if there are transformation created
        :param cr: current row database pointer.
        :param uid: user logged.
        :param ids: ids that referenced in the view.
        :return: True if exists, False if not.
        """
        transformation = self.pool.get('df.bi.etl.tool.transformation')

        transformation_ids = transformation.search(cr, uid, ids)

        transformations = transformation.browse(cr, uid, transformation_ids)

        return len(transformations) > 0

    def transformation_name(self, cr, uid, tid):
        """
        Get the name of a specified transformation.
        :param cr: current row database row.
        :param uid: user logged.
        :param tid: transformation id.
        :return: transformation name.
        """
        transformation = self.pool.get('df.bi.etl.tool.transformation')

        transformations = transformation.browse(cr, uid, tid)

        return transformations.name

    def get_node_error_id(self, e, nodes):
        """
        Get error in node.
        :param e: error.
        :param nodes: nodes.
        :return: node error.
        """
        if e.__dict__.has_key('node'):

            node = e.__dict__['node']

            values = nodes.values()

            index = values.index(node)

            return nodes.keys()[index]

        print e

    def create_schema(self, url, sch):
        """
        Create schema
        :param url: engine to work.
        :param sch: schema name.
        :return: True if created or False if not.
        """
        from sqlalchemy import schema

        engine = create_engine(url)

        if not engine.dialect.has_schema(engine.connect(),sch):

            engine.execute(schema.CreateSchema(sch))

            return True

        return False

    def read_log_file(self, cr, uid, name):
        """
        Read from a log file
        :param cr: current row database pointer.
        :param uid: user logged.
        :param name: log file name.
        :return: log info.
        """
        result = ""

        log_file = open(tmp_path + name + ".log", "r")

        lines = log_file.readlines()

        for l in lines:

            result += l + "</br>"

        log_file.close()

        return result

    def str2date(self,date1):
        """
        Convert a string to date type
        :param date1: date
        :return: date type
        """
        if type(date1) == str:

            date1 = date1.split("-")

            return date(year=int(date1[0]),month=int(date1[1]),day=int(date1[2]))

        return date1

    def preview_sql_source(self,cr,uid,connections,end = None):
        """
        Preview data stream
        :param cr: current row database pointer.
        :param uid: user logged.
        :param connections: nodes connections.
        :param end: rows to preview.
        :return: dictionary with stream data or error if exists.
        """
        try:

            if end == None:

                end = 100

            if type(connections) == str or type(connections) == unicode:

                conn = [(connections,'rows-1')]

                keys = [connections,'rows-1']

                last_key = connections

            else:

                datas = self.connections_and_nodes_keys(cr, uid, str(connections))

                conn = datas['connections']

                keys = datas['keys']

                keys.append('rows-1')

                last_key = conn[-1][1]

                conn.append((last_key,'rows-1'))

            nodes = {}

            node_definition = self.node_definition()

            for i in keys:

                splits = i.split('-')


                name = splits[0]

                id = splits[1]

                if node_definition.has_key(name):

                    nodes[i] = node_definition[name](cr, uid, id)

            stream = brewery.streams.Stream(connections=conn,nodes=nodes)

            stream.run()

            result = {"aaData":[list([str(v) for v in r]) for r in stream.sorted_nodes()[-1].rows],"aoColumns":[dict({"sTitle":str(h)}) for h in stream.sorted_nodes()[-2].output_fields]}
            return result

        except Exception,e:

            logging.error(e.message)

            if e.__dict__.has_key('exception'):

                return {'error':str(e.__dict__['exception'])}

            else:

                return {'error':str(e.message)}

    def rename_option(self, list1, list2):
        """
        Create dictionary fields-values to pass FieldMapNode
        :param list1: list with fields.
        :param list2: list with values.
        :return: Create dictionary fields-values.
        """
        dictionary = {}

        for i in range(len(list1)):

            dictionary[list1[i]] = list2[i]

        return dictionary

    def print_logs(self, cr, uid, text):
        """
        Print df_bi_etl_tool logs
        :param cr: current row database pointer.
        :param uid: user logged.
        :param text: text to print.
        :return: action do_print()
        """
        printer = df_bi_etl_tool_printer(text)
        return printer.do_print()

    def view_start(self, cr, uid):
        """
        Get the ir.cron form view created in module df_bi_etl_tool
        :param cr: current row database pointer.
        :param uid: user logged.
        :return: form view id.
        """
        models_data = self.pool.get('ir.model.data')
        # Get Opportunity views
        form_view = models_data.get_object_reference(cr, uid, 'df_bi_etl_tool', 'start_view')
        return form_view[1]

    def edit_update(self, cr, uid, ids, context=None):
        """

        :param cr:
        :param uid:
        :param ids:
        :param context:
        :return:
        """
        self.write(cr, uid, ids[0], {'state': 'to_open'})
        if context == True:
            return {'type': 'ir.actions.act_window_close'}
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'df.bi.etl.tools.ui',
                'res_model' : 'df.bi.etl.tool.transformation',
                'name' : 'Edit transformation'
            }

    def save_transformation(self, cr, uid,context):
        """
        Save transformation
        :param cr: current row database pointer.
        :param uid: user logged.
        :param context: context arguments.
        :return: transformation id.
        """
        del context['id']
        context['relations'] = [str(val) for val in context['relations']]
        context['connections'] = [str(val) for val in context['connections']]
        context['nodos'] = [str(val) for val in context['nodos']]
        transf = self.create(cr, uid,context)
        return transf

    def edit_transformation(self, cr, uid, vals):
        """
        Edit transformation
        :param cr: current row database pointer.
        :param uid: user logged.
        :param vals: values.
        """
        vals['relations'] = [str( val ) for val in vals['relations']]
        vals['connections'] = [str( val ) for val in vals['connections']]
        vals['nodos'] = [str( val ) for val in vals['nodos']]
        self.write(cr, uid, vals['id'], vals)

    def create(self, cr, uid, vals, context=None):
        """
        Create transformation
        :param cr: current row database pointer.
        :param uid: user logged.
        :param vals: transformation values.
        :param context: context arguments.
        :return: new transformation id.
        """
        vals['state'] = 'saved'
        return super(df_bi_etl_tool_transformation, self).create(cr, uid, vals, context=context)
    
    def write_tran( self, cr, uid, id, vals ):
        """
        Edit transformation values
        :param cr: current row database pointer.
        :param uid: user logged.
        :param id: transformation id.
        :param vals: transformation values.
        """
        vals['state'] = 'saved'
        vals['relations'] = [str( val ) for val in vals['relations']]
        vals['connections'] = [str( val ) for val in vals['connections']]
        vals['nodos'] = [str( val ) for val in vals['nodos']]
        self.write( cr, uid, id, vals )

    def load_transformation_type(self, cr, uid, ids):
        """

        :param cr:
        :param uid:
        :param ids:
        :return:
        """
        query = "select id, name, description, state,relations, nodos, connections,type from df_bi_etl_tool_transformation where state = 'to_open';"
        cr.execute(query)
        transf = cr.fetchall()
        if len(transf) > 0:

            return {
                'id':transf[0][0],
                'name':transf[0][1],
                'description':transf[0][2],
                'state': transf[0][3],
                'relations':transf[0][4],
                'connections':transf[0][6],
                'nodos':transf[0][5],
                'type':transf[0][7],
                }
        return

    def load_transformation_type_saved(self, cr, uid, ids):
        """

        :param cr:
        :param uid:
        :param ids:
        """
        query = "UPDATE df_bi_etl_tool_transformation SET state = 'saved' where state = 'to_open';"
        cr.execute(query)

    def load_transformation(self, cr, uid, id):
        """

        :param cr:
        :param uid:
        :param id:
        :return:
        """
        transf_row = self.browse(cr, uid, id)
        return {
            'id':transf_row.id,
            'name':transf_row.name,
            'state':transf_row.state,
            'description':transf_row.description,
            'relations':transf_row.relations,
            'connections':transf_row.connections,
            'type':transf_row.type,
            'nodos':transf_row.nodos,
            }

    def get_database_url(self, cr, uid, obj):
        """
        Get connection engine
        :param cr: current row database pointer.
        :param uid: user logged.
        :param obj: database object.
        :return: url
        """
        return '%s://%s:%s@%s:%d/%s' % (obj.type, obj.db_login, obj.db_password, obj.db_host, obj.db_port, obj.db_name)

    def delete_start_element(self, cr, uid, idt):
        """
        Delete element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            select = self.pool.get('ir.cron')
            sv_ids = select.search(cr, uid, [])
            svs = select.browse(cr, uid, sv_ids)
            for s in svs:
                if(s.id == int(idt)):
                    self.unlink(cr, uid, s.id)
        except:
            _logger.info(idt)

    def delete_transformation(self, cr, uid, id):
        """
        Delete transformation from database
        :param cr: current row database pointer.
        :param uid: user logged.
        :param id: transformation id.
        """
        self.unlink(cr, uid, id)

df_bi_etl_tool_transformation()

class df_bi_etl_tool_node_transf(osv.osv):
    _name = "df.bi.etl.tool.node.transf"
    _columns = {
        'name':fields.char('Step Name', size=512, required=True),
        'transf_id': fields.many2one('df.bi.etl.tool.transformation', _('Transformation'), required=True, ondelete='cascade'),
        }

    _defaults = {
    }

    def delete_element(self, cr, uid, idt):
        """
        Delete element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            select = self.pool.get('df.bi.etl.tool.node.transf')
            sv_ids = select.search(cr, uid, [])
            svs = select.browse(cr, uid, sv_ids)
            for s in svs:
                if(s.id == int(idt)):
                    self.unlink(cr, uid, s.id)
        except:
            _logger.info(idt)

df_bi_etl_tool_node_transf()

class df_bi_etl_tool_node_job(osv.osv):
    _name = "df.bi.etl.tool.node.job"
    _columns = {
        'name':fields.char('Step Name', size=512, required=True),
        'job_id': fields.many2one('df.bi.etl.tool.jobs', _('Job'), required=True, ondelete='cascade'),
        }

    _defaults = {
    }

    def delete_element(self, cr, uid, idt):
        """
        Delete element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            select = self.pool.get('df.bi.etl.tool.node.job')
            sv_ids = select.search(cr, uid, [])
            svs = select.browse(cr, uid, sv_ids)
            for s in svs:
                if(s.id == int(idt)):
                    self.unlink(cr, uid, s.id)
        except:
            _logger.info(idt)

df_bi_etl_tool_node_job()

class df_bi_etl_tool_jobs(osv.osv):
    _name = "df.bi.etl.tool.jobs"
    _order = 'name'
    _columns = {
        'name': fields.char('Name', size=60, required=True),
        'state' : fields.char('State', size=250),
        'description': fields.text('Description', size=250),
        'nodos': fields.text('Nodes', required=True),
        'relations': fields.char('Relations', size=250),
        'connections':fields.char('Connections', size=250),
        'type':fields.char('Type', size=250),
        'cron_id': fields.integer('Relation with ir_cron', size=250),
        'args':fields.char('Arguments',size = 250)
    }

    _defaults = {
    }

    def unlink(self, cr, uid, ids, context=None):
        """
        Remove jobs and cron from database.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: orm function (unlink).
        """
        if len(ids) > 0:
            cron_ids = []
            for i in self.browse(cr, uid, ids):
                cron_ids.append(i.cron_id)
            self.pool.get('ir.cron').unlink(cr, uid, cron_ids)
            return super(df_bi_etl_tool_jobs, self).unlink(cr, uid, ids, context=context)

    def exist_job(self, cr, uid, ids=[]):
        """
        Exist job
        :param cr: current row database pointer.
        :param uid: user logged.
        :param ids: ids that referenced in the view.
        :return: True if exists, False if not.
        """
        job = self.pool.get('df.bi.etl.tool.jobs')
        job_ids = job.search(cr, uid, ids)
        jobs = job.browse(cr, uid, job_ids)
        return len(jobs) > 0

    def edit_update(self, cr, uid, ids, context=None):
        """

        :param cr:
        :param uid:
        :param ids:
        :param context:
        :return:
        """
        self.write(cr, uid, ids[0], {'state': 'to_open'})
        if context == True:
            return {'type': 'ir.actions.act_window_close'}
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'df.bi.etl.tools.ui',
                'res_model' : 'df.bi.etl.tool.jobs',
                'name' : 'Edit jobs'
            }

    def write_job(self,cr, uid,id,context):
        """
        Edit job values
        :param cr: current row database pointer.
        :param uid: user logged.
        :param id: given id to get the element.
        :param context: context arguments.
        :return: job id.
        """
        context['relations'] = [str( val ) for val in context['relations']]
        context['connections'] = [str( val ) for val in context['connections']]
        context['nodos'] = [str( val ) for val in context['nodos']]
        context['args'] = self.save_job_in_cron(cr,uid,context['name'],context['connections'])

        self.save_job_in_cron(cr,uid,context['name'],context['connections'])
        
        return self.write(cr, uid, id, context)

    def save_job(self, cr, uid, context):
        """
        Save job
        :param cr: current row database pointer.
        :param uid: user logged.
        :param context: context values.
        :return: job id.
        """
        del context['id']
        context['relations'] = [str(val) for val in context['relations']]
        context['connections'] = [str(val) for val in context['connections']]
        context['nodos'] = [str(val) for val in context['nodos']]
        args = self.save_job_in_cron(cr,uid,context['name'],context['connections'])

        context['args'] = args

        job = self.create(cr, uid,context)

        return job

    def load_job_type(self, cr, uid, ids, context=None):
        """

        :param cr:
        :param uid:
        :param ids:
        :param context:
        :return:
        """
        query = "select id, name, description,state,nodos,relations,connections,type from df_bi_etl_tool_jobs where state = 'to_open';"
        cr.execute(query)
        transf = cr.fetchall()
        if len(transf) > 0:
            return {
                'id':transf[0][0],
                'name':transf[0][1],
                'description':transf[0][2],
                'state': transf[0][3],
                'relations':transf[0][5],
                'connections':transf[0][6],
                'nodos':transf[0][4],
                'type':transf[0][7],
                }
        return

    def load_job_type_saved(self, cr, uid, id, context=None):
        """

        :param cr:
        :param uid:
        :param id:
        :param context:
        """
        query = "UPDATE df_bi_etl_tool_jobs SET state = 'saved' where state = 'to_open';"
        cr.execute(query)

    def load_job(self, cr, uid, id):
        """

        :param cr:
        :param uid:
        :param id:
        :return:
        """
        job_row = self.browse(cr, uid, id)
        return {
            'id':job_row.id,
            'name':job_row.name,
            'description':job_row.description,
            'state': job_row.state,
            'relations':job_row.relations,
            'connections':job_row.connections,
            'nodos':job_row.nodos,
            'type':job_row.type,
            'args':job_row.args
        }

    def have_start(self, cr, uid, job_connection):
        """
        Exist an start node in job_connection
        :param cr: current row database pointer.
        :param uid: user logged.
        :param job_connection: job connection.
        :return: True or False.
        """
        start = job_connection[0]
        splits = start.split('-')
        return splits[0] == 'start'

    def drop_ocurrences(self, string):
        """
        Drop ocurrences in string
        :param string: string to clean.
        :return: string cleaned.
        """
        temp_list = []
        stringg = ""
        ultimo_nodo = ['None']
        for index, item in enumerate(string.split('|')):
            if item != ultimo_nodo[0]:
                ultimo_nodo = []
                ultimo_nodo.append(item)
                temp_list.append(item)
                if index == 0:
                    stringg += item
                else:
                    stringg += "|" + item
        return stringg

    def set_job_format(self, cr, uid, string):
        """
        Get job connections formatted
        :param cr: current row database pointer.
        :param uid: user logged.
        :param string: job connections.
        :return: job connection.
        """
        relation = str(string)
        relation = relation.split('[')
        relation = relation[1].split(']')
        relation = relation[0]
        relation = relation.replace("'", "")
        relation = relation.replace(" ", "")
        relation = relation.replace(",", "|")
        relation = self.drop_ocurrences(relation)
        final_list = []
        for i in relation.split('|'):
            final_list.append(i)
        return final_list

    def save_job_in_cron(self, cr, uid, job_name, job_connection):
        """
        Save job values in ir.cron module
        :param cr: current row database pointer.
        :param uid: user logged.
        :param job_name: job name.
        :param job_connection: job connection.
        :return: transformation ids.
        """
        log_file = open(tmp_path + job_name + ".log", "a")
        if not job_connection:
            return _logger.error("Must specify a job connection")
        relations_formatted = self.set_job_format(cr, uid, job_connection)
        datas = {}

        if not self.have_start(cr, uid, relations_formatted):
            log_file.write(str(datetime.datetime.today()) + " Must specify the start params for execute the job \n")
            _logger.error(str(datetime.datetime.today()) + " Must specify the start params for execute the job")
        else:
            for job in relations_formatted:
                datas = self.get_nodes_datas(cr, uid, datas, job, log_file)
            if datas != None:
                args = "(" + str(datas['transf_id']) + ",)"
                self.update_cron_row(cr, uid, job_name, int(datas['cron_id']), args, log_file)
                log_file.write(str(datetime.datetime.today()) + " Saving job: " + job_name + " \n")
                log_file.close()
                return datas['transf_id']
            else:
                log_file.write(str(datetime.datetime.today()) + " No datas in Job: " + job_name + " \n")
                log_file.close()

    def get_transformation_name(self, cr, uid, tid):
        """
        Get transformation name
        :param cr: current row database pointer.
        :param uid: user logged.
        :param tid: transformation id.
        :return: transformation name.
        """
        query = 'SELECT name from df_bi_etl_tool_transformation WHERE id = '+ tid

        cr.execute(query)

        return cr.fetchone()[0]

    def execute_job(self,cr, uid, job_id):
        """
        Execute job
        :param cr: current row database pointer.
        :param uid: user logged.
        :param job_id: job id.
        :return: False if error exists.
        """
        start_time = time.time()

        job = self.browse(cr,uid,job_id)

        args = job.args

        name = job.name

        try:
            os.remove(tmp_path + name + ".log")
        except:
            logging.info("No LogFile in system")

        log = df_bi_etl_tool_logs(name)

        if args:

            args = args.split('[')[1]

            args = args.split(']')[0]

            args = args.split(',')

            list_args = []

            obj = self.pool.get('df.bi.etl.tool.transformation')

            for a in args:

                list_args.append(a)

            try:

                log.msg("Executing job "+name)

                log.msg("We have " + str(len(list_args)) + " transformations to execute")

                for i in list_args:

                    result = obj.execute_brewery_transformation(cr, uid, int(i), log=log, start_time=start_time)

                    if result != True:

                        log.msg("Error executing transformation <span style='cursor:pointer;color:blue;'>"+ str(self.get_transformation_name(cr,uid,i)) +"</span>")

                        return False

                    else:

                        log.setLevel('sep')

                        log.msg("Transformation <span style='cursor:pointer;color:blue;'>"+ str(self.get_transformation_name(cr,uid,i)) +"</span> executed successfully")

                        log.setLevel('info')

                log.msg("Finishing job " + name)

            except Exception,e:

                logging.error(e)

                log.setLevel('error')

                log.msg(str(e))

                return False

            log.close()

        else:

            log.msg("Empty nodes for Job --> " + name)

            log.close()

            return False

    def update_cron_row(self, cr, uid, job_name, cron_id, args, log_file):
        """
        Update job values in model ir.cron
        :param cr: current row database pointer.
        :param uid: user logged.
        :param job_name: job name.
        :param cron_id: cron id.
        :param args: arguments.
        :param log_file: log file.
        :return: writing in log file.
        """
        log_file.write(str(datetime.datetime.today()) + " Getting arguments--->: " + str(args) + " \n")
        try:
            self.pool.get('ir.cron').write(cr, uid, [int(cron_id)],
                {
                    'name': job_name,
                    'numbercall':-1,
                    'function': 'main_execute',
                    'args': args,
                    'model': 'df.bi.etl.tool.transformation',
                    })
            _logger.info(" Update cron row: " + str(cron_id) + "  succesfully")
            return log_file.write(str(datetime.datetime.today()) + " Update cron row: " + str(cron_id) + "  succesfully \n")
        except:
            _logger.error(" Error!! updatind cron row: " + str(cron_id))
            return log_file.write(str(datetime.datetime.today()) + " Error!! updatind cron row: " + str(cron_id) + " \n")

    def get_job_args(self, cr, uid, job_id):
        """
        Get job arguments.
        :param cr: current row database pointer.
        :param uid: user logged.
        :param job_id: job id.
        :return: job arguments.
        """
        job = self.pool.get('df.bi.etl.tool.jobs')
        job_row = job.browse(cr, uid, job_id)
        cron_id = job_row.cron_id
        cron = self.pool.get('ir.cron')
        cron_row = cron.browse(cr, uid, cron_id)
        args = cron_row.args
        result = []
        args = args.replace("(", "")
        args = args.replace(")", "")
        for i in args.split(','):
            if i:
                result.append(i)
        return result

    def get_nodes_datas(self, cr, uid, datas, node, log_file):
        """
        Get nodes datas
        :param cr: current row database pointer.
        :param uid: user logged.
        :param datas: datas.
        :param node: node.
        :param log_file: log file.
        :return: datas.
        """
        if not len(node.split('-')) > 1:
            return _logger.error("No datas in node: " + str(node))

        splits = node.split('-')

        typee = splits[0]
        id = int(splits[1])
        temp_list = []
        if typee == 'start':
            datas['cron_id'] = id
            return datas
        elif typee == 'transf':
            temp_list = []
            node_transf = self.pool.get('df.bi.etl.tool.node.transf')
            node_transf_row = node_transf.browse(cr, uid, id)
            if datas != None:
                if datas.has_key('transf_id'):
                    temp_list = datas['transf_id']
                    temp_list.append(int(node_transf_row.transf_id))
                    datas['transf_id'] = temp_list
                    temp_list = []
                else:
                    datas['transf_id'] = [int(node_transf_row.transf_id)]
                return datas
            else:
                pass
        elif typee == 'job':
            node_job = self.pool.get('df.bi.etl.tool.node.job')
            node_job_row = node_job.browse(cr, uid, id)
            args = self.get_job_args(cr, uid, int(node_job_row.job_id))
            if datas != None:

                if datas.has_key('transf_id'):
                    temp_list = datas['transf_id']
                    datas['transf_id'] = temp_list + args
                    temp_list = []
                else:
                    datas['transf_id'] = args
                return datas

            else:
                pass
        else:
            log_file.write(str(datetime.datetime.today()) + " Unknow model: " + str(typee) + " \n")

    def delete_element(self, cr, uid, idt):
        """
        Delete element from database
        :param cr: Current row database pointer
        :param uid: User logged
        :param idt: Given id to get the element
        """
        try:
            self.unlink(cr, uid, int(idt))
        except:
            _logger.info(idt)

df_bi_etl_tool_jobs()

class df_bi_etl_tool_load_transform_interface(osv.osv):
    _name = "df.bi.etl.tool.load.transform.interface"
    _description = "Transformation"
    _columns = {
        'name': fields.many2one('df.bi.etl.tool.transformation', 'Transformation', required=True, ondelete='cascade'),
        }

    def load_transformation(self, cr, uid, name_transf):
        """

        :param cr:
        :param uid:
        :param name_transf:
        :return:
        """
        query = "select id, name, description, relations from df_bi_etl_tool_transformation where id = " + str(name_transf) + " ;"
        cr.execute(query)
        transf = cr.fetchall()
        return transf

df_bi_etl_tool_load_transform_interface()

class df_bi_etl_tool_logs(object):

    def __init__(self, filename, level = None):

        self.filename = open(tempfile.tempdir + "/" + filename + ".log", 'a')

        self.level = level

        if not level:

            self.level = 'info'

        self.style = self.colors()[self.level]

    converted = time.localtime()

    def setLevel(self, level):

        self.level = level

        self.style = self.colors()[self.level]

    def colors(self):

        return {
            'error': 'style="color:red;margin: 1px 1px 1px 1px;font-family: Ubuntu,Helvetica,sans-serif;font-size:12px;word-spacing: 0.2em;"',
            'info': 'style="color:blue;padding: 1px 1px 1px 1px;font-family: Ubuntu,Helvetica,sans-serif;font-size:12px;word-spacing: 0.2em;"',
            'sep': 'style="color:green;padding: 1px 1px 1px 1px;font-family: Ubuntu,Helvetica,sans-serif;font-size:12px;word-spacing: 0.2em;"',
        }

    def msg(self, msg):

        t = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

        self.filename.write("<span " + self.style + "> " + str(t) + " " + str(msg) + "</span>\n")

    def close(self):

        self.filename.close()

class df_bi_etl_tool_printer:
    def __init__(self,text=None,codif='utf-8'):
        self.text = text
        self.codif = codif

    def area_expose_cb(self, area, event):
        self.style = self.area.get_style()
        self.gc = self.style.fg_gc[gtk.STATE_NORMAL]
        self.draw_text()
        return True

    def do_print(self):
        try:
            print_op = gtk.PrintOperation()
            print_op.set_n_pages(1)
            print_op.connect("draw_page", self.print_text)
            res = print_op.run(gtk.PRINT_OPERATION_ACTION_PRINT_DIALOG, None)
        except:
            logging.info("You need to install the following python modules: pygtk,gtk.\
                         Try sudo apt-get install pygtk gtk")

    def draw_text(self):
        self.pangolayout = self.area.create_pango_layout("")
        self.format_text()
        self.area.window.draw_layout(self.gc, 10, 10, self.pangolayout)
        return

    def print_text(self, operation=None, context=None, page_nr=None):
        self.pangolayout = context.create_pango_layout()
        self.format_text()
        cairo_context = context.get_cairo_context()
        cairo_context.show_layout(self.pangolayout)
        return

    def format_text(self):
        self.pangolayout.set_text(unicode(self.text, self.codif))


'''Fin Herramienta ETL'''
