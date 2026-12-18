# -*-coding:utf-8-*-
# 2013.07.08 16:22:57 CDT
"""
Created on Jun 20, 2013

@author: Shaka
"""
from openerp.osv import fields
from openerp.osv.orm import BaseModel, except_orm
from openerp.osv.osv import osv
from openerp.osv.fields import boolean, integer, integer_big, char, text, date, datetime
import hashlib
from openerp import tools
from tools.translate import _
NON_EXTERNAL_COLUMNS = (boolean,
 integer,
 integer_big,
 char,
 text,
 fields.float,
 date,
 datetime,
 fields.time,
 fields.binary)
DEEP_HASHED_MODELS = map(lambda m: m.strip(), tools.config.options.get('deep_hashed_models', '').split(','))
HASHED_MODELS = map(lambda m: m.strip(), tools.config.options.get('hashed_models', '').split(','))

class CorruptedDataException(Exception):
    """
    A exception to be thrown when data has been modified through external sources
    """

    pass

class ExtendedModel(BaseModel):
    _register = False
    _transient = False
    
    def get_external_data_string(self, cr, uid, idx):
        result = ""
        _keys = filter(lambda x: self._columns[x].__class__ == fields.one2many, self._columns.keys())
        for xcol in sorted([self._columns[val] for val in _keys]):
            model_obj = self.pool.get(xcol._obj)
            id_list = model_obj.search(cr, uid, xcol._domain + [(xcol._fields_id, 'in', [idx])], limit=xcol._limit, context=None)
            id_string = '&'.join(map(str, id_list))
            result = "@".join((result, id_string))
        _keys = filter(lambda x: self._columns[x].__class__ == fields.many2many, self._columns.keys())
        for xcol in sorted([self._columns[val] for val in _keys]):
            tablx, local_id, dest_id = xcol._sql_names(self)
            query = "SELECT %s FROM %s WHERE %s = %s" % (dest_id, tablx, local_id, str(idx))
            cr.execute(query)
            id_list = [item[0] for item in cr.fetchall()]
            id_string = '&'.join(map(str, id_list))
            result = "@".join((result, id_string))
        
        return result

    def get_data_hash(self, cr, uid, idx):## -- Rolo cambio 
        query_columns = [ x for x in filter(lambda key: self._columns[key].__class__ in NON_EXTERNAL_COLUMNS and key !='_signature', self._columns.keys()) ]
        query_columns.sort()
        query = 'SELECT %s FROM %s WHERE id = %s' % (', '.join([ '"' + x + '"' for x in query_columns ]), self._table, idx)
        cr.execute(query)
        data = cr.fetchone()
        data_str = ''.join(map(str, data))
        if self._name in DEEP_HASHED_MODELS:
            external_str = self.get_external_data_string(cr, uid, idx)
            data_str = "|".join((data_str, external_str))
        hash_object = hashlib.sha512(data_str)
        return hash_object.hexdigest()

    def set_data_hash(self, cr, uid, idx):
        if self._name in HASHED_MODELS:
            hash_mark = self.get_data_hash(cr, uid, idx) ##-- Rolo cambio a _sign
            query = "UPDATE %s SET _signature = '%s' WHERE id = %s" % (self._table, hash_mark, idx)
            cr.execute(query)

    def check_data_hash(self, cr, uid, idx):
        if self._name not in HASHED_MODELS:
            return True
        if self._name in HASHED_MODELS:
            hash_mark = self.get_data_hash(cr, uid, idx)##-- Rolo cambio a _sign
            query = 'SELECT _signature FROM %s WHERE id = %s' % (self._table, idx)
            cr.execute(query)
            stored_mark = cr.fetchone()[0]
            return hash_mark == stored_mark
        return True
    
    def _check_concurrency(self, cr, ids, context):
        if not context:
            return
        if not (context.get(self.CONCURRENCY_CHECK_FIELD) and self._log_access):
            return
        user = int(context.get('current_user', 0))
        check_clause = "(id = %s AND %s != COALESCE(write_uid, create_uid, 0) AND NOT (COALESCE(write_date, create_date) IS NULL) AND %s < COALESCE(write_date, create_date))"
        for sub_ids in cr.split_for_in_conditions(ids):
            ids_to_check = []
            for id in sub_ids:
                id_ref = "%s,%s" % (self._name, id)
                update_date = context[self.CONCURRENCY_CHECK_FIELD].pop(id_ref, None)
                if update_date:
                    ids_to_check.extend([id, user, update_date])
            if not ids_to_check:
                continue
            query = "SELECT id FROM %s WHERE %s" % (self._table, " OR ".join([check_clause]*(len(ids_to_check)/3)))
            cr.execute(query, tuple(ids_to_check))
            res = cr.fetchone()
            if res:
                # mention the first one only to keep the error message readable
                raise except_orm('ConcurrencyException', _('A document was modified since you last viewed it (%s:%d)') % (self._description, res[0]))

    def create(self, cr, user, vals, context=None):
        result = super(ExtendedModel, self).create(cr, user, vals, context)
        self.set_data_hash(cr, user, result)
        return result

    def check_read_hash(self, cr, uid, ids, load='_classic_read'):
        if self._name not in HASHED_MODELS:
            return True
        if load != '_classic_read':
            return True
        id_list = [ids] if isinstance(ids, (int, long)) else ids
        for idx in id_list:
            if not self.check_data_hash(cr, uid, idx):
                raise CorruptedDataException('$Data for %s has been corrupted!!!' % (str(self._name) + ',' + str(idx)))


    def read(self, cr, user, ids, fields=None, context=None, load='_classic_read'):
        id_list = [ids] if isinstance(ids, (int, long)) else ids
        not_integers = filter(lambda x: not isinstance(x, (int, long)), id_list)
        if len(not_integers) > 0:
            return []
        self.check_read_hash(cr, user, ids, load)
        return super(ExtendedModel, self).read(cr, user, ids, fields, context, load)
    
    def unlink(self, cr, uid, ids, context=None):
        if not context:
            context = {}
        context['current_user'] = uid
        return super(ExtendedModel, self).unlink(cr, uid, ids, context)


    def write(self, cr, user, ids, vals, context=None):
        if not context:
            context = {}
        context['current_user'] = user
        result = super(ExtendedModel, self).write(cr, user, ids, vals, context)
        id_list = [ids] if isinstance(ids, (int, long)) else ids
        for idx in id_list:
            self.set_data_hash(cr, user, idx)
        return result

    def _get_current_db_time(self, cr, uid, ids, field_name, arg=None, context=None):
        res = {}.fromkeys(ids, None)
        query = "select (now() at time zone 'UTC')::timestamp"
        cr.execute(query)
        result = cr.fetchone()
        for obj in self.browse(cr, uid, ids, context=None):
            res[obj.id] = result[0]

        return res

    _columns = {
                'read_time_stamp': fields.function(_get_current_db_time, type='datetime', invisible=True),##-- Rolo cambio a _sign 
                '_signature': fields.char('Row security signature', size=128, invisible=True)
                }

    def __init__(self, pool, cr):
        if issubclass(self.__class__, ExtendedModel):
            self._columns.update(ExtendedModel._columns)
        super(ExtendedModel, self).__init__(pool, cr)


class df_extended_user(osv):
    _description = 'Extended user'
    _inherit = 'res.users'
    _name = 'res.users'
    _columns = {'session_id': fields.char('Session id', size=100),
                'last_login': fields.datetime('Latest time user was logged in', readonly=True)
                }

df_extended_user()
for _class in filter(lambda x: x != ExtendedModel, osv.__subclasses__()):  # @UndefinedVariable
    _bases = []
    for _base in _class.__bases__:
        _bases.append(_base)

    _bases.append(ExtendedModel)
    _class.__bases__ = tuple(_bases)
    _class()

import openerp
openerp.osv.osv.osv = ExtendedModel
