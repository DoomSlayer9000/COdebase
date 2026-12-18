import psycopg2
import sqlalchemy
import time
import tools
from osv import osv
from osv import fields,osv
import netsvc
from openerp.osv.osv import object_proxy
from tools.translate import _
import collections
import cubes
from collections import OrderedDict
from df_olap_engine.olap_engine import engine
from df_olap_engine.graph_engine import graph
from df_olap_engine.cache_engine import Cache
import re
from sqlalchemy import create_engine
import openerp.sql_db as sql_db
import openerp



class df_bi_fact_database(osv.osv):
    _name = "df.bi.fact.database"
    _description = "Databases"

        

    def _connection_get(self,cr,uid,ids,field_name,arg,context = {}):
        """
            Return a connection string url needed by SQL Alchemy. Exemple:
            'postgres://carlos:carlos@localhost:5432/mydatabase'
        """
        res = {}
        for obj in self.browse(cr,uid,ids,context):
            res[obj.id] = '%s://%s:%s@%s:%d/%s' % (obj.type,obj.db_login,obj.db_password,obj.db_host,obj.db_port,obj.db_name)
        return res
         

    def test_connection(self,cr,uid,ids,context = {}):
        try:
            self_obj = self.browse(cr,uid,ids,context)
            for obj in self_obj:
                host = obj.db_host
                port = obj.db_port
                db_name = obj.db_name
                user = obj.db_login
                password = obj.db_password
                type = obj.type
                if type == 'postgres':
                    tdb = psycopg2.connect('host=%s port=%s dbname=%s user=%s password=%s' % (host,port,db_name,user,password))
#                elif type == 'mysql':
#                    try:
#                        import MySQLdb
#                        tdb = MySQLdb.connect(host = host,port = port,db = db,user = user,passwd = passwd)
#
#                    except Exception,e:
#                        raise osv.except_osv('Error (MySQLdb) : ',e)
#                elif type == 'oracle':
#                    try:
#                        import cx_Oracle
#                        tdb = cx_Oracle.connect(user,password,host)
#
#                    except Exception,e:
#                        raise osv.except_osv('Error (cx_Oracle) : ',e)

        except Exception,e:
            raise osv.except_osv(_('Error'),_('Unable to connect to the database'))

        return {
                    
            'type': 'ir.actions.act_window',
            'name': _('Conection'),
            'view_mode': 'form',
            'res_model' : 'df.bi.fact.database.message',
            'view_type' : 'form',
            'target' : 'new',
            'width':'50'
            
        }

    _columns = {
        'name': fields.char('Fact name',size = 64,required = True),
        'db_name': fields.char('Database name',size = 64,required = True , help = "Name of the database to be used for analysis."),
        'db_login': fields.char('Database login',size = 64,required = True, help = "Login for the database name specified."),
        'db_password': fields.char('Database password',size = 64,required = True, help = "Password for the login."),
        'db_host': fields.char('Database host',size = 64,required = True , help= "Give hostname to make connection to the database."),
        'db_port': fields.integer('Database port',required = True, help = " Port to be used in connection."),
        'type': fields.selection([('postgres','PostgreSQL' )],'Database type',required = True ),
        'connection_type': fields.selection([('port','Port' )],'Connection type',required = True ),
        'connection_url': fields.function(_connection_get,method = True,type = 'char',string = 'Connection URL',size = 128 ),
        'table_ids': fields.one2many('df.bi.database.tables','fact_database_id','Tables',readonly = True)
    }
    _defaults = {
        'type': lambda * args: 'postgres',
        'connection_type': lambda * args: 'port',
        'db_host': lambda * args: 'localhost',
        'db_name': lambda * args: 'datamart_example',
        'db_port': lambda * args: 5432,
    }
    def checkcode(self, cr, uid, ids):
        for objeto in self.browse(cr, uid, ids):
            if objeto.db_name:
                if re.match("^([a-zA-Z0-9])+([\w])*$", objeto.db_name):
                    return True
                return False
    def update_vals(self, cr, uid, ids): 
        config = openerp.tools.config
        db_host = config['db_host'] or 'localhost'
        db_port = config['db_port'] or '5432'
        db_name = cr.dbname
        self.write(cr,uid,ids,{'db_name':db_name,'db_login':config['db_user'],'db_password':config['db_password'],
                               'db_host':db_host,'db_port':db_port})

          
    _constraints = [(checkcode,'The field has or starts with invalid characters', ['db_name'])]       
    
    _sql_constraints = [
         ('fact_database_name_uniq', 'unique(name)', 'The name must be unique per fact database!'),          
        ]      
        
df_bi_fact_database()



class df_bi_database_tables(osv.osv):
    _name = "df.bi.database.tables"
    _description = "Tables"
    _columns = {
        'table_db_name': fields.char('Table Name', size = 64,required = True, help="The name should not contain spaces or strange characters."),
        'name': fields.char('End-User Name',size = 64,required = True),
        'columns': fields.one2many('df.bi.database.columns','table_id','Columns',readonly=True,ondelete = 'cascade'),
        'fact_database_id': fields.many2one('df.bi.fact.database','Database Id',ondelete = 'cascade',required = True),
        'hide': fields.boolean('Hidden',required = True),
        'db_schema': fields.char('DB Schema', size = 64,required = True)
        
    }
    
    def checkcode(self, cr, uid, ids):
        for objeto in self.browse(cr, uid, ids):
            if objeto.table_db_name:
                if re.match("^([a-zA-Z0-9])+([\w])*$", objeto.table_db_name):
                    return True
                return False
            
    def check_unique_name(self, cr, uid, ids):
        for objeto in self.browse(cr, uid, ids):
            names = self.search(cr,uid,[('name','=',objeto.name),('fact_database_id.id','=',objeto.fact_database_id.id)])
            if len(names) > 1:
                return False
            return True
    def check_unique_table_db_name(self, cr, uid, ids):
        for objeto in self.browse(cr, uid, ids):
            names = self.search(cr,uid,[('table_db_name','=',objeto.table_db_name),('fact_database_id.id','=',objeto.fact_database_id.id)])
            if len(names) > 1:
                return False
            return True
        
        
    _constraints = [(checkcode,'The field has or starts with invalid characters', ['table_db_name']),
                    (check_unique_name,'The name must be unique in this database!',['name']),
                    (check_unique_table_db_name,'The table name must be unique in this database!',['table_db_name'])]

    _defaults = {
        'hide': lambda * args: False,
        'db_schema': 'public'
    }
    def check_references(self,cr,uid,vals,context):
        
        database = self.pool.get('df.bi.fact.database')
        database_obj = database.browse(cr,uid,vals['fact_database_id'])
        try:
            host = database_obj.db_host and "host=%s" % database_obj.db_host or ''
            port = database_obj.db_port and "port=%s" % database_obj.db_port or ''
            name = database_obj.db_name and "dbname=%s" % database_obj.db_name or ''
            user = database_obj.db_login and "user=%s" % database_obj.db_login or ''
            password = database_obj.db_password and "password=%s" % database_obj.db_password or ''
            database_obj.test_connection()
            tdb = psycopg2.connect('%s %s %s %s %s' % (host,port,name,user,password))
            cr_db = tdb.cursor()
        except Exception,e:
            raise osv.except_osv(_('Unable to connect with database to check reference.'),_('Check database connection.'))
        #Check if table exist
        query = "SELECT tablename FROM pg_tables WHERE tablename='%s' and schemaname='%s';" % (vals['table_db_name'],vals['db_schema'])
        try:
            cr_db.execute(query)
        except Exception,e:
            if e.pgcode == '42501':
                raise osv.except_osv(_('Insufficient privileges to read in table %s or in schema %s.') % (vals['table_db_name'],vals['db_schema']),_('Grant read privileges to %s user for table %s and schema %s.') % (vals['table_db_name'],vals['db_schema']))
            else:
                raise osv.except_osv(_('An error ocurred while read metadata for table %s or in schema %s.') % (vals['table_db_name'],vals['db_schema']),_('The error code is %s.') % e.pgcode)
        schemas_object = cr_db.fetchall()
        if(not schemas_object):
            raise osv.except_osv(_('The table %s does not exist in this schema of this database.') % (vals['table_db_name']),_('Unable to create the reference.'))
        
        
    def create(self, cr, uid, vals, context=None):
        context= context or {};
        self.check_references(cr, uid, vals, context)
        return super(df_bi_database_tables,self).create(cr, uid, vals, 
                                                            context)        
            
    def name_get(self,cr,uid,ids,context = {}):
        result = []
        for t in self.browse(cr,uid,ids,context):
            if t.name <> t.table_db_name:
                result.append((t.id,t.name + ' (' + t.table_db_name + ')'))
            else:
                result.append((t.id,t.name))
        return result

    def show_col_view(self,cr,uid,ids,context = {}):
        ids_cols = self.pool.get('df.bi.database.columns').search(cr,uid,([('table_id','=',ids[0])]))
        id = self.pool.get('ir.ui.view').search(cr,uid,([('name','=','df.bi.database.columns.tree')]),context = {})[0]
        return {
            'domain': "[('id','in', [" + ','.join(map(str,ids_cols)) + "])]",
            'name': 'Database Columns',
            'view_type': 'form',
            'view_mode': 'tree',
            'res_model': 'df.bi.database.columns',
            'views': [(id,'tree'),(False,'form')],
            'type': 'ir.actions.act_window',
        }
    def hide_show_table(self,cr,uid,ids,context={}):
        
        tables = self.browse(cr,uid,ids)
        for table in tables:
            if(table.hide):
                self.show_table(cr, uid, ids, context)
            else:
                self.hide_table(cr, uid, ids, context)

    def hide_table(self,cr,uid,ids,context = {}):
        # To hide all the related columns also
        columns_obj = self.pool.get('df.bi.database.columns')
        for id in ids:
             self.write(cr,uid,id,{'hide':True})
             ids_cols = columns_obj.search(cr,uid,([('table_id.id','=',id)]))
             columns_obj.write(cr,uid,ids_cols,{'hide':True})
        return {}

    def show_table(self,cr,uid,ids,context = {}):
        # To show or unhide all the columns also
        columns_obj = self.pool.get('df.bi.database.columns')
        for id in ids:
             self.write(cr,uid,id,{'hide':False})
             ids_cols = columns_obj.search(cr,uid,([('table_id.id','=',id)]))
             columns_obj.write(cr,uid,ids_cols,{'hide':False})
        return {}
df_bi_database_tables()

class df_bi_database_columns(osv.osv):
    _name = "df.bi.database.columns"
    _description = "Columns"
    datatypes = {
        'timestamp': 'TimeStamp without Time Zone',
        'timestampz': 'TimeStamp with Time Zone',
        'numeric': 'Numeric',
        'int': 'Integer',
        'float8': 'Double Precesion',
        'varchar': 'Character Varying',
        'bool': 'Boolean',
        'bytea':'Byte A',
        'int2':'Small Integer',
        'int4':'Integer',
        'int8':'Big Integer',
        'text':'Text',
        'date':'Date',
        'time': 'TimeStamp without Time Zone',
        'number':'NUMBER',
        'bpchar': 'Character Varying',
    }
    def _datatypes_get(self,*args,**argv):
        return self.datatypes.items()
    _columns = {
        'column_db_name': fields.char('Column DB Name',size = 64,required = True),
        'name': fields.char('Column Name',size = 64,required = True),
        'table_id': fields.many2one('df.bi.database.tables','Table Id',select = True,required = True,help="Parent Table",ondelete = 'cascade'),
        'primary_key': fields.boolean('Primary Key'),
        'type': fields.selection(_datatypes_get,'Type',size = 64,required = True),
        'hide': fields.boolean('Hidden'),
        'esquema_padre': fields.related('table_id', 'db_schema', string="Schema from parent table", type="char", size= 64, store =True)
    }
    _defaults = {
        'hide': lambda * args: False,
        'primary_key': lambda * args: False,
    }
    def checkcode(self, cr, uid, ids):
        for objeto in self.browse(cr, uid, ids):
            if objeto.column_db_name:
                if re.match("^([a-zA-Z0-9])+([\w])*$", objeto.column_db_name):
                    return True
                return False
            
    def check_unique_name(self, cr, uid, ids):
        for objeto in self.browse(cr, uid, ids):
            names = self.search(cr,uid,[('name','=',objeto.name),('table_id.id','=',objeto.table_id.id)])
            if len(names) > 1:
                return False
            return True
            
    def check_unique_column_db_name(self, cr, uid, ids):
        for objeto in self.browse(cr, uid, ids):
            names = self.search(cr,uid,[('column_db_name','=',objeto.column_db_name),('table_id.id','=',objeto.table_id.id)])
            if len(names) > 1:
                return False
            return True
        
        
    _constraints = [(checkcode,'The field has or starts with invalid characters', ['column_db_name']),
                    (check_unique_name,'The name must be unique in this table!',['name']),
                    (check_unique_column_db_name,'The column name must be unique in this table!',['table_db_name'])]
    
    def check_references(self,cr,uid,vals,context):
        
        table = self.pool.get('df.bi.database.tables')
        table_obj = table.browse(cr,uid,vals['table_id'])
        vals_to_pass = {}
        vals_to_pass['fact_database_id'] = table_obj.fact_database_id.id
        vals_to_pass['table_db_name'] = table_obj.table_db_name
        vals_to_pass['db_schema'] = table_obj.db_schema
        table.check_references(cr,uid,vals_to_pass,context)
        
        database = self.pool.get('df.bi.fact.database')
        database_obj = database.browse(cr,uid,table_obj.fact_database_id.id)
        try:
            host = database_obj.db_host and "host=%s" % database_obj.db_host or ''
            port = database_obj.db_port and "port=%s" % database_obj.db_port or ''
            name = database_obj.db_name and "dbname=%s" % database_obj.db_name or ''
            user = database_obj.db_login and "user=%s" % database_obj.db_login or ''
            password = database_obj.db_password and "password=%s" % database_obj.db_password or ''
            database_obj.test_connection()
            tdb = psycopg2.connect('%s %s %s %s %s' % (host,port,name,user,password))
            cr_db = tdb.cursor()
        except Exception,e:
            raise osv.except_osv(_('Unable to connect with database to check reference.'),_('Check database connection.'))
        #Check if table exist
        query = '''
            SELECT attname,pg_type.typname::varchar
            FROM   pg_attribute inner join pg_type on atttypid = oid
            inner join pg_class on pg_attribute.attrelid = pg_class.oid
            inner join pg_namespace on pg_class.relnamespace = pg_namespace.oid
            where pg_class.relname = '%s' and pg_namespace.nspname = '%s'
            and attnum > 0
            AND    NOT attisdropped
            ORDER  BY attnum;
        ''' % (table_obj.name,table_obj.db_schema)
        try:
            cr_db.execute(query)
        except Exception,e:
            if e.pgcode == '42501':
                raise osv.except_osv(_('Insufficient privileges to read in table %s or in schema %s.') % (table_obj.name,table_obj.db_schema),_('Grant read privileges to %s user for table %s and schema %s.') % (table_obj.name,table_obj.db_schema))
            else:
                raise osv.except_osv(_('An error ocurred while read metadata for table %s or in schema %s.') % (table_obj.name,table_obj.db_schema),_('The error code is %s.') % e.pgcode)
        schemas_object = cr_db.fetchall()
        if(not schemas_object):
            raise osv.except_osv(_('The column %s does not exist in the table %s of this database.') % (vals['column_db_name'],table_obj.name),_('Unable to create the reference.'))
        
        
    def create(self, cr, uid, vals, context=None):
        context= context or {};
        self.check_references(cr, uid, vals, context)
        return super(df_bi_database_columns,self).create(cr, uid, vals, 
                                                            context)      
    def name_get(self,cr,uid,ids,context = {}):
        result = []
        for t in self.browse(cr,uid,ids,context):
            if t.name <> t.column_db_name:
                result.append((t.id,t.table_id.table_db_name + ' (' + t.name + ')'))
            else:
                result.append((t.id,t.table_id.table_db_name + ' (' + t.name + ')'))
        return result
    
    def hide_show_column(self,cr,uid,ids,context={}):
        
        columns = self.browse(cr,uid,ids)
        for column in columns:
            if(column.hide):
                self.show_col(cr, uid, ids, context)
            else:
                self.hide_col(cr, uid, ids, context)

    def hide_col(self,cr,uid,ids,context = {}):
        for id in ids:
             self.write(cr,uid,id,{'hide':True})
        return {}

    def show_col(self,cr,uid,ids,context = {}):
        for id in ids:
             self.write(cr,uid,id,{'hide':False})
        return {}
    
    
#    def fields_view_get(self, cr, uid, view_id=None, view_type='form', context=None, toolbar=False, submenu=False):
#        res = super(df_bi_database_columns, self).fields_view_get(cr, uid, view_id, view_type, context, toolbar=toolbar, submenu=submenu)
#        
#        new_field = self.pool.get('df.bi.database.tables').
#        
#        res['fields'] = ''.join() 
#        #res['arch']
#                
#        ###your modification in the view
#        ###result['fields'] will give you the fields. modify it if needed
#        ###result['arch'] will give you the xml architecture. modify it if needed
#        #return result
    
df_bi_database_columns()

class df_bi_schema(osv.osv):
    _name = "df.bi.schema"
    _description = "Schema"

    def get_schemas(self,cr,uid):

        esquemas_ids = self.search(cr,uid,[])
        esquemas = self.browse(cr,uid, esquemas_ids)
        esquemas_nombre=[]
        for e in esquemas:
            esquemas_nombre.append(e.name)
        return esquemas_nombre
    
    def get_menus_ids(self, cr, uid):
        """
        This function get the of each menu for go to them.
        :param cr: database cursor.
        :param uid: current user id.
        :return: ids from menu associated to the module.
        """
        context = None
        models_data = self.pool.get('ir.model.data')
        
        ids_menu = models_data.search(cr, uid, [('name','=','view_df_bi_cube_form')],context)[0]
        cube_xml = models_data.browse(cr, uid, ids_menu, context).res_id
        
        ids_menu = models_data.search(cr, uid, [('name','=','view_df_bi_level_form')],context)[0]
        level_xml = models_data.browse(cr, uid, ids_menu, context).res_id
        
        return {
            'df.bi.cube': cube_xml,
            'df.bi.level': level_xml,            
        }
        
    _columns = {
        'name': fields.char('Schema name',size = 64,required = True),
        'note': fields.text('Schema description' ),
        'cube_ids': fields.one2many('df.bi.cube','schema_id','Cubes'),
        'database_id': fields.many2one('df.bi.fact.database','Database Connection',required = True,ondelete="cascade"),

    }
      
    _sql_constraints = [
         ('schema_name_uniq', 'unique(name)', 'The name must be unique per schema!'),          
        ]
    

    def get_tree(self,cr,uid):
        
        context={}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang']= user.context_lang
        
        schema = self.pool.get('df.bi.schema')
        schema_ids = schema.search(cr,uid,[])
        schemas = schema.browse(cr,uid, schema_ids)
        data = "<li id='schemas'><a href='#'>"+_("Schemas")+"</a><div id ='schemas_add' clic = 'esq_add'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><ul>"
        for s in schemas:
            data += "<li id='schema_"+s.name+"'><a href='#'>" + s.name +" </a><div id='ed-container'><div class='edit_schema'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><div class='delete_schema'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div></div><ul>"
            cube = self.pool.get('df.bi.cube')
            cube_ids = cube.search(cr,uid,[('schema_id.name', '=',s.name)])
            cubes = cube.browse(cr,uid, cube_ids)
            data += "<li id='cubes' numerical_id = '"+str(s.id)+"'><a href='#'>"+ _("Cubes") + "</a><div id ='cube_add' clic = 'cub_add' class = 'cube_add--"+ s.name +"' >&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><ul>"
            for c in cubes:
                data += "<li id='cube_"+str(c.id)+"' numerical_id = '"+str(s.id)+'_'+str(c.id)+"'><a href='#'>" + c.name +"</a><div id='ed-container'><div class='edit_cube'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><div class='delete_cube'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div></div><ul>"

                data += "<li id='dimensions' numerical_id='"+str(s.id)+'_'+str(c.id)+"'><a href='#'>"+_("Dimensions") + "</a><div id ='dimension_add' clic = 'dim_add' class = 'dimension_add--"+ str(c.id)+"'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><ul>"
                
                dimension_usage = self.pool.get('df.bi.dimension.usage')
                dimension_usage_ids = dimension_usage.search(cr,uid,[('cube_id.id', '=',c.id)])
                dimension_usages = dimension_usage.browse(cr,uid, dimension_usage_ids)
                for d_u in dimension_usages:
                    d = d_u.dimension
                    data += "<li id='dimension_"+str(d_u.id)+"' numerical_id='"+str(s.id)+'_'+str(c.id)+'_'+str(d_u.dimension.id)+"'><a href='#'>"+d.name+"</a><div id='ed-container'><div class='edit_dimension'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><div class='delete_dimension'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div></div><ul>"
                    hierarchy = self.pool.get('df.bi.hierarchy')
                    hierarchy_ids = hierarchy.search(cr,uid,[('dimension_id.id', '=',d.id)])
                    hierarchys = hierarchy.browse(cr,uid, hierarchy_ids)
                    data += "<li id='hierarchys' numerical_id='"+str(s.id)+'_'+str(c.id)+'_'+str(d_u.dimension.id)+"'><a href='#'>"+_("Hierarchys") +"</a><div clic = 'jerarq_add'  id ='hierarchys_add' class = 'jerarq_add--"+ str(d.id)+"'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><ul>"
                    for h in hierarchys:
                        data += "<li id='hierarchy_"+str(h.id)+"' numerical_id='"+str(s.id)+'_'+str(c.id)+'_'+str(d_u.dimension.id)+'_'+str(h.id)+"'><a href='#'>"+h.name+"</a><div id='ed-container'><div class='edit_hierarchy'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><div class='delete_hierarchy'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div></div><ul>"
                        level = self.pool.get('df.bi.level')
                        level_ids = level.search(cr,uid,[('hierarchy_id.id', '=',h.id)])
                        levels = level.browse(cr,uid, level_ids)
                        data += "<li id='levels' numerical_id='"+str(s.id)+'_'+str(c.id)+'_'+str(d_u.dimension.id)+'_'+str(h.id)+"'><a href='#'>"+_("Levels")+"</a><div id ='level_add' clic = 'level_add' class = 'level_add--"+ str(h.id)+"'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><ul>"
                        for l in levels:
                            data += "<li id='level_"+str(l.id)+"' numerical_id='"+str(s.id)+'_'+str(c.id)+'_'+str(d_u.dimension.id)+'_'+str(h.id)+'_'+str(l.id)+"'><a href='#'>"+l.label+"</a><div id='ed-container'><div class='edit_level'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><div class='delete_level'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div></div>"
                            data += "</li>"
                        data += "</ul></li>"
                        data += "</ul></li>"
                    data += "</ul></li>"
                    data += "</ul></li>"
                data += "</ul></li>"

                data += "<li id='measures_cd' numerical_id='"+str(s.id)+'_'+str(c.id)+"'><a href='#'>"+_("Measures")+"</a><div id ='measure_add' clic = 'meas_add' class = 'meas_add--"+ str(c.id)+"'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><ul>"

                measure = self.pool.get('df.bi.measure')
                measure_ids = measure.search(cr,uid,[('cube_id.id', '=',c.id)])
                measures = measure.browse(cr,uid, measure_ids)
                for m in measures:
                    data += "<li class='file' id='measure_"+str(m.id)+"' numerical_id='measure_"+str(s.id)+'_'+str(c.id)+'_'+str(m.id)+"'><a href='#'>"+m.name+"</a><div id='ed-container'><div class='edit_measure'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div><div class='delete_measure'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</div></div><ul>"
                    data += "</ul></li>"
                data += "</ul></li>"
                data += "</ul></li>"
            data += "</ul></li>"
            data += "</ul></li>"
        data += "</ul></li>"
        return data

    def re_paint_tree(self,cr,uid):
        self.get_tree(cr, uid);

    def modify_schema(self,cr,uid, schema_name):
        schema = self.pool.get('df.bi.schema')
        schema_ids = schema.search(cr,uid,[])
        schemas = schema.browse(cr,uid, schema_ids)
        for s in schemas:
            if(s.name == schema_name):
                return s.id

    def delete_schema(self,cr,uid, schema_name):
        schema = self.pool.get('df.bi.schema')
        schema_ids = schema.search(cr,uid,[])
        schemas = schema.browse(cr,uid, schema_ids)
        for s in schemas:
            if(s.name == schema_name):
                self.unlink(cr, uid, s.id)
    
    def create_model(self,cr,uid,schema_name,cube_name):
        
        try:
            cube = self.pool.get('df.bi.cube')
            cube_ids = cube.search(cr,uid,[('schema_id.name','=',schema_name),('name','=',cube_name)])
            cube_object = cube.browse(cr,uid, cube_ids[0])
            
            model = {
            "cubes": [],
            "dimensions": []
            }
            mappings = {}
            dimension_usage = self.pool.get('df.bi.dimension.usage')
            dimensions_usage_ids = dimension_usage.search(cr,uid,[('cube_id.id','=',cube_object.id)])
            dimensions_usage = dimension_usage.browse(cr,uid,dimensions_usage_ids)
            
            for du in dimensions_usage:
                
                d = du.dimension
                
                dim_temp = {}
                dim_temp['name'] = d.name
                dim_temp['hierarchies'] = []
                dim_temp['levels'] = []
                for hierarchy in d.hierarchy_ids:
                    #if(hierarchy.default):
                    #    dim_temp['default_hierarchy_name'] = hierarchy.name
                    hierarcy_temp = {}
                    hierarcy_temp['name'] = hierarchy.name
                    hierarcy_temp['levels'] = []
                    for level in hierarchy.level_ids:
                        level_temp = {}
                        level_temp['name'] = level.name
                        level_temp['label'] = level.label
                        if(level.label_attribute):
                            level_temp['label_attribute'] = level.label_attribute
                        level_temp['attributes'] = []
                        for attr in level.attribute:
                            attribute = {}
                            attribute['name'] = attr.name
                            if(attr.order):
                                attribute['order'] = attr.order
                            level_temp['attributes'].append(attribute)
                            if(attr.columns):
                                mappings[d.name + '.' + attr.name] = OrderedDict({'schema':attr.columns.table_id.db_schema,'table':attr.columns.table_id.table_db_name , 'column': attr.columns.column_db_name})
                        hierarcy_temp['levels'].append(level.name)
                        dim_temp['levels'].append(level_temp)
                    dim_temp['hierarchies'].append(hierarcy_temp)
                model['dimensions'].append(dim_temp)
            
            cube_temp = {}
            cube_temp['name'] = cube_object.name
            cube_temp['fact'] = cube_object.fact_table.name
            cube_temp['measures'] = []
            for measure in cube_object.measure_ids:
                agg = []
                agg.append(measure.agregator)
                cube_temp['measures'].append({"name":measure.name,"aggregations":agg})
                mappings[measure.name] = measure.value_column.table_id.table_db_name + '.' + measure.value_column.column_db_name
            cube_temp['dimensions'] = []
            cube_temp['joins'] = []
            for dimension_usage in cube_object.dimension_ids:
                dimension_object = dimension_usage.dimension
                cube_temp['dimensions'].append(dimension_object.name)
                if(dimension_object.table.id != cube_object.fact_table.id):
                    join_temp = {}
                    join_temp['master'] = OrderedDict({'schema':cube_object.fact_table.db_schema,'table':cube_object.fact_table.table_db_name , 'column': dimension_usage.foreign_key.column_db_name})
                    
                    #join_temp['master'] = cube.fact_table.name +'.'+ dimension_usage.foreign_key.name
                    
                    join_temp['detail'] = OrderedDict({'schema':dimension_object.table.db_schema,'table':dimension_object.table.table_db_name,'column': dimension_object.primary_key.column_db_name})
                    #join_temp['detail'] = dimension_object.table.name +'.'+ dimension_object.primary_key.name
                    cube_temp['joins'].append(join_temp)
            cube_temp['mappings'] = mappings
            model['cubes'].append(cube_temp)
            
            #######Other information
            model['schema_name'] = schema_name
            model['cube_name'] = cube_name
            model['connection_url'] = cube_object.schema_id.database_id.connection_url
            model['db_schema'] = cube_object.fact_table.db_schema
            
            return model
        
        except:
            return None
    
    #def __init__(self,cr,uid):
    #    
    #    osv.osv.__init__(self,cr,uid)
    #    self.engine_object = engine()
          
        
    def request(self,cr,uid,rows,columns,filters,measures,cube_name,schema_name,type):
        
        try:
            context={}
            user_pool = self.pool.get('res.users')
            user = user_pool.browse(cr,uid, uid, context=context)
            context['lang']= user.context_lang
            
            database = self.pool.get('df.bi.fact.database')
            schema_id = self.search(cr,uid,[("name","=",schema_name)])
            schema_object = self.browse(cr,uid,schema_id[0])
            ids = []
            ids.append(schema_object.database_id.id)
            if(not database.test_connection(cr,uid,ids)):
                return None
            
            engine_object = self.get_engine(cr,uid,schema_name, cube_name)
            if(not engine_object):
                return None
            rows,columns,measures = self.normalize_attrs(cr, uid, [r['numerical_id'] for r in rows], [c['numerical_id'] for c in columns], [m['numerical_id'] for m in measures])
            data = engine_object.request(rows,columns,self.manage_filters(cr, uid, filters),measures)
            if(type == "table"):
                return data[-1]
            else:
                graph_object = graph(data[:-1])
                column_offset = len(columns)
                if(measures):
                    column_offset = column_offset + 1
                rows_offset = len(rows)
                return graph_object.request(column_offset,rows_offset,type)
        except Exception,e:
            #raise osv.except_osv(_('Error'),_('Check cube configuration or database conection'))
            raise osv.except_osv(_('Error'),_(str(e)))
        
    def get_engine(self,cr,uid,schema_name,cube_name):
        
        model = self.create_model(cr,uid,schema_name,cube_name)
        if(not model):
            return None
        engine_object = engine(model)
        return engine_object 
    
    
    def manage_filters(self,cr,uid,filters):
        
        level_filter = self.pool.get('df.bi.level.filter')
        return [level_filter.browse(cr,uid,int(id)) for id in filters]
        
        
    def clean_cache(self,cr,uid):
        cache = Cache()
        return cache.flush()
    def normalize_attrs(self,cr,uid,rows,columns,measures):
        
        obj_dimension = self.pool.get('df.bi.dimension')
        obj_hierarchy = self.pool.get('df.bi.hierarchy')
        obj_level = self.pool.get('df.bi.level')
        obj_measure = self.pool.get('df.bi.measure')
        result_rows = []
        result_columns = []
        result_measures = []
        for row in rows:
            temp = str(row).split('_')
            level = obj_level.browse(cr,uid,int(temp[-1]))
            hierarchy = obj_hierarchy.browse(cr,uid,int(temp[-2]))
            dimension = obj_dimension.browse(cr,uid,int(temp[-3]))
            result_rows.append(dimension.name+"."+hierarchy.name+"."+level.name)
        for column in columns:
            temp = str(column).split('_')
            level = obj_level.browse(cr,uid,int(temp[-1]))
            hierarchy = obj_hierarchy.browse(cr,uid,int(temp[-2]))
            dimension = obj_dimension.browse(cr,uid,int(temp[-3]))
            result_columns.append(dimension.name+"."+hierarchy.name+"."+level.name)
        for measure in measures:
            temp = str(measure).split('_')
            measure = obj_measure.browse(cr,uid,int(temp[-1]))
            result_measures.append(measure.name)
        return result_rows,result_columns,result_measures
df_bi_schema()

class df_bi_cube(osv.osv):
    _name = "df.bi.cube"
    _description = "Cube"

    param1 = 0
    param2 = 0
    
    def on_change_schema(self, cr, uid, ids, schema):

        if schema:

            domain = {}

            values = {"fact_table":False}

            obj_schema = self.pool.get('df.bi.schema')

            schemas = obj_schema.browse(cr,uid, schema)

            tables = [s.id for s in schemas.database_id.table_ids]

            domain['fact_table'] = [('id', 'in',tables),('hide', '=', False)]

            return {'value':values,'domain':domain}
        return
    

    def set_schema(self,cr,uid, param = "", context = {}):
        global param1   
        global param2    
        
        flag = False
        try:
            param2           
        except:
            flag = True 
        
        param1 = param   
#        if param1 is False:     
        if isinstance(param1, dict):
            #schema_ids = self.pool.get('df.bi.schema').search(cr, uid, [])
            #schema_tipo = self.pool.get('df.bi.schema').browse(cr,uid, schema_ids)
            schema = self.pool.get('df.bi.schema')  
            schema_ids = schema.search(cr,uid,[])          
            schema_tipo = schema.browse(cr,uid, schema_ids)
            try:
                param2
            except:                
                return False            
            else:
                for s in schema_tipo:
                    if s.name == param2: 
                        param = s.id
                        if flag == False:
                            param2 = None  
                        #self.probando(cr, uid, param, context)                
                        return s.id
        else:
            param2 = param1            
            if context and context.has_key('schema_id'):            
                return context['schema_id']
            else:
                schema = self.pool.get('df.bi.schema')  
                schema_ids = schema.search(cr,uid,[])          
                schema_tipo = schema.browse(cr,uid, schema_ids)
                for s in schema_tipo:
                    if s.name == param2:  
                        param = s.id                                          
                        return s.id
            
            

    def modify_cube(self,cr,uid, cube_id):
        cube = self.pool.get('df.bi.cube')
        cube_ids = cube.search(cr,uid,[])
        cubes = cube.browse(cr,uid, cube_ids)
        for c in cubes:
            if(str(c.id) == cube_id):
                return c.id
            

    def delete_cube(self,cr,uid, cube_id):
        cube = self.pool.get('df.bi.cube')
        cube_ids = cube.search(cr,uid,[])
        cubes = cube.browse(cr,uid, cube_ids)
        for c in cubes:
            if(str(c.id) == cube_id):
                self.unlink(cr, uid, c.id)



    def get_cube(self,cr,uid):

        cube_ids = self.search(cr,uid,[])
        cube = self.browse(cr,uid, cube_ids)
        cube_nombre=[]
        for e in cube:
            cube_nombre.append(e.name)
        return cube_nombre

    

    def delete_schema(self,cr,uid, schema_name):
        schema = self.pool.get('df.bi.schema')
        schema_ids = schema.search(cr,uid,[])
        schemas = schema.browse(cr,uid, schema_ids)
        for s in schemas:
            if(s.name == schema_name):
                self.unlink(cr, uid, s.id)



    def pintar(self,cr,uid):
        return "cube"

    _columns = {
        'name': fields.char('Cube name',size = 64,required = True),
        'schema_id': fields.many2one('df.bi.schema','Schema',required = True,ondelete="cascade"),
        'dimension_ids': fields.one2many('df.bi.dimension.usage','cube_id','Dimension Usages', readonly = True),
        'measure_ids': fields.one2many('df.bi.measure','cube_id','Measures',readonly = True),
        'fact_table': fields.many2one('df.bi.database.tables', 'Fact Table' ,required = True,ondelete="cascade")

    }
    _defaults = {
                 'schema_id':set_schema
                 }
    _sql_constraints = [
         ('cube_name_uniq', 'unique(name)', 'The name must be unique per cube!'),          
        ]  
    
    
    def get_tree(self,cr,uid,schema_name,cube_name):
        
        context={}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang']= user.context_lang
        
        schema = self.pool.get('df.bi.schema')
        schema_id = schema.search(cr,uid,[('name','=',schema_name)])
        schema_object = schema.browse(cr,uid,schema_id[0])
        cube_ids = self.search(cr,uid,[('schema_id.name','=',schema_object.name),('name','=',cube_name)])
        cube = self.browse(cr,uid, cube_ids[0])
        dimension_usage = self.pool.get('df.bi.dimension.usage')
        dimension_usage_ids = dimension_usage.search(cr,uid,[('cube_id.id', '=',cube.id)]) 
        dimension_usages = dimension_usage.browse(cr,uid, dimension_usage_ids)
        data = "<ul>"
        for d in dimension_usages:
            data += "<li class=\"no-icon\" rel='dimmension' id='dimension_"+d.dimension.name.replace(" ","_")+"'><a href='#'>"+d.dimension.name+"</a><ul>"
            hierarchy = self.pool.get('df.bi.hierarchy')
            hierarchy_ids = hierarchy.search(cr,uid,[('dimension_id.id', '=',d.dimension.id)])
            hierarchys = hierarchy.browse(cr,uid, hierarchy_ids)
            for h in hierarchys:

                if len(hierarchys) > 1 and len(h.level_ids) > 1:
                    data += "<li class=\"no-icon\" rel='hierarchy' id='hierarchy_"+h.name.replace(" ","_")+"'><a href='#'>"+h.name+"</a><ul>"
                levels = h.level_ids
                for l in levels:
                    # TODO: Test level names with spaces
                    if l.attribute:
                        level_name = (d.dimension.name+"_"+h.name+"_"+l.name).replace(" ","_")
                        data += "<li rel='level' id='level_"+level_name+"' numerical_id='"+str(schema_object.id)+'_'+str(cube.id)+'_'+str(d.dimension.id)+'_'+str(h.id)+'_'+str(l.id)+"' ><a href='#'>"+l.label+"</a></li>"
                if len(hierarchys) > 1 and len(h.level_ids) > 1:
                    data += "</ul></li>"
            data += "</ul></li>"
        data += "<li class=\"no-icon\" rel='measure_container' id='measures'><a href='#'>"
        translated_measure = _('Measures')
        data += translated_measure
        data += "</a><ul>"
        measure = self.pool.get('df.bi.measure')
        measure_ids = measure.search(cr,uid,[('cube_id.id', '=',cube.id)])
        measures = measure.browse(cr,uid, measure_ids)
        for m in measures:
            measure_name = m.name.replace(" ","_")
            data += "<li rel='measure' id='measure_"+measure_name+"' numerical_id='"+str(schema_object.id)+'_'+str(cube.id)+'_'+str(m.id)+"'><a href='#'>"+m.name+"</a></li>"
        data += "</ul></li></ul>"
        return data
    
df_bi_cube()


class df_bi_dimension_usage(osv.osv):
    _name = "df.bi.dimension.usage"
    _description = "Dimension Usage"
    
    param1 = 0
    param2 = 0

    def onChangeCube(self, cr, uid, ids, cube):

        if cube:

            domain = {}

            values = {}

            obj_cube = self.pool.get('df.bi.cube')

            cube_ids = obj_cube.search(cr,uid,[('id', '=',cube)])

            cubes = obj_cube.browse(cr,uid, cube_ids)

            table = cubes[0].fact_table.id

            values['foreign_key'] = False

            domain['foreign_key'] = [('table_id', '=',table),('hide', '=', False)]

            return {'value':values,'domain':domain}
        return

    def set_cube(self,cr,uid, param, context = {}):
        global param1   
        global param2
        
        flag = False
        try:
            param2           
        except:
            flag = True
                 
        param1 = param        
        if isinstance(param1, dict):
            cube = self.pool.get('df.bi.cube')  
            cube_ids = cube.search(cr,uid,[])          
            cube_tipo = cube.browse(cr,uid, cube_ids)
            try:
                param2
            except:      
                return False            
            else:
                for c in cube_tipo:
                    if str(c.id) == param2:  
                        param = c.id  
                        if flag == False:
                            param2 = None 
                        #self.probando(cr, uid, param, context)                
                        return c.id                    
        else:
            param2 = param1
            if context and context.has_key('cube_id'):
                return context['cube_id']
            else:                
                cube = self.pool.get('df.bi.cube')  
                cube_ids = cube.search(cr,uid,[])          
                cube_tipo = cube.browse(cr,uid, cube_ids)
                for c in cube_tipo:
                    if str(c.id) == param2:  
                        param = c.id  
                        #self.probando(cr, uid, param, context)                
                        return c.id
    
    _columns = {
        'name': fields.char('Usage name',size = 64,required = True),
        'cube_id': fields.many2one('df.bi.cube','Cube',required = True,ondelete="cascade"),       
        #'hierarchy_ids': fields.one2many('df.bi.hierarchy','dimension_id','Hierarchies'),
        #'joins': fields.many2one('df.bi.joins' ,'Joins')
        'foreign_key': fields.many2one('df.bi.database.columns', 'Foreign Key',required = True,ondelete="cascade"),
        'dimension': fields.many2one('df.bi.dimension', 'Dimension',required = True,ondelete="cascade")
    }
    _defaults = {
                'cube_id': set_cube
                }
    
    _sql_constraints = [
         ('dimension_usage_name_uniq', 'unique(name)', 'The name must be unique per usage!'),
         ('dimension_cube_uniq','unique(cube_id,dimension)','This dimension already has a reference in this cube.')          
        ]   
    def delete_dimension_usage(self,cr,uid, dimension_usage_id):
        du = self.pool.get('df.bi.dimension.usage')
        du_ids = du.search(cr,uid,[])
        dus = du.browse(cr,uid, du_ids)
        for d in dus:
            if(str(d.id) == dimension_usage_id):
                self.unlink(cr, uid, d.id)
                print d.id
        #self.unlink(cr, uid, dimension_usage_id)

df_bi_dimension_usage()

class df_bi_dimension(osv.osv):
    _name = "df.bi.dimension"
    _description = "Dimension"

    def onChangeTable(self, cr, uid, ids, table):

        if table:
            domain = {}

            value = {}

            domain['primary_key'] = [('table_id', '=',table),('hide','=',False)]

            value['primary_key'] = False

            return {'domain':domain,'value':value}
        return

    _columns = {
                'name': fields.char('Dimension name',size = 64,required = True),
                'table': fields.many2one('df.bi.database.tables', 'Table',required = True,ondelete="cascade"),
                'primary_key': fields.many2one('df.bi.database.columns', 'Primary Key',required = True,ondelete="cascade"),
                'hierarchy_ids': fields.one2many('df.bi.hierarchy','dimension_id','Hierarchies', readonly = True),
                'dimension_usages_ids': fields.one2many('df.bi.dimension.usage','dimension','Usages'),
                               
    
                }
    
    _sql_constraints = [
         ('dimension_name_uniq', 'unique(name)', 'The name must be unique per dimension!'),          
        ] 
    param1 = 0
    param2 = 0
    
    def set_usage(self,cr,uid, param, context = {}):
        global param1   
        global param2    
        
        flag = False
        try:
            param2           
        except:
            flag = True
         
        param1 = param        
        if isinstance(param1, dict):
            usage = self.pool.get('df.bi.dimension.usage')  
            usage_ids = usage.search(cr,uid,[])          
            usage_tipo = usage.browse(cr,uid, usage_ids)
            try:
                param2
            except:                
                return False            
            else:
                for u in usage_tipo:
                    if u.name == param2:  
                        param = u.id  
                        if flag == False:
                            param2 = None
                        #self.probando(cr, uid, param, context)                
                        return u.id
        else:
            param2 = param1
            if context and context.has_key('usages'):
                return context['usages']
            else:                
                usage = self.pool.get('df.bi.dimension.usage')  
                usage_ids = usage.search(cr,uid,[])          
                usage_tipo = usage.browse(cr,uid, usage_ids)
                for u in usage_tipo:
                    if u.name == param2:  
                        param = u.id  
                        #self.probando(cr, uid, param, context)                
                        return u.id
            
            
            
        
    
    def get_dimension(self,cr,uid):
        
        dimension_ids = self.search(cr,uid,[])
        dimension = self.browse(cr,uid, dimension_ids)
        dimension_nombre=[]
        for e in dimension:
            dimension_nombre.append(e.name)
        return dimension_nombre
    
df_bi_dimension()


class df_bi_hierarchy(osv.osv):
    _name = "df.bi.hierarchy"
    _description = "Hierarchy"
    _order = "id"

    def modify_hierarchy(self,cr,uid, hierarchy_id):
        hierarchy = self.pool.get('df.bi.hierarchy')
        hierarchy_ids = hierarchy.search(cr,uid,[])
        hierarchys = hierarchy.browse(cr,uid, hierarchy_ids)
        for h in hierarchys:
            if(str(h.id) == hierarchy_id):
                return h.id

    def delete_hierarchy(self,cr,uid, hierarchy_id):
        hierarchy = self.pool.get('df.bi.hierarchy')
        hierarchy_ids = hierarchy.search(cr,uid,[])
        hierarchys = hierarchy.browse(cr,uid, hierarchy_ids)
        for h in hierarchys:
            if(str(h.id) == hierarchy_id):
                self.unlink(cr, uid, h.id)
    
    def get_hierarchy(self,cr,uid):
       hierarchy_ids = self.search(cr,uid,[])
       hierarchy = self.browse(cr,uid, hierarchy_ids)
       hierarchy_nombre=[]
       for e in hierarchy:
           hierarchy_nombre.append(e.name)
       return hierarchy_nombre
    
    param1 = 0
    param2 = 0
    
    def set_dimension(self,cr,uid, param, context = {}):
        global param1   
        global param2  
        
        flag = False
        try:
            param2           
        except:
            flag = True
               
        param1 = param        
        if isinstance(param1, dict):
            dimension = self.pool.get('df.bi.dimension')  
            dimension_ids = dimension.search(cr,uid,[])          
            dimension_tipo = dimension.browse(cr,uid, dimension_ids)
            try:
                param2
            except:                
                return False            
            else:
                for s in dimension_tipo:
                    if str(s.id) == param2:  
                        param = s.id  
                        if flag == False:
                            param2 = None 
                        #self.probando(cr, uid, param, context)                
                        return s.id
        else:
            param2 = param1
            if context and context.has_key('dimension_id'):
                return context['dimension_id']
            else:
                dimension = self.pool.get('df.bi.dimension')  
                dimension_ids = dimension.search(cr,uid,[])          
                dimension_tipo = dimension.browse(cr,uid, dimension_ids)
                for s in dimension_tipo:
                    if str(s.id) == param2:  
                        param = s.id  
                        #self.probando(cr, uid, param, context)                
                        return s.id
    
    def _set_name(self,cr,uid,context = {}):
        if context and context.has_key('dimension_id'):
            dim_obj = self.pool.get('df.bi.dimension').browse(cr,uid,int(context['dimension_id']))
            return dim_obj.name
        return False

    def _hierarchy_get(self,*args,**argv):
        return self.hierarchy_type.items()

    _columns = {
        'name': fields.char('Hierarchy name',size = 64,required = True),
        'dimension_id': fields.many2one('df.bi.dimension','Dimension',required = True,ondelete="cascade"),
        'level_ids': fields.one2many('df.bi.level','hierarchy_id','Levels', readonly = True)
        
    }
    _sql_constraints = [
         ('hierarchy_name_uniq', 'unique(name)', 'The name must be unique per hierarchy!'),          
        ] 
    _defaults = {
                 
        'dimension_id':set_dimension,
        'name':_set_name
    }
df_bi_hierarchy()

class df_bi_level(osv.osv):
    _name = "df.bi.level"
    _description = "Level"
    _order = "id"

    def modify_level(self,cr,uid, level_id):
        level = self.pool.get('df.bi.level')
        level_ids = level.search(cr,uid,[])
        levels = level.browse(cr,uid, level_ids)
        for l in levels:
            if(str(l.id) == level_id):
                return l.id

    def delete_level(self,cr,uid, level_id):
        level = self.pool.get('df.bi.level')
        level_ids = level.search(cr,uid,[])
        levels = level.browse(cr,uid, level_ids)
        for l in levels:
            if(str(l.id) == level_id):
                self.unlink(cr, uid, l.id)


    def get_level(self,cr,uid):
       level_ids = self.search(cr,uid,[])
       level = self.browse(cr,uid, level_ids)
       level_nombre=[]
       for e in level:
           level_nombre.append(e.name)
       return level_nombre
    
    param1 = 0
    param2 = 0
    
    def set_hierarchy(self,cr,uid, param ,context = {}):
        global param1   
        global param2          
        flag = False
        try:
            param2           
        except:
            flag = True          
        param1 = param        
        if isinstance(param1, dict):
            jerarq = self.pool.get('df.bi.hierarchy')  
            jerarq_ids = jerarq.search(cr,uid,[])          
            jerarq_tipo = jerarq.browse(cr,uid, jerarq_ids)
            try:
                param2
            except:                
                return False            
            else:
                for s in jerarq_tipo:
                    if str(s.id) == param2:  
                        param = s.id  
                        if flag == False:
                            param2 = None 
                        #self.probando(cr, uid, param, context)                
                        return s.id
        else:
            param2 = param1
            if context and context.has_key('hierarchy_id'):            
                return context['hierarchy_id']
            else:
                jerarq = self.pool.get('df.bi.hierarchy')  
                jerarq_ids = jerarq.search(cr,uid,[])          
                jerarq_tipo = jerarq.browse(cr,uid, jerarq_ids)
                for s in jerarq_tipo:
                    if str(s.id) == param2:  
                        param = s.id  
                        #self.probando(cr, uid, param, context)                
                        return s.id
            
            
            jerarq = self.pool.get('df.bi.hierarchy')  
            jerarq_ids = jerarq.search(cr,uid,[])          
            jerarq_tipo = jerarq.browse(cr,uid, jerarq_ids)
            try:
                param2
            except:                
                return False            
            else:
                for s in jerarq_tipo:
                    if str(s.id) == param2:  
                        param = s.id  
                        #self.probando(cr, uid, param, context)                
                        return s.id

    def _set_name(self,cr,uid,context = {}):
        if context and context.has_key('hierarchy_id'):
            hier_obj = self.pool.get('df.bi.hierarchy').browse(cr,uid,int(context['hierarchy_id']))
            return hier_obj.name

    def onchange_column_name(self,cr,uid,ids,column,context = {}):
        if not column:
            return {}
        val = {}
        col = self.pool.get('df.bi.database.columns').browse(cr,uid,column)
        val['table_name'] = col.table_id.table_db_name
        val['column_id_name'] = col.column_db_name
        if (col.type == 'date'):
            val['type'] = 'date_year'
        return {'value':val}


    _columns = {
        'name': fields.char('Level name',size = 64,required = True),
        'label': fields.char('Label', size = 64,required = True),
        'label_attribute': fields.char('Label Attribute', size = 64,required = False),
        'hierarchy_id': fields.many2one('df.bi.hierarchy','Hierarchy',required = True,ondelete="cascade"),
        'attribute': fields.one2many('df.bi.attribute','level_id','Attribute', required = True)
    }
    
    def checkcode(self, cr, uid, ids):
        for objeto in self.browse(cr, uid, ids):
            if objeto.name:
                if re.match("^([a-zA-Z0-9])*([\w])*$", objeto.name):
                    return True
                return False
    def check_attribute_list(self, cr, uid, ids):
        for objeto in self.browse(cr, uid, ids):
            if objeto.attribute:
                return True
            return False
        
        
    _constraints = [(checkcode,'The field has or starts with invalid characters', ['name'])]
    #,\
     #               (check_attribute_list,'Attribute list should not be empty', ['attribute'])
    #
    #
    _sql_constraints = [
         ('level_name_uniq', 'unique(name)', 'The name must be unique per level!'),          
        ] 

    _defaults = {
        'hierarchy_id':set_hierarchy,
        'name':_set_name
    }
    
df_bi_level()

class df_bi_attribute(osv.osv):
    _name = "df.bi.attribute"
    _description = "Attributes"
    
    
    def set_level(self,cr,uid, context = {}):
        if context and context.has_key('level_id'):            
            return context['level_id']
    
    def on_change_level(self, cr, uid, ids, level,hierarchy_id = None):
        
        values = {}
        domain = {}
        if level:
            level_obj = self.pool.get('df.bi.level')
            level_ids = level_obj.search(cr,uid,[('id', '=',level)])
            levels = level_obj.browse(cr,uid, level_ids)
            hierachy = levels[0].hierarchy_id
            dimension = hierachy.dimension_id
            table = dimension.table
            domain['columns'] = [('table_id','=',table.id),('hide', '=', False)]
            values['columns'] = 0
            return {'values':values,'domain':domain}
        if hierarchy_id:
            hierarchy_obj = self.pool.get('df.bi.hierarchy')
            hierachy = hierarchy_obj.browse(cr,uid,hierarchy_id)
            dimension = hierachy.dimension_id
            table = dimension.table
            domain['columns'] = [('table_id','=',table.id),('hide', '=', False)]
            values['columns'] = False
            return {'values':values,'domain':domain}
        return
    
    _columns = {
                'name': fields.char('Name', size = 64, required = True),
                'order':fields.selection([('asc','ASC'),('desc','DESC')],'Order'),
                'columns': fields.many2one('df.bi.database.columns','Mappings',required = True,ondelete="cascade"),
                'level_id': fields.many2one('df.bi.level','Level',ondelete="cascade")
                }
    _defaults = {
        'level_id': lambda self, cr, uid, context: context.get('level_id', False),  
    }
       
    _sql_constraints = [
         ('attribute_name_uniq', 'unique(name)', 'The name must be unique per attribute!'),          
        ] 

class df_bi_measure(osv.osv):
    _name = "df.bi.measure"
    _description = "Measure"

    def get_measure(self,cr,uid):
       measure_ids = self.search(cr,uid,[])
       measure = self.browse(cr,uid, measure_ids)
       measure_nombre=[]
       for e in measure:
           measure_nombre.append(e.name)
       return measure_nombre

    def modify_measure(self,cr,uid, measure_id):
        measure = self.pool.get('df.bi.measure')
        measure_ids = measure.search(cr,uid,[])
        measures = measure.browse(cr,uid, measure_ids)
        for m in measures:
            if(str(m.id) == measure_id):
                return m.id

    def delete_measure(self,cr,uid, measure_id):
        measure = self.pool.get('df.bi.measure')
        measure_ids = measure.search(cr,uid,[])
        measures = measure.browse(cr,uid, measure_ids)
        for m in measures:
            if(str(m.id) == measure_id):
                self.unlink(cr, uid, m.id)


    param1 = 0
    param2 = 0
    
    def set_cube(self,cr,uid, param, context = {}):
        global param1   
        global param2  
        
        flag = False
        try:
            param2           
        except:
            flag = True
          
        param1 = param        
        if isinstance(param1, dict):
            cube = self.pool.get('df.bi.cube')  
            cube_ids = cube.search(cr,uid,[])          
            cube_tipo = cube.browse(cr,uid, cube_ids)
            try:
                param2
            except:                
                return False            
            else:
                for c in cube_tipo:
                    if str(c.id) == param2:  
                        param = c.id  
                        if flag == False:
                            param2 = None 
                        #self.probando(cr, uid, param, context)                
                        return c.id
        else:
            param2 = param1
            if context and context.has_key('cube_id'):
                return context['cube_id']
            else:                
                cube = self.pool.get('df.bi.cube')  
                cube_ids = cube.search(cr,uid,[])          
                cube_tipo = cube.browse(cr,uid, cube_ids)
                for c in cube_tipo:
                    if str(c.id) == param2:  
                        param = c.id  
                        #self.probando(cr, uid, param, context)                
                        return c.id
            
            
            


    def on_change_cube(self, cr, uid, ids, cube):

        if cube:

            domain = {}

            values = {}

            obj_cube = self.pool.get('df.bi.cube')

            cube_ids = obj_cube.search(cr,uid,[('id', '=',cube)])

            cubes = obj_cube.browse(cr,uid, cube_ids)

            table = cubes[0].fact_table.id

            values['value_column'] = 0

            domain['value_column'] = [('table_id', '=',table),('hide', '=', False)]

            return {'value':values,'domain':domain}
        return

    _columns = {
        'name': fields.char('Measure name',size = 64,required = True),
        'cube_id': fields.many2one('df.bi.cube','Cube',required = True,ondelete="cascade"),        
        'value_column': fields.many2one('df.bi.database.columns','Fact Table Column',required = True,ondelete="cascade"),
        'agregator': fields.selection([('sum','Sum'),('min','Min'),('max','Max'),('count','Count'),('avg','Avg'),\
                                       ('stddev','Stddev'),('variance','Variance')],'Agregator',required = True)
    }
    _defaults = {
        'agregator': lambda * args: 'sum',
        'cube_id':set_cube
    }
    
    _sql_constraints = [
         ('measure_name_uniq', 'unique(name)', 'The name must be unique per measure!'),          
        ] 
df_bi_measure()

class df_bi_level_filter(osv.osv):
    
    _name = 'df.bi.level.filter'
    _description = 'Level filter'
    _rec_name = 'level_name'
    def __init__(self,cr,uid):
        
        osv.osv.__init__(self,cr,uid)
        self.param1 = None
        self.param2 = None
        self.name_to_show = None
        
    def remove_filter(self,cr,uid,id):
        return self.unlink(cr,uid,id);
    
    def set_level(self,cr,uid,context={},level_id=None,hierarchy_id=None,dimension_id=None):
        
        if(self.param1 and not level_id and not hierarchy_id and not dimension_id):
            tmp = self.param1 
            self.param1 = None
            return tmp     
        level = self.pool.get('df.bi.level')  
        level_ids = level.search(cr,uid,[("id","=",level_id),("hierarchy_id.id","=",hierarchy_id),("hierarchy_id.dimension_id.id","=",dimension_id)])          
        level_tipo = level.browse(cr,uid,level_ids[0])        
        self.param1 = level_tipo.id
        self.param2 = level_tipo.id
        self.name_to_show = level_tipo.name
        return level_tipo.id

    
    def get_table(self,cr,uid,f_id,schema_name,cube_name):
        
        context={}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang']= user.context_lang
        
        ids = []
        schema = self.pool.get('df.bi.schema')
        engine_object = schema.get_engine(cr,uid,schema_name,cube_name)
        level = self.pool.get('df.bi.level')
        level_object = level.browse(cr,uid,self.param2)
        names,unique_names = engine_object.members(level_object.name,level_object.hierarchy_id.name,level_object.hierarchy_id.dimension_id.name);
        if(len(names)<=1):
           raise osv.except_osv(_("Level %s has none or only one members") % level_object.label,"") 
        table = "<table id='filter_table'><thead><tr><th>"+_("Name")+"</th><th>"+_("Unique Name")+"</th></tr></thead><tbody>"
        if(f_id):
            filter = self.pool.get('df.bi.level.filter')
            filter_object = filter.browse(cr,uid,f_id)
            uninque_names = [f.unique_name for f in filter_object.member_ids]
            for i in range(len(names)):
                if(unique_names[i] in uninque_names):
                    ids.append({'id':unique_names[i],'name':names[i]})
                    table += "<tr class='row_selected' id='"+unique_names[i]+"'><td>"+str(names[i])+"</td><td>"+str(unique_names[i])+"</td></tr>"
                else:
                    table += "<tr id='"+unique_names[i]+"'><td>"+str(names[i])+"</td><td>"+str(unique_names[i])+"</td></tr>"
        else:
            for i in range(len(names)):
                table += "<tr id='"+unique_names[i]+"'><td>"+str(names[i])+"</td><td>"+str(unique_names[i])+"</td></tr>"
        table += "</tbody></table>" 
        return table,ids
    
    def set_members(self,cr,uid,filter_id,member_names,action):
        
        cr.execute('DELETE FROM df_bi_level_member WHERE level_filter_id = '+str(filter_id)+' ;')
        member = self.pool.get('df.bi.level.member')
        for m in member_names :
            member.create(cr,uid,{'name':m['name'],'unique_name':m['id'],'level_filter_id':filter_id})
            
    def set_level_name(self,cr,uid,context={}):   
        
        return self.name_to_show
    
    def get_members(self,cr,uid,f_id):
        
        context={}
        user_pool = self.pool.get('res.users')
        user = user_pool.browse(cr,uid, uid, context=context)
        context['lang']= user.context_lang
        
        filter = self.browse(cr,uid,int(f_id))
        members= "<a id='tip_remove_botton_"+str(f_id)+"'>"+_('Remove')+"</a>"
        members+= "<ul>"
        for m in filter.member_ids:
            members+= "<li>"+ m.name + "</li>"
        members+= "</ul>"        
        return members,filter.action.title()
    
    _columns = {
        
        'level': fields.many2one('df.bi.level','Level',required = True,ondelete="cascade"),
        'level_name': fields.char('Level',size = 64,readonly=True),
        'action':fields.selection([('include','Include'),('exclude','Exclude')],'Action',required = True),
        'member_ids': fields.one2many('df.bi.level.member','level_filter_id','Members')
                
    }
    _defaults = {
        'level': set_level,
        'action':'include',
        'level_name': set_level_name
    }
    
df_bi_level_filter()  
class df_bi_level_member(osv.osv):
    
    _name = 'df.bi.level.member'
    _description = 'Level Member'
    
    _columns = {
                
        'unique_name': fields.char('Unique name',size = 64,required = True),
        'name': fields.char('Name',size = 64,required = True),
        'level_filter_id': fields.many2one('df.bi.level.filter','Level Filter',ondelete="cascade"),
                
    }
    
df_bi_level_member()

class df_bi_demo(osv.osv):
    
    _name = 'df.bi.demo'
    _table = 'h_orden_trabajo'
    _description = 'Demo table'
    _rec_name = 'id_orden_trabajo'
    
    _columns = {
                
        'id_orden_trabajo': fields.integer('id_orden_trabajo'),
        'importe_mano_obra': fields.float('importe_mano_obra'),
        'importe_materiales': fields.float('importe_materiales'),
        'importe_total': fields.float('importe_total'),
        'terminacion': fields.char('terminacion',size = 64),
        'tipo_trabajo': fields.char('tipo_trabajo',size = 64),
        'prioridad': fields.char('prioridad',size = 64),
        'causa_falla': fields.char('causa_falla',size = 64),
        'tipo_falla': fields.char('tipo_falla',size = 64),
        'equipo': fields.char('equipo',size = 64),
        'categoria_equipo': fields.char('categoria_equipo',size = 64),
        'id_fecha': fields.char('id_fecha',size = 64),
        
                
    }
    
df_bi_demo()

class df_bi_demo_fecha(osv.osv):
    
    _name = 'df.bi.demo.fecha'
    _table = 'dim_fecha'
    _description = 'Other Demo table'
    _rec_name = 'id_fecha'
    
    _columns = {

        'id_fecha': fields.char('id_fecha',size = 64),
        'fecha': fields.date('fecha'),
        'anno': fields.char('anno',size = 64),
        'mes': fields.char('mes',size = 64),
        'dia': fields.char('dia',size = 64),
        'mes_nombre': fields.char('mes_nombre',size = 64),
        'mes_nombre_corto': fields.char('mes_nombre_corto',size = 64),
        'dia_semana': fields.char('dia_semana',size = 64),
        'dia_semana_nombre': fields.char('dia_semana_nombre',size = 64),
        'dia_semana_nombre_corto': fields.char('dia_semana_nombre_corto',size = 64),
        'trimestre': fields.char('trimestre',size = 64),
        'trimestre_nombre': fields.char('trimestre_nombre',size = 64),
        'trimestre_nombre_corto': fields.char('trimestre_nombre_corto',size = 64),
        'semestre': fields.char('semestre',size = 64),
        'semestre_nombre': fields.char('semestre_nombre',size = 64),
        'semestre_nombre_corto': fields.char('semestre_nombre_corto',size = 64),
        'semana': fields.char('id_fecha',size = 64),
        
                
    }
df_bi_demo_fecha()
