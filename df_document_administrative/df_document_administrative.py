from osv import osv, fields
import csv
import os
import shutil
from tools.translate import _
import re
import openerp.tools as tools
from openerp import SUPERUSER_ID

def fix_simport_export_id_paths(fieldname):
    """
    Fixes the id fields in import and exports, and splits field paths
    on '/'.

    :param str fieldname: name of the field to import/export
    :return: split field name
    :rtype: list of str
    """
    fixed_db_id = re.sub(r'([^/])\.id', r'\1/.id', fieldname)
    fixed_external_id = re.sub(r'([^/]):id', r'\1/id', fixed_db_id)
    return fixed_external_id.split('/')


class df_document_administrative(osv.osv):
    _name = 'df.document.administrative'
    _description = 'Model to the administrative document'
    _inherit = 'ir.attachment'

    def export_data(self, cr, uid, ids, fields_to_export, context=None):
        """
        Export fields for selected objects

        :param cr: database cursor
        :param uid: current user id
        :param ids: list of ids
        :param fields_to_export: list of fields
        :param context: context arguments, like lang, time zone
        :rtype: dictionary with a *datas* matrix

        This method is used when exporting data via client menu

        """
        if context is None:
            context = {}
        cols = self._columns.copy()
        for f in self._inherit_fields:
            cols.update({f: self._inherit_fields[f][2]})
        fields_to_export = map(osv.orm.fix_import_export_id_paths, fields_to_export)
        datas = []
        for row in self.browse(cr, uid, ids, context):
            datas += self.__export_row(cr, uid, row, fields_to_export, context)
        return {'datas': datas}

    def __export_row(self, cr, uid, row, fields, context=None):
        if context is None:
            context = {}

        def check_type(field_type):
            if field_type == 'float':
                return 0.0
            elif field_type == 'integer':
                return 0
            elif field_type == 'boolean':
                return 'False'
            return ''

        def selection_field(in_field):
            col_obj = self.pool.get(in_field.keys()[0])
            if f[i] in col_obj._columns.keys():
                return  col_obj._columns[f[i]]
            elif f[i] in col_obj._inherits.keys():
                selection_field(col_obj._inherits)
            else:
                return False

        def _get_xml_id(self, cr, uid, r):
            model_data = self.pool.get('ir.model.data')
            data_ids = model_data.search(cr, uid, [('model', '=', r._table_name), ('res_id', '=', r['id'])])
            if len(data_ids):
                d = model_data.read(cr, uid, data_ids, ['name', 'module'])[0]
                if d['module']:
                    r = '%s.%s' % (d['module'], d['name'])
                else:
                    r = d['name']
            else:
                postfix = 0
                while True:
                    n = self._table+'_'+str(r['id']) + (postfix and ('_'+str(postfix)) or '' )
                    if not model_data.search(cr, uid, [('name', '=', n)]):
                        break
                    postfix += 1
                model_data.create(cr, SUPERUSER_ID, {
                    'name': n,
                    'model': self._name,
                    'res_id': r['id'],
                    'module': '__export__',
                })
                r = '__export__.'+n
            return r

        lines = []
        data = map(lambda x: '', range(len(fields)))
        done = []
        for fpos in range(len(fields)):
            f = fields[fpos]
            if f:
                r = row
                i = 0
                while i < len(f):
                    cols = False
                    if f[i] == '.id':
                        r = r['id']
                    elif f[i] == 'id':
                        r = _get_xml_id(self, cr, uid, r)
                    else:
                        r = r[f[i]]
                        # To display external name of selection field when its exported
                        if f[i] in self._columns.keys():
                            cols = self._columns[f[i]]
                        elif f[i] in self._inherit_fields.keys():
                            cols = selection_field(self._inherits)
                        if cols and cols._type == 'selection':
                            sel_list = cols.selection
                            if r and type(sel_list) == type([]):
                                r = [x[0] for x in sel_list if r==x[0]]
                                r = r and r[0] or False
                    if not r:
                        if f[i] in self._columns:
                            r = check_type(self._columns[f[i]]._type)
                        elif f[i] in self._inherit_fields:
                            r = check_type(self._inherit_fields[f[i]][2]._type)
                        data[fpos] = r or False
                        break
                    if isinstance(r, (osv.orm.browse_record_list, list)):
                        first = True
                        fields2 = map(lambda x: (x[:i+1]==f[:i+1] and x[i+1:]) \
                                or [], fields)
                        if fields2 in done:
                            if [x for x in fields2 if x]:
                                break
                        done.append(fields2)
                        if cols and cols._type=='many2many' and len(fields[fpos])>(i+1) and (fields[fpos][i+1]=='id'):
                            data[fpos] = ','.join([_get_xml_id(self, cr, uid, x) for x in r])
                            break

                        for row2 in r:
                            lines2 = row2._model.__export_row(cr, uid, row2, fields2,
                                    context)
                            if first:
                                for fpos2 in range(len(fields)):
                                    if lines2 and lines2[0][fpos2]:
                                        data[fpos2] = lines2[0][fpos2]
                                if not data[fpos]:
                                    dt = ''
                                    for rr in r:
                                        name_relation = self.pool.get(rr._table_name)._rec_name
                                        if isinstance(rr[name_relation], browse_record):
                                            rr = rr[name_relation]
                                        rr_name = self.pool.get(rr._table_name).name_get(cr, uid, [rr.id], context=context)
                                        rr_name = rr_name and rr_name[0] and rr_name[0][1] or ''
                                        dt += tools.ustr(rr_name or '') + ','
                                    data[fpos] = dt[:-1]
                                    break
                                lines += lines2[1:]
                                first = False
                            else:
                                lines += lines2
                        break
                    i += 1
                if i == len(f):
                    if isinstance(r, osv.orm.browse_record):
                        r = self.pool.get(r._table_name).name_get(cr, uid, [r.id], context=context)
                        r = r and r[0] and r[0][1] or ''
                    data[fpos] = tools.ustr(r or '')
        return [data] + lines



#    Recursive function to get the folder representing the root folder the
#    documentary in which the document is to be selected. This function is used
#    for function _get_number get the code of the documentary.
    def _get_found_directory(self, cr, uid, active_id, context=None):
        if (active_id == False or active_id.classification_type == "1"):
            return active_id.code
        parent_id = self.pool.get('df.document.classification').browse(cr, uid,
                                            active_id.parent_id.id)
        return self._get_found_directory(cr, uid, parent_id, context=context)

#    Recursive function to get the folder representing the series documentary
#    in which the document is selected. This function is used in the function
#    to obtain _get_number Series code.
    def _get_serie_directory(self, cr, uid, active_id, context=None):
        if (active_id.parent_id.id == False or active_id.classification_type ==
            "5"):
            return active_id.code
        parent_id = self.pool.get('df.document.classification').browse(cr, uid,
                                            active_id.parent_id.id)
        return self._get_serie_directory(cr, uid, parent_id, context=context)

#    Function used for the document number. The number of the document has the
#    following structure:
#    country code + dash + entity code + dash + file code + dash + serie code +
#    dash + document unit code. Eg Cu-CTC-A-S-1.
    def _get_number(self, cr, uid, ids, name, arg, context=None):
        num = {}
        docs = self.browse(cr, uid, ids)
        for doc in docs:
            sub_parent_id = self.pool.get('document.directory').browse(cr,
                                       uid, doc.ir_attachment_id.parent_id.id)
            dirob = self.pool.get('df.document.classification')
            parent_id = dirob.search(cr, uid, [('document_directory_id',
                       '=', sub_parent_id.id)])
            parent_id = dirob.browse(cr, uid, parent_id)[0]
            cod_country = ""
            if doc.procedence_id.country_id != None:
                if doc.procedence_id.country_id.code != None:
                    cod_country = (str(doc.procedence_id.country_id.code) + \
                                                                        "-")
            cod_company = self.pool.get('res.users').browse(cr, uid,
                                                    uid).company_id.name + "-"
            cod_file = str(self._get_found_directory(cr, uid, parent_id,
            context=context)) + "-"
            cod_serie = str(self._get_serie_directory(cr, uid, parent_id,
            context=context)) + "-"
            cod_doc = doc.id
            num[doc.id] = (str(cod_country) + str(cod_company) + str(cod_file)
                           + str(cod_serie) + str(cod_doc))
        return num

    def _check_that_parent_is_serie(self, cr, uid, active, context=None):
        parent = self.pool.get('df.document.classification').browse(cr, uid,
                                                                        active)
        if(parent.classification_type == "5"):
            return False
        return True

#    Overriding the Create method to add to the context variable the parent_id.
#    A document can have two behaviors depending the type of information that
#    represents. If an information document support the current folder is set
#    as the parent of the document, if the administrative type of information
#    is creating a new index (Parent_id_classification) in the array of values
#    that are sent and you sets the current directory (active_id) as a parent
#    of the document.

    _columns = {
        'parent_id': fields.many2one('df.document.classification',
                             'Parent Dossier', select=1, change_default=True,
                                            ondelete="cascade", required=True),
        'parent_doc_id': fields.many2one('df.document.administrative', 'Parent',
                                    change_default=True, ondelete="cascade"),
        'state': fields.selection([('created', 'Created'),
                               ('inprocess', 'In Process'),
                               ('processed', 'Processed'),
                               ('supervised', 'Supervised')
                               ],
                              'State', required=True, readonly=True),
     }
    _defaults = {
                 'state': lambda *a: 'created',
        }
    
    def change_parent(self, cr, uid, parent_id, context=None):
        if parent_id == False: return
        obj = self.pool.get("df.document.classification").browse(cr, uid, parent_id, context=context)
        if obj.create_uid.id == uid: return
        r = obj.document_users_access_ids
        for rs in r:
            if rs.res_users_id.id == uid:
                if not rs.create_rule_id and not rs.write_rule_id:
                    raise osv.except_osv('Error: ',
                             _("""You do not have access to the dossier"""))

    def df_action_document_admin_version(self, cr, uid, ids, context):
        obj_view = self.pool.get('ir.ui.view')
        view_id = obj_view.search(cr, uid, [('name', '=',
                                     'df.document.file.versions.tree.view')])
        condition = self.get_versions(cr, uid, ids, context=context)
        res = {
            'domain': str([('id', 'in', eval(condition))]),
            'name': 'Versions',
            'view_type': 'form',
            'view_mode': 'tree',
            'res_model': 'df.document.administrative',
            'view_id': view_id[0],
            'type': 'ir.actions.act_window',
            'target': 'new',
            'context': context,
        }
        return res

    def change_version(self, cr, uid, ids, vals, context=None):
        doc_old = self.browse(cr, uid, ids)[0]
        count = len(self.search(cr, uid, [('parent_doc_id', '=', doc_old.id)],
                                                            context=context))
        newversion = count + 1
        data = self.copy_data(cr, uid, ids[0], {}, context=context)
        data.update(vals)
        data.update(version_number=newversion)
        data.update(parent_doc_id=doc_old.id)
        fname = [doc_old.datas_fname, str(data['version_number'])]
        fname = "_".join(fname)
        data.update(datas_fname=fname)
        context = {} if context == None else context
        self.create(cr, uid, data, context=context)

        super(df_document_administrative, self).write(cr, uid, ids[0],
            {'active_version': 0}, context)
        return True

    def unlink(self, cr, uid, ids, context=None):
        browse_objs = self.browse(cr, uid, ids, context=context)
        for browse_obj in browse_objs:
            if browse_obj.parent_doc_id.id != False:
                super(df_document_administrative, self).write(cr, uid,
                  browse_obj.parent_doc_id.id, {'active_version': 1}, context)
        return osv.osv.unlink(self, cr, uid, ids, context=context)

    def persist(self, cr, uid, ids, vals, context=None):
        context = {} if context == None else context

        def get_first_parent(ids, l):
            if self.browse(cr, uid, ids).parent_doc_id.id == False:
                l.append(ids)
            else:
                get_first_parent(self.browse(cr, uid, ids).parent_doc_id.id, l)

        l = []
        get_first_parent(ids[0], l)
        data = self.copy_data(cr, uid, ids[0], {}, context=context)
        data.update(vals)
        data.update(version_number=0)
        data.update(parent_doc_id=False)
        fname = self.browse(cr, uid, l[0]).datas_fname
        data.update(datas_fname=fname)
        self.unlink(cr, uid, l, context=context)
        self.create(cr, uid, data, context=context)

    def action_process(self, cr, uid, ids, context=None, action=None):
        docs = self.browse(cr, uid, ids)
        for doc in docs:
            if action == "inprocess":
                if not doc.pending_date or not doc.responsible_id:
                    raise osv.except_osv('Error: ', _("The document has not\
                    pending date yet"))
                self.write(cr, uid, ids, {'state': 'inprocess'})
            else:
                if not doc.response_doc_fname:
                    raise osv.except_osv('Error: ', _("The document has not\
                    request yet"))
                self.write(cr, uid, ids, {'state': 'processed'})
        return True

    def search(self, cr, uid, args, offset=0, limit=None, order=None,
                                                    context=None, count=False):
        ids = osv.osv.search(self, cr, uid, args, offset=offset, limit=limit,
                                    order=order, context=context, count=count)

        return len(ids) if count else ids

    def create(self, cr, uid, vals, context=None):
        vals['name'] = vals['datas_fname']
        if 'parent_id' in vals:
            if vals['parent_id'] != False:
                self.change_parent(cr, uid, vals['parent_id'], context)
            else:
                raise osv.except_osv('Error: ', _("""The parent field is required"""))
        if self._check_duplication_name(cr, uid, vals):
            raise osv.except_osv('Error: ', _("""The name of the documents can
            not be duplicated"""))
        if "pending_date" in vals.keys():
            if vals["pending_date"] != False:
                if self._check_pending(vals['pending_date']) == False:
                    raise osv.except_osv('Error: ', _("""The pending date can't be less than the entry date"""))
        return osv.osv.create(self, cr, uid, vals, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        if 'parent_id' in vals:
            self.change_parent(cr, uid, vals['parent_id'], context)
        if 'pending_date' in vals.keys() and vals['pending_date'] == False:
            if self._check_pending(vals['pending_date']) != False:
                raise osv.except_osv('Error: ', _("""The pending date can't be less than the entry date"""))

        return osv.osv.write(self, cr, uid, ids, vals, context=context)

df_document_administrative()

class df_change_document_version(osv.osv):
    _name = 'df.change.document.administrative.version'
    _description = 'Change Version'

    _columns = {
       'version_id': fields.many2one('df.document.administrative', 'Change to',
             required=True, help="Select a currency to apply on the invoice",
             change_default=True, ondelete="cascade"),
       'domain_condition': fields.dummy(string='Condition', type='char'),
    }

    def default_get(self, cr, uid, fields, context=None):
        res = {}
        docs = self.pool.get('df.document.administrative')
        res['domain_condition'] = '[]'
        domains = docs.browse(cr, uid, [context['active_id']])[0]
        parent_doc_id = domains.parent_doc_id.id

        def get_all_childs(ids):
            return docs.search(cr, uid, [('parent_doc_id', '=', ids)])

        def get_first_parent(ids, l):
            if docs.browse(cr, uid, ids).parent_doc_id.id == False:
                l.append(ids)
            else:
                get_first_parent(docs.browse(cr, uid, ids).parent_doc_id.id, l)

        def get_all_docs_from(_id, _list):
            list_childs = get_all_childs(_id)
            element = docs.browse(cr, uid, _id)
            if len(list_childs) > 0:
                for child in list_childs:
                    get_all_docs_from(child, _list)
                if element.parent_doc_id:
                    _list.append(str(element.id))
                else:
                    _list.append(str(element.id))
            else:
                _list.append(str(element.id))
            return _list

        if parent_doc_id:
            _list = []
            l = []
            get_first_parent(context['active_id'], l)
            doc_ids = get_all_docs_from(l[0], _list)
            del doc_ids[doc_ids.index(str(context['active_id']), )]
        else:
            _list = []
            doc_ids = get_all_docs_from(domains.id, _list)
            del doc_ids[doc_ids.index(str(domains.id), )]
        res['domain_condition'] = str(doc_ids)
        return res

    def change_version(self, cr, uid, ids, context=None):
        version_change = self.browse(cr, uid, ids, context=context)[0]
        docs = self.pool.get('df.document.administrative')
        parent_browse = docs.browse(cr, uid, [version_change.version_id.id],
                                    context=context)[0]
        docs.write(cr, uid, context['active_id'], {'active_version': 0},
                                                                    context)
        docs.write(cr, uid, parent_browse.id, {'active_version': 1},
                                                                    context)
        return {'view_mode': 'tree', 'type': 'ir.actions.act_window_close'}

df_change_document_version()
