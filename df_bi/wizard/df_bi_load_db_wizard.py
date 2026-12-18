from osv import osv
from osv import fields,osv
import pooler
import psycopg2
from tools.translate import _
import time

class df_bi_load_db_wizard(osv.osv_memory):
    _name = 'df.bi.load.db.wizard'

    def on_change_database_id(self, cr, uid, ids, database_id):

        if database_id:

            domain = {}

            values = {}

            obj_database = self.pool.get('df.bi.fact.database')

            database = obj_database.browse(cr,uid, database_id)

            values['schema_id'] = self.get_schemas(cr, uid, database)
            values['enabled'] = 1

            return {'value':values,'domain':domain}
        return
    
    def on_change_schema(self, cr, uid, ids, schema_id,database_id):
        
        #schema_id = 'public'
        if database_id and schema_id:
            
            if type(schema_id) == list:
                schema_id = schema_id[0]

            domain = {}

            values = {}
            
            obj_database = self.pool.get('df.bi.fact.database')

            database = obj_database.browse(cr,uid, database_id)
            
            table_obj = self.pool.get('df.bi.show.tables')
            table_ids = table_obj.search(cr,uid,[('database_id','=',database_id),('schema_name','=',schema_id)])
            table_browse = table_obj.browse(cr,uid,table_ids)
            tables_names = [t.name for t in table_browse]
            if database.type == 'postgres':
                try:
                    host = database.db_host and "host=%s" % database.db_host or ''
                    port = database.db_port and "port=%s" % database.db_port or ''
                    name = database.db_name and "dbname=%s" % database.db_name or ''
                    user = database.db_login and "user=%s" % database.db_login or ''
                    password = database.db_password and "password=%s" % database.db_password or ''
                    tdb = psycopg2.connect('%s %s %s %s %s' % (host,port,name,user,password))
                except Exception,e:
                    raise osv.except_osv(_('Error'),_('Unable to connect to the database'))
                cr_db = tdb.cursor()
                query = "SELECT tablename FROM pg_tables WHERE schemaname='%s';" % schema_id
                cr_db.execute(query)
                tables_object = cr_db.fetchall()
                for t in tables_object:
                    if(t[0] not in tables_names):
                        table_obj.create(cr,uid,{'name':t[0],'schema_name':schema_id,'database_id':database_id})

            return {'value':values,'domain':domain}
        return {'value':{'table_ids':[]},'domain':{}}
    
    def get_schemas(self, cr, uid, database):
        
        if database.type == 'postgres':
            try:
                host = database.db_host and "host=%s" % database.db_host or ''
                port = database.db_port and "port=%s" % database.db_port or ''
                name = database.db_name and "dbname=%s" % database.db_name or ''
                user = database.db_login and "user=%s" % database.db_login or ''
                password = database.db_password and "password=%s" % database.db_password or ''
                tdb = psycopg2.connect('%s %s %s %s %s' % (host,port,name,user,password))
            except Exception,e:
                raise osv.except_osv(_('Error'),_('Unable to connect to the database'))
            cr_db = tdb.cursor()
            query = "select nspname from pg_namespace where nspname not like 'pg_%' and nspname not in ('information_schema');"
            cr_db.execute(query)
            schemas_object = cr_db.fetchall()
            return [(s[0],s[0],True) for s in schemas_object]
        return []
    
    def get_all_schemas(self, cr, uid,context):
        
        database_obj = self.pool.get('df.bi.fact.database')
        database_ids = database_obj.search(cr,uid,[])
        databases = database_obj.browse(cr,uid,database_ids)
        schemas = []
        for database in databases:
            if database.type == 'postgres':
                try:
                    host = database.db_host and "host=%s" % database.db_host or ''
                    port = database.db_port and "port=%s" % database.db_port or ''
                    name = database.db_name and "dbname=%s" % database.db_name or ''
                    user = database.db_login and "user=%s" % database.db_login or ''
                    password = database.db_password and "password=%s" % database.db_password or ''
                    tdb = psycopg2.connect('%s %s %s %s %s' % (host,port,name,user,password))
                except Exception,e:
                    raise osv.except_osv(_('Error'),_('Unable to connect to the database'))
                cr_db = tdb.cursor()
                query = "select nspname from pg_namespace where nspname not like 'pg_%' and nspname not in ('information_schema');"
                cr_db.execute(query)
                schemas_object = cr_db.fetchall()
                schemas.extend([(s[0],s[0]) for s in schemas_object])
        return schemas
        
        
    _columns = {
        'schema_id':fields.selection(get_all_schemas,'Schema',required = True),
        'database_id':fields.many2one('df.bi.fact.database' ,'Database',size = 64,required = True),
        'table_ids':fields.one2many('df.bi.show.tables','database_id','Tables')
    }
    
    def show_tables(self,cr,uid,ids,context = None):
        
        obj = self.browse(cr,uid,ids[0])
        return {
                'view_type' : 'form',
                'view_mode' : 'tree',
                'res_model' : 'df.bi.show.tables',
                'type': 'ir.actions.act_window',
                'domain': [('database_id','=',obj.database_id.id),('schema_name','=',obj.schema_id)],
                'target' : 'new',
                'flags' : {
                        'search_view': True,
                        'sidebar' : False,
                        'views_switcher' : False,
                        'action_buttons' : True,
                        'pager': True
                    }
            }

    
    def action_cancel(self,cr,uid,ids,context = None):

        return {'type':'ir.actions.act_window_close' }

df_bi_load_db_wizard()

class df_bi_show_tables(osv.osv_memory):
    _name = 'df.bi.show.tables'    
        
    _columns = {
        'name':fields.char('Name',size=50,required = True),
        'schema_name':fields.char('Schema',size=50,required = True),
        'database_id':fields.many2one('df.bi.fact.database' ,'Database',size = 64,required = True),
    }
    
    def action_load(self,cr,uid,selected_ids):
            
            context={}
            user_pool = self.pool.get('res.users')
            user = user_pool.browse(cr,uid, uid, context=context)
            context['lang']= user.context_lang
            
            start_time = time.time()
            if not selected_ids:
                raise osv.except_osv(_('The selection can not be empty.'),_('Please, select at least one table from list.'))
            tables_to_show = self.browse(cr,uid,selected_ids)
            database = tables_to_show[0].database_id
            schema_name = tables_to_show[0].schema_name


            table_obj = self.pool.get('df.bi.database.tables')
            column_obj = self.pool.get('df.bi.database.columns')

            if database.type == 'postgres':
                try:
                    host = database.db_host and "host=%s" % database.db_host or ''
                    port = database.db_port and "port=%s" % database.db_port or ''
                    name = database.db_name and "dbname=%s" % database.db_name or ''
                    user = database.db_login and "user=%s" % database.db_login or ''
                    password = database.db_password and "password=%s" % database.db_password or ''
                    tdb = psycopg2.connect('%s %s %s %s %s' % (host,port,name,user,password))
                except Exception,e:
                    raise osv.except_osv(_('Error'),_('Unable to connect to the database'))
                cr_db = tdb.cursor()
            
            #get tables from this database
            tables_ids = table_obj.search(cr,uid,[('fact_database_id','=',database.id),('db_schema','=',schema_name)])
            tables = table_obj.browse(cr,uid,tables_ids)
            tables_dic ={}
            for table in tables:
                tables_dic[table.table_db_name] = table.id
                
            
            for table in tables_to_show:
                
                if table.name not in tables_dic.keys():
                    val = {
                        'fact_database_id':database.id,
                        'table_db_name':table.name,
                        'name':table.name,
                        'db_schema':schema_name
                    }
                    tables_dic[table.name] = table_obj.create(cr,uid,val)
                    query = '''
                        SELECT attname,pg_type.typname::varchar
                        FROM   pg_attribute inner join pg_type on atttypid = oid
                        inner join pg_class on pg_attribute.attrelid = pg_class.oid
                        inner join pg_namespace on pg_class.relnamespace = pg_namespace.oid
                        where pg_class.relname = '%s' and pg_namespace.nspname = '%s'
                        and attnum > 0
                        AND    NOT attisdropped
                        ORDER  BY attnum;
                    ''' % (table.name,schema_name)
                    try:
                        cr_db.execute(query)
                    except Exception,e:
                        if e.pgcode == '42501':
                            raise osv.except_osv(_('Insufficient privileges to read in table %s or in schema %s.') % (table.name,schema_name),_('Grant read privileges to %s user for table %s and schema %s.') % (table.name,schema_name))
                        else:
                            raise osv.except_osv(_('An error ocurred while read metadata for table %s or in schema %s.') % (table.name,schema_name),_('The error code is %s.') % e.pgcode)
                    for col in cr_db.fetchall():
                        val = {
                            'table_id': tables_dic[table.name],
                            'column_db_name': col[0],
                            'type': col[1],
                        }
                        val['name'] = col[0]
                        column_obj.create(cr,uid,val)
                else:
                    #get columns from this table
                    columns_ids = column_obj.search(cr,uid,[('table_id','=',tables_dic[table.name])])
                    columns = column_obj.browse(cr,uid,columns_ids)
                    columns_dic ={}
                    for column in columns:
                        columns_dic[column.column_db_name] = (column.id,column.type)
                    query = '''
                        SELECT attname,pg_type.typname::varchar
                        FROM   pg_attribute inner join pg_type on atttypid = oid
                        inner join pg_class on pg_attribute.attrelid = pg_class.oid
                        inner join pg_namespace on pg_class.relnamespace = pg_namespace.oid
                        where pg_class.relname = '%s' and pg_namespace.nspname = '%s'
                        and attnum > 0
                        AND    NOT attisdropped
                        ORDER  BY attnum;
                    ''' % (table.name,schema_name)
                    try:
                        cr_db.execute(query)
                    except Exception,e:
                        if e.pgcode == '42501':
                            raise osv.except_osv(_('Insufficient privileges to read in table %s or in schema %s') % (table.name,schema_name),_('Grant read privileges to %s user for table %s and schema %s') % (table.name,schema_name))
                        else:
                            raise osv.except_osv(_('An error ocurred while read metadata for table %s or in schema %s') % (table.name,schema_name),_('The error code is %s') % e.pgcode)
                    names_of_bd_columns = []
                    for col in cr_db.fetchall():
                        if col[0] in columns_dic.keys():
                            if col[1] != columns_dic[col[0]][1]:
                                column_obj.write(cr,uid,columns_dic[col[0]][0],{'type':col[1]})
                        else:
                            vals = {
                                    'column_db_name':col[0],
                                    'table_id':tables_dic[table.name],
                                    'type':col[1],
                                    'name':col[0]
                                    
                            }
                            column_obj.create(cr,uid,vals)
                        names_of_bd_columns.append(col[0])
                    for k in columns_dic.keys():
                        if k not in names_of_bd_columns:
                            column_obj.unlink(cr,uid,columns_dic[k][0])
                        
            end_time = time.time()
            print (end_time - start_time)
            return {'type':'ir.actions.act_window_close'}
