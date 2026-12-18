from osv import osv
from osv import fields
from tools.translate import _
import time
import datetime
from datetime import timedelta
import base64
from addons.document import nodes

UID_ROOT = 1

# Pseudo-domain to represent an empty filter, constructed using
# osv.expression's DUMMY_LEAF
DOMAIN_ALL = [(1, '=', 1)]

class df_document_users_access(osv.osv):
    _name = 'df.document.directory.users.access'
    _description = 'Share element with user(s)'
    _rec_name = 'res_users_id'
    _columns = {
        'document_directory_id': fields.many2one(
                'document.directory', 'Dossier',
                                ondelete="cascade", required=False),
        'create_rule_id': fields.boolean('Create Rule'),
        'write_rule_id': fields.boolean('Write Rule',
                                                    required=False),
        'unlink_rule_id': fields.boolean('Delete Rule',
                                                    required=False),
        'read_rule_id': fields.boolean('Read Rule',
                                                    required=False),
        'res_users_id': fields.many2one('res.users', 'Users',
                                            required=True, ondelete="cascade"),
        'user_rule_id': fields.many2one('ir.rule', 'Create Rule',
                                                    required=False),
        'user_not_rule_id': fields.many2one('ir.rule', 'Not Create Rule',
                                                    required=False),
    }

    def onchecked_write(self, cr, uid, ids, write, context=None):
        if write == True:
            return {'value': {'read_rule_id': True, 'write_rule_id': True}}

    def onchecked_create(self, cr, uid, ids, write, context=None):
        if write == True:
            return {'value': {'create_rule_id': True, 'read_rule_id': True,
                            'write_rule_id': True, 'unlink_rule_id': True}}

    def onchecked_unlink(self, cr, uid, ids, write, context=None):
        if write == True:
            return {'value': {'create_rule_id': True, 'read_rule_id': True,
                            'write_rule_id': True, 'unlink_rule_id': True}}

    def onchecked_read(self, cr, uid, ids, write, context=None):
        if write == False:
            return {'value': {'create_rule_id': False,
                            'write_rule_id': False, 'unlink_rule_id': False}}


    def create(self, cr, uid, vals, context=None):
        obj_id = super(df_document_users_access, self).create(cr, uid, vals,
                                                                context=context)
        self.pool.get('ir.rule').clear_cache(cr, uid) # Limpia el cache de ir.rule
        usr_pool = self.pool.get('res.users')
        
        return obj_id

    def unlink(self, cr, uid, ids, context=None):        
        result = super(df_document_users_access, self).unlink(cr, uid, ids,
                                                                context=context)
        self.pool.get('ir.rule').clear_cache(cr, uid) # Limpia el cache de ir.rule
        return result

    def write(self, cr, uid, ids, vals, context=None):       
        result = super(df_document_users_access, self).write(cr, uid, ids, 
                                                          vals, context=context)
        self.pool.get('ir.rule').clear_cache(cr, uid) # Limpia el cache de ir.rule
        return result
                                
df_document_users_access()

class df_document_users(osv.osv):
    _inherit = 'res.users'
    _name = 'res.users'

    def _get_document_directory_allow(self, cr, uid, args, user, mode = None):
        """
        Retorna una lista de ids de "df.document.classification" a las que el 
        usuarios tiene acceso.
        Es utilizada por las reglas de registro (ir.rule) 
        para determinar la lista de document_classification que el 
        usuarios tiene acceso
        """
        access_pool = self.pool.get('df.document.directory.users.access')
        mode_rule = '%s_rule_id' % mode or 'read'
        access_ids = access_pool.search(cr, uid, [('res_users_id','=',user),
                                                  (mode_rule, '=', True)])
        data = access_pool.browse(cr, uid, access_ids)
        result = [rec.document_directory_id.id for rec in data]
        return result

df_document_users()

class df_document_attachment(osv.osv):
    _name = 'df.document.attachment'
    _description = 'Model of attachments files'

    _columns = {
        'res_model': fields.char('Attached Model', size=64, readonly=True,
                                                        change_default=True),
        'res_id': fields.integer('Attached ID', readonly=True),
        'ir_attachment_id': fields.many2one('ir.attachment', 'Attachment',
                                                            required=True),
        'name': fields.related('ir_attachment_id', 'name', type='char',
                                                             string='Name'),
        'url': fields.related('ir_attachment_id', 'url', type='char',
                                                                string='URL'),
        'type': fields.related('ir_attachment_id', 'type', type='char',
                                                                string='Type'),
    }
df_document_attachment()


class df_document_file(osv.osv):
    _description = 'Modelo de informacion de apoyo'
    _inherit = 'ir.attachment'
    _rec_name = 'datas_fname'

    def name_get(self, cr, uid, ids, context=None):
            if len(ids) > 0:
                context['id'] = ids[0]
            return super(df_document_file, self).name_get(cr, uid, ids,
                                                          context=context)

    def search(self, cr, uid, args, offset=0, limit=None, order=None,
                                                    context=None, count=False):
        # Grab ids, bypassing 'count'
        ids = super(df_document_file, self).search(cr, UID_ROOT, args, offset=offset,
                                                limit=limit, order=order,
                                                context=context, count=count)
        return ids

    def onchange_parent_id(self, cr, uid, ids, parent_id, context=None):
        self.change_parent(cr, uid, parent_id, context)

    def change_parent(self, cr, uid, parent_id, context=None):
        if parent_id != False:
            obj = self.pool.get('document.directory').browse(cr, UID_ROOT, parent_id)
            if obj.create_uid.id == uid:
                return
            r = obj.document_directory_users_access_ids
            for rs in r:
                if rs.res_users_id.id == uid:
                    if not rs.create_rule_id and not rs.write_rule_id:
                        raise osv.except_osv('Error: ',
                                 _("""You do not have access to the document"""))

    # Sobreescritura del metodo create para agregarle a la variable de contexto
    # el parent_id. Un documento puede tener dos comportamientos en dependencia
    # del tipo de informacion que represente. Si es un documento de informacion
    # de apoyo se establece la carpeta activa como padre del documento, si el
    # tipo de informacion es administrativa se crea un nuevo indice
    # (parent_id_classification) en el arreglo de valores que se envian y se le
    # establece el directorio activo (active_id) como padre del documento.

    def create(self, cr, uid, vals, context=None):
        if 'parent_id' in vals:
            self.change_parent(cr, uid, vals['parent_id'], context)
        if "pending_date" in vals.keys():
            if vals["pending_date"] != False:
                if self._check_pending(vals['pending_date']) == False:
                    raise osv.except_osv('Error: ', _("""The pending date can't be less than the entry date"""))

        vals['datas_fname'] = vals['datas_fname'].split(".")[0]
        vals['name'] = vals['datas_fname']
        if (context.get('active_ids', False) and context.get('res_model',
                     False) == 'document.directory' or context.get('res_model',
                                       False) == 'df.document.classification'):
                context['parent_id'] = context['active_ids'][0]
                vals['parent_id'] = context['active_ids'][0]
        elif 'parent_id' in vals and vals['parent_id'] != False:
            context['parent_id'] = vals['parent_id']
        else:
            vals['parent_id'] = self.__get_home_directory(cr, uid, context)
        if 'res_model' in vals:
            if (vals['res_model'] != 'document.directory' and
                                            vals['res_model'] != False):
                ir_module = self.pool.get('ir.module.module')
                doc_class = self.pool.get('df.document.classification')
                doc_adm = self.pool.get('df.document.administrative')
                id_module_class = ir_module.search(cr, uid, [('name', '=',
                                          'df_document_administrative')])
                if len(id_module_class):
                    obj_module = ir_module.browse(cr, uid, id_module_class[0])
                    if obj_module.state == 'installed':
                        model_id = self.pool.get('ir.model').search(cr, uid,
                                        [('model', '=', vals['res_model'])])
                        cr.execute(('select classification_id from \
                        df_document_classification_model where model_id=%s'),
                                                                (model_id[0],))
                        result = cr.fetchone()
                        if result != None:
                            parent = doc_class.browse(cr, uid, result[0])
                            vals['parent_id'] = parent.id
                            return doc_adm.create(cr, uid, vals,
                                                            context=context)

#        if context.get('res_model', 'no.model') in ['document.directory',
#                                               'df.document.classification']:
#            if context.get('active_ids', False) and (context.get('res_model')
#                                                     == 'document.directory'):
#                context['parent_id'] = context['active_ids'][0]
#                vals['parent_id'] = context['active_ids'][0]
#            else:
#                vals['parent_id'] = context.get('parent_id')
        if context.get('res_model', False):
            vals['res_model'] = context['res_model']
        if context.get('res_id', False):
            vals['res_id'] = context['res_id']
#        if not context.get('parent_id', False):
#            document_directory = self.pool.get('document.directory')
#            user = self.pool.get('res.users').browse(cr, uid, uid).login
#            att_folder = document_directory.search(cr, uid, \
#             [('name', '=', 'attachments'), ('parent_id', '=', False)])
#            if len(att_folder) > 0:
#                context['parent_id'] = att_folder[0]
        if not 'datas' in vals.keys():
            vals['datas'] = ''
        if self._check_duplication_name(cr, uid, vals):
            raise osv.except_osv('Error: ', _("""The name of the documents can
            not be duplicated"""))
        parent_id_context = context.get('parent_id', False) or None
        print context
        if 'parent_id' in context:
            del context['parent_id']
            vals["not_is_att"] = True
        if context.get('active_model', False):
            vals["not_is_att"] = True
        new_doc = super(df_document_file, self).create(cr, uid, vals, context=context)
        if 'parent_id' in context: context['parent_id'] = parent_id_context
        return new_doc

    def write(self, cr, uid, ids, vals, context=None):
        if 'parent_id' in vals:
            self.change_parent(cr, uid, vals['parent_id'], context)
        if isinstance(ids, list or tuple):
            ids = ids[0]
        obj = self.browse(cr, uid, ids, context=context)
        if obj != None:
            parent_id = obj.parent_id
        if parent_id != False and parent_id != None:
            self.change_parent(cr, uid, parent_id.id, context)
        if 'datas_fname' in vals:
            vals['name'] = vals['datas_fname']
        if 'pending_date' in vals.keys() and vals['pending_date'] != False:
            if self._check_pending(vals['pending_date']) == False:
                raise osv.except_osv('Error: ', _("""The pending date can't be less than the entry date"""))

        this = self.browse(cr, uid, ids)
        if isinstance(this, list):
            this = this[0]
        if this.state == 'processed':            
            if 'response_doc' in vals:
                if vals['response_doc'] == False:
                    raise osv.except_osv('Error: ', _("""The response document can't be delete in this state"""))
        return super(df_document_file, self).write(cr, uid, ids, vals, context)

    def change_parent_write(self, cr, uid, parent_id, context=None):
        obj = self.pool.get('document.directory').browse(cr, UID_ROOT, parent_id)
        if obj.create_uid == uid:
            return
        r = obj.document_directory_users_access_ids
        for rs in r:
            if rs.res_users_id.id == uid:
                if not rs.create_rule_id and not rs.unlink_rule_id:
                    raise osv.except_osv('Error: ',
                             _("""You do not have access to the document"""))

    def unlink(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        parent_id = obj.parent_id.id
        self.change_parent_write(cr, uid, parent_id, context)
        browse_objs = self.browse(cr, uid, ids, context=context)
        for browse_obj in browse_objs:
            if browse_obj.parent_doc_id.id != False:
                super(df_document_file, self).write(cr, uid, browse_obj.\
                            parent_doc_id.id, {'active_version': 1}, context)
        return super(df_document_file, self).unlink(cr,
                                      uid, ids, context=context)

    def change_version(self, cr, uid, ids, vals, context=None):
        obj = self.browse(cr, uid, ids, context=context)[0]
        parent_id = obj.parent_id.id
        self.change_parent_write(cr, uid, parent_id, context)        
        doc_old = self.browse(cr, uid, ids)[0]
        count = len(self.search(cr, uid, [('parent_doc_id', '=', doc_old.id)],
                                                            context=context))
        newversion = count + 1
        data = self.copy_data(cr, uid, ids[0], {}, context=context)
        data.update(vals)
        data.update(version_number=newversion)
        data.update(parent_doc_id=doc_old.id)
        fname = [doc_old.datas_fname, str(data['version_number'])]
        if doc_old.version_number == 0:
            fname = "_V".join(fname)
        else:
            fname = "_".join(fname)
        data.update(datas_fname=fname)
        context = {} if context == None else context
        self.create(cr, uid, data, context=context)

        super(df_document_file, self).write(cr, uid, ids[0],
            {'active_version': 0, 'parent_id': data['parent_id']}, context)
        return True

    def view_version_documents(self, cr, uid, ids, vals, context=None):
        action_client = {
                'name': _('Approve Approval Committee Act'),
                'type': 'ir.actions.client',
                'tag': 'df.document.selectedlist',
        }
        return action_client

    def get_versions(self, cr, uid, ids, context=None):
        res = {}
        res['domain_condition'] = '[]'
        domains = self.browse(cr, uid, ids)[0]
        parent_doc_id = domains.parent_doc_id.id

        def get_all_childs(ids):
            return self.search(cr, uid, [('parent_doc_id', '=', ids)])

        def get_first_parent(ids, l):
            if self.browse(cr, uid, ids).parent_doc_id.id == False:
                l.append(ids)
            else:
                get_first_parent(self.browse(cr, uid, ids).parent_doc_id.id, l)

        def get_all_docs_from(_id, _list):
            list_childs = get_all_childs(_id)
            element = self.browse(cr, uid, _id)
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
            get_first_parent(ids[0], l)
            doc_ids = get_all_docs_from(l[0], _list)
            del doc_ids[doc_ids.index(str(ids[0]), )]
        else:
            _list = []
            doc_ids = get_all_docs_from(domains.id, _list)
            del doc_ids[doc_ids.index(str(domains.id), )]
        res['domain_condition'] = str(doc_ids)
        return res['domain_condition']

    def _datas_get(self, cr, uid, ids, name, arg, context=None):
        if context is None:
            context = {}
        fbrl = self.browse(cr, UID_ROOT, ids, context=context)
        nctx = nodes.get_node_context(cr, uid, context={})
        # nctx will /not/ inherit the caller's context. Most of
        # it would be useless, anyway (like active_id, active_model,
        # bin_size etc.)
        result = {}
        bin_size = context.get('bin_size', False)
        for fbro in fbrl:
            fnode = nodes.node_file(None, None, nctx, fbro)
            if not bin_size:
                    data = fnode.get_data(cr, fbro)
                    result[fbro.id] = base64.encodestring(data or '')
            else:
                    result[fbro.id] = fnode.get_data_len(cr, fbro)

        return result

    def df_action_document_version(self, cr, uid, ids, context):
        obj_view = self.pool.get('ir.ui.view')
        view_id = obj_view.search(cr, uid, [('name', '=',
                                     'df.document.file.versions.tree.view')])
        condition = self.get_versions(cr, uid, ids, context=context)
        res = {
            'domain': str([('id', 'in', eval(condition))]),
            'name': _("Versions"),
            'view_type': 'form',
            'view_mode': 'tree',
            'res_model': 'ir.attachment',
            'view_id': view_id[0],
            'type': 'ir.actions.act_window',
            'target': 'new',
            'context': context,
        }
        return res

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

    def _get_pending(self, cr, uid, ids, name, arg, context=None):
        res = {}
        today = time.strftime('%Y-%m-%d')
        today = datetime.datetime.strptime(today, '%Y-%m-%d')

        for doc in self.browse(cr, uid, ids):
            res[doc.id] = False
#            if doc.pending == False:
#                continue
#            pending_date = datetime.datetime.strptime(doc.pending,
#                                                       '%Y-%m-%d')
#            if (today.date() > pending_date.date()
#                    and not doc.response_doc_fname):
#                res[doc.id] = True

        return res

    # _get_number
    # Funcion que se utiliza para obtener el numero del documento.
    # El numero del documento Presenta la siguiente estructura:
    # codigo del pais + guion + codigo de la entidad + guion + codigos
    # de archivo + guion + codigo de la serie + codigo de la unidad documental,
    # ejemplo: Cu-CTC-A-S-1.

    def _get_number(self, cr, uid, ids, name, arg, context=None):
        num = {}
        docs = self.browse(cr, uid, ids)
        for doc in docs:
            cod_country = ""
            if doc.procedence_id.country_id != None:
                if doc.procedence_id.country_id.code != None:
                    cod_country = (doc.procedence_id.country_id.code) + "-"
            cod_company = self.pool.get('res.users').browse(cr, uid,
                                                    uid).company_id.name + "-"
            cod_doc = doc.id
            num[doc.id] = str(cod_country) + str(cod_company) + str(cod_doc)
        return num

    def _df_attach_parent_id(self, cr, uid, ids=None, context=None):
        """Migrate ir.attachments to the document module.

        When the 'document' module is loaded on a db that has had plain attachments,
        they will need to be attached to some parent folder, and be converted from
        base64-in-bytea to raw-in-bytea format.
        This function performs the internal migration, once and forever, for these
        attachments. It cannot be done through the nominal ORM maintenance code,
        because the root folder is only created after the document_data.xml file
        is loaded.
        It also establishes the parent_id NOT NULL constraint that ir.attachment
        should have had (but would have failed if plain attachments contained null
        values).
        It also updates the  File Size for the previously created attachments.
        """

        dirobj = self.pool.get('document.directory')
        res_users = self.pool.get('res.users')
        uids = res_users.search(cr, UID_ROOT, [])

        for user in res_users.browse(cr, UID_ROOT, uids):
            if not dirobj.search(cr, UID_ROOT, [('name', '=', user.login)]):
                context_home_id = dirobj.create(cr, UID_ROOT, {'name':
                                                                user.login})
                res_users.write(cr, UID_ROOT, user.id, {'context_home_id':
                                                            context_home_id})
        for user_id in  uids:
            dirobj = self.pool.get('document.directory')
            login_user = res_users.browse(cr, UID_ROOT, user_id).login
            dir_root = dirobj.search(cr, UID_ROOT, [('name', '=',
                                                            login_user)])[0]
            parent_id = dir_root
            if ids is not None:
                raise NotImplementedError("""Ids is just there by convention!
                                                Don't use it yet, please.""")
            cr.execute("UPDATE ir_attachment SET parent_id = %s WHERE \
                                        create_uid = %s", (parent_id, user_id))
        return True

    def _check_pending(self, fields_date):
        if fields_date == False:
            return True
        today = time.strftime('%Y-%m-%d')
        today = datetime.datetime.strptime(today, '%Y-%m-%d')
        pending_date = datetime.datetime.strptime(str(fields_date), '%Y-%m-%d')
        if (pending_date - today) >= timedelta():
            return True
        else:
            return False

    def _datas_set(self, cr, uid, id, name, value, arg, context=None):
        if not value:
            return True
        fbro = self.browse(cr, uid, id, context=context)
        nctx = nodes.get_node_context(cr, uid, context={})
        fnode = nodes.node_file(None, None, nctx, fbro)
        res = fnode.set_data(cr, base64.decodestring(value), fbro)
        return res

    _columns = {
        'name': fields.char('Attachment Name', size=256),
        'parent_id': fields.many2one('document.directory', 'Directory',
             select=1, ondelete="cascade", required=True, change_default=True),
        'classification': fields.selection([
            ('qualification_information', 'Qualification Information'),
            ('information_consulted', 'Information Consulted'),
             ], 'Classification', select=True),
        'support_id': fields.many2one('df.document.support', 'Support',
                                                                    select=1),
        'means_of_production': fields.selection([
            ('other', 'Other'),
            ('template', 'Template'),
            ], 'Means of production', select=True),

        'response_doc': fields.binary('File'),
        'response_doc_fname': fields.char('Filename', size=256),
        'number': fields.function(_get_number, string='Number',
                                  store=True, type="char"),
        'pending_date': fields.date('Pending Date'),
        'procedence_id': fields.many2one('df.document.procedence',
                                       'Procedence'),
        'issue': fields.char('Issue', size=150),
        'document_type_id': fields.many2one('ir.ui.view', 'Documentary',
                            required=False,
                            domain="[('model','=','df.dynamic.model')]"),
        'dynamic_model_id': fields.many2one('df.dynamic.model', 'Register',
                required=False, domain="[('view_id','=',document_type_id)]",
                help="Register of the documentary"),
        'location': fields.char('Location', size=150),
        'responsible_id': fields.many2one('res.users', 'Responsible',
                                        select=1),
        'associated_doc_ids': fields.many2many('ir.attachment',
                                           'anex_documents_rel',
                                           'document_id', 'anex_id'),
        'keywords_ids': fields.many2many('df.document.keywords',
                                           'df_document_have_keywords',
                                           'document_id', 'keywords_id'),
        'xml_token': fields.text('Xml', size=150),
        'state': fields.selection([('created', 'Created'),
                               ('inprocess', 'In Process'),
                               ('processed', 'Processed'),
                               ('supervised', 'Supervised')
                               ],
                              'State', required=True, readonly=True),
       'notes_ids': fields.one2many('df.document.note', 'document_file',
                                          'Document'),
       'version_number': fields.integer('Version'),
       'parent_doc_id': fields.many2one('ir.attachment', 'Parent',
                                    change_default=True, ondelete="cascade"),
       'active_version': fields.boolean('Active'),
       'datas': fields.function(_datas_get, fnct_inv=_datas_set, string= \
                                 'File Content', type="binary", nodrop=True),
       'not_is_att': fields.boolean('No Attachment'),
     }
#    def _check_duplication(self, cr, uid, vals, ids=[], op='create'):
#        pass
    
    def __get_active_id(self, cr, uid, context=None):
        if context.get("active_id", False):
            return context.get("active_id")        
        return None
    
    def __get_home_directory(self, cr, uid, context=None):
        dirobj = self.pool.get('document.directory')
        userobj = self.pool.get('res.users')
        login_user = userobj.browse(cr, uid, uid).login
        dir_root = dirobj.search(cr, uid, [('name', '=', login_user)])[0]
        print context
        return dir_root

    def _check_duplication_name(self, cr, uid, vals):
        name = vals.get('name', False)
        parent_id = vals.get('parent_id', False)
        res_model = vals.get('res_model', False)
        res_id = vals.get('res_id', 0)
        if res_id:
            res = self.search(cr, uid, [('name', '=', name), ('parent_id', '=',
                              parent_id), ('res_model', '=', res_model),
                                        ('res_id', '=', res_id)])
        else:
            res = self.search(cr, uid, [('name', '=', name), ('parent_id', '=',
                                  parent_id), ('res_model', '=', res_model)])
        if len(res):
            return True
        return False

    _defaults = {
                 'state': lambda *a: 'created',
                 'parent_id': __get_active_id,
                 'version_number': 0,
                 'active_version': lambda *a: 1,
                 'parent_doc_id': ''
        }
    _sql_constraints = [
        ('docname_uniq', 'unique (datas_fname, parent_id, version_number,\
                                                        res_model, res_id)',
         'The document name must be unique !'),
        ('docnum_uniq', 'unique (number)',
         'The document number must be unique !'),
        ]

    def action_process(self, cr, uid, ids, context=None, action=None):
        context = {} if context == None else context
        context["flag"] = True
        docs = self.browse(cr, uid, ids)
        for doc in docs:
            if action == "created":
                self.write(cr, uid, ids, {'state': 'created'}, context=context)
            elif action == "inprocess":
                if not doc.pending_date or not doc.responsible_id:
                    raise osv.except_osv('Error: ', _("""The document has not
                    pending date yet"""))
                self.write(cr, uid, ids, {'state': 'inprocess'})
            elif action == "processed":
                if not doc.response_doc_fname:
                    raise osv.except_osv('Error: ', _("""The document has not
                    request yet"""))
                self.write(cr, uid, ids, {'state': 'processed'},
                           context=context)
            else:
                self.write(cr, uid, ids, {'state': 'supervised'},
                           context=context)
        return True

df_document_file()


class df_change_document_version(osv.osv_memory):
    _name = 'df.change.document.version'
    _description = 'Change Version'

    _columns = {
       'version_id': fields.many2one('ir.attachment', 'Change to',
             change_default=True, ondelete="cascade", required=True,
             help="Select a currency to apply on the invoice"),
       'domain_condition': fields.dummy(string='Condition', type='char'),
    }

    def default_get(self, cr, uid, fields, context=None):
        res = {}
        docs = self.pool.get('ir.attachment')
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

    def create(self, cr, uid, vals, context=None):
        new_dir = super(df_change_document_version, self).create(cr, uid, vals, context=context)
        return new_dir

    def change_version(self, cr, uid, ids, context=None):
        version_change = self.browse(cr, uid, ids, context=context)[0]
        docs = self.pool.get('ir.attachment')
        parent_browse = docs.browse(cr, uid, [version_change.version_id.id],
                                    context=context)[0]
        docs.write(cr, uid, context['active_id'], {'active_version': 0},
                                                                    context)
        docs.write(cr, uid, parent_browse.id, {'active_version': 1},
                                                                    context)
        return {'view_mode': 'tree', 'type': 'ir.actions.act_window_close'}

df_change_document_version()


class df_document_directory(osv.osv):
    _description = 'document directory'
    _inherit = 'document.directory'

    _parent_store = True
    _order = 'parent_left'

    def get_full_path(self, cr, uid, dir_id, context=None):
        """ Return the full path to this directory, in a list, root first
        """
        if isinstance(dir_id, (tuple, list)):
            assert len(dir_id) == 1
            dir_id = dir_id[0]

        def _parent(dir_id, path):
            parent = self.browse(cr, UID_ROOT, dir_id)
            if parent.parent_id and not parent.ressource_parent_type_id:
                _parent(parent.parent_id.id, path)
                path.append(parent.name)
            else:
                path.append(parent.name)
                return path
        path = []
        _parent(dir_id, path)
        return path

    def onchange_user_ids(self, cr, uid, ids, document_security_line_ids,
                                                                context=None):
        user_ids = []
        for doc_id in document_security_line_ids:
            if doc_id[0] == 0:
                user_ids.append(doc_id[2]['res_users_id'])
            elif (doc_id[0] == 1 and doc_id[2].get('res_users_id', False) !=
                                                                        False):
                user_ids.append(doc_id[2]['res_users_id'])
            elif doc_id[0] == 4:
                user_ids.append(self.pool.get('df.document.directory.users.access').read(cr,uid, doc_id[1],['res_users_id'])['res_users_id'])
        return {'value': {'user_ids': str(user_ids)}}

    def name_get(self, cr, uid, ids, context=None):
        res = []
        if not self.search(cr, uid, [('id', 'in', ids)]):
            ids = []
        for d in self.browse(cr, uid, ids, context=context):
            res.append((d.id, d.name))
        return res

    def get_home_directory(self, cr, uid, context=None):
        userobj = self.pool.get('res.users')
        login_user = userobj.browse(cr, uid, uid).login
        dir_root = self.search(cr, uid, [('name', '=', login_user)])[0]
        return dir_root

    def onchange_parent_id(self, cr, uid, ids, parent_id, context=None):
        self.change_parent(cr, uid, parent_id, context)

    def change_parent(self, cr, uid, parent_id, context=None):
        obj = self.browse(cr, UID_ROOT, parent_id)
        if parent_id == 0:
            return
        if obj.create_uid.id == uid:
            return
        r = obj.document_directory_users_access_ids
        for rs in r:
            if rs.res_users_id.id == uid:
                if not rs.create_rule_id and not rs.write_rule_id:
                    raise osv.except_osv('Error: ',
                             _("""You do not have access to the dossier"""))

    def create(self, cr, uid, vals, context=None):
        if 'parent_id' in vals:
            self.change_parent(cr, uid, vals['parent_id'], context)
        new_dir = super(df_document_directory, self).create(cr, uid, vals, context=context)
        return new_dir

    def write(self, cr, uid, ids, vals, context=None):
        obj = self.browse(cr, uid, ids, context=context)[0]
        parnet_id = obj.parent_id.id
        self.change_parent(cr, uid, parnet_id, context)
        return super(df_document_directory, self).write(cr, uid, ids, vals, context=context)

    def change_parent_unlink(self, cr, uid, parent_id, context=None):
        obj = self.browse(cr, UID_ROOT, parent_id)
        if parent_id == 0:
            return
        if obj.create_uid.id == uid:
            return
        r = obj.document_directory_users_access_ids
        for rs in r:
            print rs
            if rs.res_users_id.id == uid:
                if not rs.unlink_rule_id:
                    raise osv.except_osv('Error: ',
                             _("""You do not have access to the dossier"""))

    def unlink(self, cr, uid, ids, context=None):
        self.change_parent_unlink(cr, uid, ids[0], context)

        model_data_obj = self.pool.get('ir.model.data')
        groups_adm_ids = []
        groups_adm_ids.append(model_data_obj.browse(cr, uid, (model_data_obj.search(cr, uid,
                            [('name', '=', 'group_erp_manager'), ('model', '=', 'res.groups')],
                                                context=context)[0]), context=context).res_id)
        groups_adm_ids.append(model_data_obj.browse(cr, uid, (model_data_obj.search(cr, uid,
                           [('name', '=', 'group_system'), ('model', '=', 'res.groups')],
                                          context=context)[0]), context=context).res_id)
        pool_usr = self.pool.get("res.users")
        list_ids = []
        for group in pool_usr.browse(cr, uid, uid, context=context).groups_id:
            list_ids.append(group.id)
        if not groups_adm_ids[0] in list_ids and not groups_adm_ids[1] in list_ids:
            for obj_id in ids:
                obj_do = self.browse(cr, uid, obj_id, context=context)
                if obj_do.parent_id.id == False and obj_do.storage_id.type == "filestore":
                    raise osv.except_osv('Error: ',
                                    _("""You dont unlink the dossier %s""") % obj_do.name)
        else:
            login_uid = pool_usr.browse(cr, uid, uid, context=context).login
            for obj_id in ids:
                obj_do = self.browse(cr, uid, obj_id, context=context)
                if obj_do.name == login_uid:
                    raise osv.except_osv('Error: ',
                                    _("""You dont unlink the dossier %s""") % obj_do.name)
        obj = self.browse(cr, uid, ids, context=context)[0]
        parnet_id = obj.parent_id.id
        self.change_parent(cr, uid, parnet_id, context)
        return super(df_document_directory, self).unlink(cr,
                                      uid, ids, context=context)

    _columns = {
        'parent_id': fields.many2one('document.directory', 'Parent Dossier',
                                    select=1, change_default=True,
                                    ondelete="cascade", required=False),
        'ir_model_ids': fields.many2many('ir.model',
                                           'df_directory_model',
                                           'directory_id', 'model_id'),
        'parent_left': fields.integer('Left Parent', select=1),
        'parent_right': fields.integer('Right Parent', select=1),
        'document_directory_users_access_ids': fields.one2many('df.document.directory.users.access',
                                             'document_directory_id', 'Share with Users'),
        'user_ids': fields.char('users', size=64, required=False, readonly=False),        
        #TODO:

    }

    def save_directory(self, cr, uid, ids, context=None):
        return {'type': 'ir.actions.act_window_close'}

    def get_name_by_id_dossier(self, cr, uid, doss_id, context=None):
        directory = self.browse(cr, uid, doss_id)
        return directory.name
    
    def get_name_by_id_doc(self, cr, uid, doc_id, context=None):
        att = self.pool.get('ir.attachment')
        doc = att.browse(cr, uid, doc_id)
        return doc.datas_fname
    
    def get_id_by_name(self, cr, uid, directory_name, context=None):
        id_directory = self.search(cr, uid, [('name', '=', directory_name)])
        return id_directory

    def parent_id_by_doc(self, cr, uid, doc_id, context=None):
        att = self.pool.get('ir.attachment')
        doc = att.browse(cr, uid, doc_id)
        return doc.id

    def get_id_home(self, cr, uid, context=None):
        user = self.pool.get('res.users')
        id_user = user.search(cr, uid, [('id', '=', uid)])
        id_dir = self.search(cr, uid, [('name', '=', user.browse(cr, uid, 
                                                                 id_user)[0].login)])
        return id_dir

    def get_directories(self, cr, uid, context=None):
        user = self.pool.get('res.users')
        id_user = user.search(cr, uid, [('id', '=', uid)])
        id_dir = self.search(cr, uid, [('name', '=', user.browse(cr, uid,
                                                         id_user)[0].login)])
        dir_id = self.browse(cr, uid, id_dir, context)

        """ Return the full path to this directory, in a list, root first
        """
        if isinstance(dir_id, (tuple, list)):
            assert len(dir_id) == 1
            dir_id = dir_id[0]

        path = []

        def _parent(dir_id, path):
            list_childs = self.search(cr, uid, [('parent_id', '=', dir_id)])
            element = self.browse(cr, uid, dir_id)
            if len(list_childs) > 0:
                for child in list_childs:
                    _parent(child, path)
                if element.parent_id:
                    path.append(str(element.id) + '-' + str(element.parent_id.id) + '-' + str(element.name))
                else:
                    path.append(str(element.id) + '-' + "parent" + '-' + str(element.name))
            else:
                path.append(str(element.id) + '-' + str(element.parent_id.id) + '-' + str(element.name))
            return path

        def _childs_by_parent(parent, path):
            list_child = []
            parent_value = parent.split('-')[0]
            for child in path:
                child_parent = child.split('-')[1]
                if parent_value == child_parent:
                    list_child.append(child)
            return list_child

        def _documents_by_parent(parent_id):
            att = self.pool.get('ir.attachment')
            list_documents = att.search(cr, uid, [('parent_id', '=', parent_id)])
            return list_documents

        def _build_tree(parent_node, path, tree_list):
            childs = _childs_by_parent(parent_node, path)
            list_ids_documents = _documents_by_parent(int(parent_node.split('-')[0]))
            date_folder = self.pool.get('document.directory').browse(cr, uid, int(parent_node.split('-')[0])).create_date
            if len(childs) == 0:
                tree_list += "<li class=\"df_node\" rel='node' id=\"" + parent_node.split('-')[0] + "\" ><a href=\"#\">" + parent_node.split('-')[2] + "</a><div id=\"size\"> "+str(len(childs) + len(list_ids_documents))+" elements"+"</div><div id=\"type\">dossier</div><div id=\"date\">"+date_folder+"</div><div class=\"edit\" title=\"Edit\" rel=\"dossier\" id=\""+parent_node.split('-')[0]+"\"></div><div class=\"delete\" title=\"Delete\" rel=\"dossier\" id=\""+parent_node.split('-')[0]+"\"></div>"
                if len(list_ids_documents) != 0:
                    tree_list += "<ul>"
                    for doc_id in list_ids_documents:
                        att = self.pool.get('ir.attachment')
                        document = att.browse(cr, uid, doc_id)
                        tree_list += "<li class=\"df_file\" rel='file'  id=\"" + str(document.id) + "\" ><a href=\"#\">" + document.datas_fname + "</a><div id=\"size\"> "+str(float(document.file_size)/1000)+" kB"+"</div><div id=\"type\">document</div><div id=\"date\">"+document.create_date+"</div><div class=\"edit\" title=\"Edit\" rel=\"document\" id=\""+str(document.id)+"\"></div><div class=\"delete\" title=\"Delete\" rel=\"document\" id=\""+str(document.id)+"\"></div></li>"
                    tree_list += "</ul>"
                tree_list += "</li>"
            else:
                tree_list += "<li class=\"df_node\" rel='node' id=\"" + parent_node.split('-')[0] + "\" ><a href=\"#\">" + parent_node.split('-')[2] + "</a><div id=\"size\"> "+str(len(childs) + len(list_ids_documents))+" elements"+"</div><div id=\"type\">dossier</div><div id=\"date\">"+date_folder+"</div><div class=\"edit\" title=\"Edit\" rel=\"dossier\" id=\""+parent_node.split('-')[0]+"\"></div><div class=\"delete\" title=\"Delete\" rel=\"dossier\" id=\""+parent_node.split('-')[0]+"\"></div>"
                tree_list += "<ul>"
                for child in childs:
                    tree_list = _build_tree(child, path, tree_list)
                if len(list_ids_documents) != 0:
                    for doc_id in list_ids_documents:
                        att = self.pool.get('ir.attachment')
                        document = att.browse(cr, uid, doc_id)
                        tree_list += "<li class=\"df_file\" rel='file' id=\"" + str(document.id) + "\" ><a href=\"#\">" + document.datas_fname + "</a><div id=\"size\"> "+str(float(document.file_size)/1000)+" kB"+"</div><div id=\"type\">document</div><div id=\"date\">"+document.create_date+"</div><div class=\"edit\" title=\"Edit\" rel=\"document\" id=\""+str(document.id)+"\"></div><div class=\"delete\" title=\"Delete\" rel=\"document\" id=\""+str(document.id)+"\"></div></li>"
                    tree_list += "</ul>"
                else:
                    tree_list += "</ul>"
                tree_list += "</li>"
            return tree_list
        path = _parent(int(dir_id), path)
        path.reverse()
        tree_list = "<ul class=\"myTree\" >"
        result = _build_tree(path[0], path, tree_list)
        result += "</ul>"
        return result

    def get_childrens_documents_by_id(self, cr, uid, dir_id, context=None):
        list_childs = []
        list_documents = []
        dir_id = int(dir_id)
        childs_ids = self.search(cr, uid, [("parent_id", "=", dir_id)])
        childs = self.browse(cr, uid, childs_ids, context=context)
        for child in childs:
                list_childs.append((child.name, child.id))
        ir_attachment = self.pool.get('ir.attachment')
        documents_ids = ir_attachment.search(cr, uid, [('parent_id', '=', dir_id)])
        documents = ir_attachment.browse(cr, uid, documents_ids, context=context)
        for document in documents:
                list_documents.append((document.datas_fname, document.id))
        return list_childs, list_documents

    def _get_default_storage(self, cr, uid, context):
        cr.execute('select id from document_storage WHERE type = %s ',
                   ('filestore',))
        result = cr.fetchone()
        return result[0]

    _defaults = {
        'storage_id': _get_default_storage
     }
df_document_directory()


class df_document_keywords(osv.osv):
    _description = 'key words classification model'
    _name = 'df.document.keywords'
    _columns = {
            'name': fields.char('Name', size=64, required=False),
            'description': fields.text('Description')
                    }

df_document_keywords()


class df_document_storage(osv.osv):
    '''
    Open ERP Model
    '''
    _description = 'Establecer el tipo de almacenamiento por defecto interno'
    _inherit = 'document.storage'
    #Do not touch _name it must be same as _inherit
    #_name = 'document.storage'
    _defaults = {
        'type': lambda *a: 'filestore',
        }

    def action_btn_accept(self, cr, uid, ids, context=None):
        return {'type': 'ir.actions.act_window_close'}
    #TODO: la funcion action_btn_accept que se usa en la vista para el boton
    #      aceptar y los botones estos pueden ser reemplazados por las
    #      soluciones que existen para mostrar los botones normales de openerp
    #      en las vistas en las que no sale usando las opciones de la vista

df_document_storage()


class df_document_note(osv.osv):
    _description = '__doc__'
    _name = 'df.document.note'
    _rec_name = "description"

    _columns = {
            'description': fields.text('Description', size=250, required=True),
            'document_file': fields.many2one('ir.attachment',
                                              'Document')
            }
df_document_note()
