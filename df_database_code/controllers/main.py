# -*- coding: utf-8 -*-
import logging
import operator
import xmlrpclib

try:
    import xlwt
except ImportError:
    xlwt = None

import openerp.modules
from openerp.modules import db

_logger = logging.getLogger(__name__)

from openerp.addons.web import common
openerpweb = common.http

from openerp.addons.web.controllers.main import Database
_schema = logging.getLogger(__name__ + '.schema')
from openerp.osv.orm import BaseModel


def modify_create():

    @openerpweb.jsonrequest
    def create(self, req, fields):

        params = dict(map(operator.itemgetter('name', 'value'), fields))
        create_attrs = (
            params['super_admin_pwd'],
            params['db_name'],
            bool(params.get('demo_data')),
            params['db_lang'],
            params['create_admin_pwd']
        )

        MIN_VALUE = int(params['db_code'] + '0000001')
        MAX_VALUE = int(params['db_code'] + '9999999')

        def _create_table(self, cr):

            SEQUENCE_NAME = self._table + "_id_seq"
            sql = 'CREATE SEQUENCE ' + str(SEQUENCE_NAME) + ' INCREMENT 1 MINVALUE ' + str(MIN_VALUE) + ' MAXVALUE ' + str(MAX_VALUE) + ' START ' + str(MIN_VALUE)
            cr.execute(sql)

            sql = "CREATE TABLE " + self._table + " (id INTEGER NOT NULL DEFAULT nextval('" + SEQUENCE_NAME + "'), PRIMARY KEY(id)) WITHOUT OIDS" 
            cr.execute(sql)

            sql = "ALTER SEQUENCE " + SEQUENCE_NAME + " OWNED BY " + self._table + ".id" 
            cr.execute(sql)

            #cr.execute('CREATE TABLE "%s" (id SERIAL NOT NULL, PRIMARY KEY(id)) WITHOUT OIDS' % (self._table,))
            cr.execute(("COMMENT ON TABLE \"%s\" IS %%s" % self._table), (self._description,))
            _schema.debug("Table '%s': created", self._table)

        setattr(BaseModel, '_create_table', _create_table)

        def initialize(cr):
            """ Initialize a database with for the ORM.

            This executes base/base.sql, creates the ir_module_categories (taken
            from each module descriptor file), and creates the ir_module_module
            and ir_model_data entries.

            """
            f = openerp.modules.get_module_resource('base', 'base.sql')
            if not f:
                m = "File not found: 'base.sql' (provided by module 'base')."
                _logger.critical(m)
                raise IOError(m)
            base_sql_file = openerp.tools.misc.file_open(f)
            try:
                cr.execute(base_sql_file.read())
                cr.commit()
            finally:
                base_sql_file.close()

            # Modificar la secuencia de res_company
            sql = "ALTER SEQUENCE res_company_id_seq INCREMENT 1 MINVALUE " + str(MIN_VALUE) + " MAXVALUE " + str(MAX_VALUE) +  " START " + str(MIN_VALUE) + " RESTART " + str(MIN_VALUE)
            cr.execute(sql)
            
            # Modificar la secuencia de res_user
            sql = "ALTER SEQUENCE res_users_id_seq INCREMENT 1 MINVALUE " + str(MIN_VALUE) + " MAXVALUE " + str(MAX_VALUE) +  " START " + str(MIN_VALUE) + " RESTART " + str(MIN_VALUE)
            cr.execute(sql)
            

            for i in openerp.modules.get_modules():
                mod_path = openerp.modules.get_module_path(i)
                if not mod_path:
                    continue

                # This will raise an exception if no/unreadable descriptor file.
                info = openerp.modules.load_information_from_description_file(i)

                if not info:
                    continue
                categories = info['category'].split('/')
                category_id = db.create_categories(cr, categories)

                if info['installable']:
                    if info['auto_install'] and not info['depends']:
                        state = 'to install'
                    else:
                        state = 'uninstalled'
                else:
                    state = 'uninstallable'

                cr.execute('INSERT INTO ir_module_module \
                        (author, website, name, shortdesc, description, \
                            category_id, auto_install, state, certificate, web, license, complexity, application, icon, sequence) \
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id', (
                    info['author'],
                    info['website'], i, info['name'],
                    info['description'], category_id,
                    info['auto_install'], state, info['certificate'],
                    info['web'],
                    info['license'],
                    info['complexity'], info['application'], info['icon'],
                    info['sequence']))
                id = cr.fetchone()[0]
                cr.execute('INSERT INTO ir_model_data \
                    (name,model,module, res_id, noupdate) VALUES (%s,%s,%s,%s,%s)', (
                        'module_'+i, 'ir.module.module', 'base', id, True))
                dependencies = info['depends']
                for d in dependencies:
                    cr.execute('INSERT INTO ir_module_module_dependency \
                            (module_id,name) VALUES (%s, %s)', (id, d))
                cr.commit()

        setattr(db, 'initialize', initialize)

        try:
            return req.session.proxy("db").create(*create_attrs)
        except xmlrpclib.Fault, e:
            if e.faultCode and isinstance(e.faultCode, str)\
                and e.faultCode.split(':')[0] == 'AccessDenied':
                    return {'error': e.faultCode, 'title': 'Database creation error'}
            return {
                'error': "Could not create database '%s': %s" % (
                    params['db_name'], e.faultString),
                'title': 'Database creation error'
            }

    setattr(Database, 'create', create)

modify_create()
