'''
Created on 19/04/2013

@author: jose

'''
# -*- coding: utf-8 -*-
from osv import osv
from osv import fields
import csv
import os
import shutil
from tools.translate import _


class df_document_users_access(osv.osv):
    _name = 'df.document.users.access'
    _description = 'Share element with user(s)'
    _rec_name = 'res_users_id'
    _columns = {
        'document_classification_id': fields.many2one(
                                            'df.document.classification',
                                            'Element of Classification Box',
                                            ondelete="cascade", required=False),
        'create_rule_id': fields.boolean('Create Rule'),
        'write_rule_id': fields.boolean('Write Rule', required=False),
        'unlink_rule_id': fields.boolean('Delete Rule', required=False),
        'read_rule_id': fields.boolean('Read Rule', required=False),
        'res_users_id': fields.many2one('res.users', 'Users', required=True,
                                        ondelete="cascade",)
    }
    
    def onchecked_write(self, cr, uid, ids, write, context=None):
        if write==True:
            return {'value': {'read_rule_id': True, 'write_rule_id': True }}
        
    def onchecked_create(self, cr, uid, ids, write, context=None):
        if write==True:
            return {'value': {'create_rule_id': True, 'read_rule_id': True,
                                'write_rule_id': True,'unlink_rule_id': True }}
            
    def onchecked_unlink(self, cr, uid, ids, write, context=None):
        if write==True:
            return {'value': {'create_rule_id': False, 'read_rule_id': True,
                                'write_rule_id': False,'unlink_rule_id': True }}
    def onchecked_read(self, cr, uid, ids, write, context=None):
        if write==False:
            return {'value': {'create_rule_id': False,
                            'write_rule_id': False,'unlink_rule_id': False }}    
    def create(self, cr, uid, vals, context=None):
        obj_id = super(df_document_users_access, self).create(cr, uid, vals,
                                                                context=context)
        self.pool.get('ir.rule').clear_cache(cr, uid) # Limpia el cache de ir.rule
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

    def _get_document_classification_allow(self, cr, uid, args, user, mode = None):
        """
        Retorna una lista de ids de "df.document.classification" a las que el 
        usuarios tiene acceso.
        Es utilizada por las reglas de registro (ir.rule) 
        para determinar la lista de document_classification que el 
        usuarios tiene acceso
        """
        access_pool = self.pool.get('df.document.users.access')
        mode_rule = '%s_rule_id' % mode or 'read'
        access_ids = access_pool.search(cr, uid, [('res_users_id','=',user),
                                                  (mode_rule, '=', True)])
        data = access_pool.browse(cr, uid, access_ids)
        result = [rec.document_classification_id.id for rec in data]
        return result

    def _get_menu_classification_allow(self, cr, uid, args, user):
        """
        Retorna una lista de ids de "df.document.classification" a las que el 
        usuarios tiene acceso.
        Es utilizada por las reglas de registro (ir.rule) 
        para determinar la lista de document_classification que el 
        usuarios tiene acceso
        """
        access_pool = self.pool.get('df.document.users.access')
        records_count = access_pool.search(cr, uid, [('res_users_id','=',user)],count=True)
        result = []
        if not records_count:
            print records_count
            model_data_obj = self.pool.get('ir.model.data')
            model_data_ids = model_data_obj.search(cr, uid,
                      [('name', 'in', ('document_classification_item_menu','df_search_administrative_document_item_menu')), ('model', '=',
                                              'ir.ui.menu')])
            obj_datas_res_id = model_data_obj.browse(cr, uid, model_data_ids)
            result = [rec.res_id for rec in obj_datas_res_id]
        return result
df_document_users()

class df_document_classification(osv.osv):
    _name = 'df.document.classification'
    _description = "Administratives Documents Dossiers"
    _inherit = 'document.directory'
    
    def name_get(self, cr, uid, ids, context=None):
        res = []
        if not self.search(cr,1,[('id','in',ids)]):
            ids = []
        for d in self.browse(cr, 1, ids, context=context):
            s = ''
            d2 = d
            while d2 and d2.parent_id:
                s = d2.name + (s and ('/' + s) or '')
                d2 = d2.parent_id
            res.append((d.id, s or d.name))
        return res

#    def fields_view_get(self, cr, user, view_id=None, view_type='form',
#                                context=None, toolbar=False, submenu=False):
#        res = super(df_document_classification, self).fields_view_get(cr, user,
#                            view_id=view_id, view_type=view_type,
#                            context=context, toolbar=toolbar, submenu=submenu)
#        obj_brw = self.browse(cr, user, context.get('selected_id', False),
#                                                            context=context)

#        if view_type == 'form':
#            if obj_brw.id != 0:
#                if obj_brw.classification_type == '1':
#                    return res
#                result = self.on_change_parent(cr, user, context.get('selected_id', False), obj_brw.parent_id.id, context=context)
#                res["fields"]["classification_type"]["selection"] = result["value"]["classification_type"]
#        return res

#    def read(self, cr, uid, ids, fields=None, context=None, load='_classic_read'):
#        res = super(df_document_classification, self).read(cr, uid, ids, context=context)
#        return res

    def change_parent(self, cr, uid, parent_id, context=None):
        if parent_id == False: return
        obj = self.browse(cr, 1, parent_id)
        if obj.create_uid.id == uid: return
        r = obj.document_users_access_ids
        for rs in r:
            if rs.res_users_id.id == uid:
                if not rs.create_rule_id and not rs.write_rule_id:
                    raise osv.except_osv('Error: ',
                             _("""You do not have access to the dossier"""))


    def on_change_parent(self, cr, uid, ids, parent_id, context=None):
        if parent_id != False:
            self.change_parent(cr, uid, parent_id, context)
            clasi_type = self.read(cr, 1, [parent_id], context=context)
            clasi_type_int = clasi_type[0]['classification_type']
            vals = {'value':{'parent_classification_type': clasi_type_int, 'enabled': 1}}
            if clasi_type_int == '6' or clasi_type_int == '0':
                vals["enabled"] = 0
            return vals
        return {}

    def _get_description_level(self, cr, uid, context=None):
        return [('0', _('Expediente Compuesto')),
                ('1', _('Fondo')),
                ('2', _('Sub Fondo')),
                ('3', _('Seccion')),
                ('4', _('Sub Seccion')),
                ('5', _('Serie')),
                ('6', _('Sub Serie'))]

    _columns = {
         'parent_id': fields.many2one('df.document.classification', 'Parent Dossier',
                            select=1, change_default=True,
                            ondelete="cascade", required=False),
        'child_ids': fields.one2many('df.document.classification', 'parent_id', 'Children'),
        'file_ids': fields.one2many('df.document.administrative', 'parent_id', 'Files'),
        'company_id': fields.many2one('res.company', 'Company', change_default=True),
        'classification_type':  fields.selection(selection=_get_description_level, string='Description level'),
        'parent_classification_type': fields.related('parent_id', 'classification_type', type="char"),
        'code':  fields.char('Code', size=64, required=False, select=1),
        'volu_support':  fields.char('Volume and Support', size=64),
        'parent_left': fields.integer('Left Parent', select=1),
        'parent_right': fields.integer('Right Parent', select=1),
#        'document_administrative_rule_ids': fields.one2many('df.document.administrative.rule',
#                                             'document_classification_id', 'Rules'),
        'document_users_access_ids': fields.one2many('df.document.users.access',
                                             'document_classification_id', 'Share with Users'),
        'ir_model_ids': fields.many2many('ir.model',
                                           'df_document_classification_model',
                                           'classification_id', 'model_id'),
    }
    
    def onchange_users_ids(self, cr, uid, ids, document_security_line_ids, context=None):
        user_ids = []
        for doc_id in document_security_line_ids:            
            if doc_id[0] == 0:
                user_ids.append(doc_id[2]['res_users_id'])
            elif doc_id[0] == 1 and doc_id[2].get('res_users_id', False) != False:
                user_ids.append(doc_id[2]['res_users_id'])
            elif doc_id[0] == 4:
                user_ids.append(self.pool.get('df.document.users.access').read(cr,uid, doc_id[1],['res_users_id'])['res_users_id'])
        print user_ids
        return {'value': {'user_ids': str(user_ids) }}

    def directory_security(self, cr, uid, ids, context=None):
        data_id = self.pool.get('ir.model.data').search(cr, uid, [('name', '=',
                            'df_document_administrative_security_form_view')])
        view_id = self.pool.get('ir.model.data').browse(cr, uid,
                                                        data_id[0]).res_id
        return {
           'name': _('Security Admin!'),
           'view_type': 'form',
           'view_mode': 'form',
           'res_model': 'df.document.administrative.security',
           'view_id': view_id,
           'type': 'ir.actions.act_window',
           'target': 'new',
           'context': {'active_model': 'df.document.administrative.security',
                       'active_id': ids[0]}
        }

    def create(self, cr, user, vals, context=None):
        if 'parent_id' in vals and \
           (not 'document_users_access_ids' in vals or \
           not len(vals['document_users_access_ids'])):
           """
           Utilizado para heredar los permisos del padre y si no se definen
           los permisos. 
           """
           self.change_parent(cr, user, vals['parent_id'], context)
           parent = self.browse(cr, user, vals['parent_id'], context=context)
           vals['document_users_access_ids'] = [
                (0,0,{
                       'res_users_id': rec.res_users_id.id,
                       'create_rule_id': rec.create_rule_id,
                       'write_rule_id': rec.write_rule_id,
                       'unlink_rule_id': rec.unlink_rule_id,
                       'read_rule_id': rec.read_rule_id
                      }) for rec in parent.document_users_access_ids
            ]

        if context.get('is_my_fund', False):
            vals['classification_type'] = '0'
        classification_box_id = super(df_document_classification, self).create(
                                               cr, user, vals, context=context)
        if not context.get('is_my_fund', False):
            drt = self.pool.get('df.document.retention')
            drt.create(cr, user, {
                                  'classification_id': classification_box_id,
                                  'classification_name': vals['name'],
                                  'classification_type': vals.get(
                                  'classification_type', False)
                                  }, context=context)
        return classification_box_id

    def unlink(self, cr, uid, ids, context=None):
        obj_acc = self.pool.get("df.document.users.access")
        for id_self in ids:
            list_ids = obj_acc.search(cr, uid, [("document_classification_id",
                                                                "=", id_self)])
            obj_acc.unlink(cr, uid, list_ids, context=context)

        not_perm = []
        browse_obj = self.browse(cr, uid, ids, context=context)
        for obj in browse_obj:
            if obj.classification_type == "1":
                not_perm.append(obj.id)
        if len(not_perm) > 0:
            raise osv.except_osv(_('Error'),
                                _('Can not erase the fund'))
        return super(df_document_classification, self).unlink(cr,
                                      uid, ids, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        if 'parent_id' in vals:
            self.change_parent(cr, uid, vals['parent_id'], context)
        not_perm = []
        browse_obj = self.browse(cr, uid, ids, context=context)
        for obj in browse_obj:
            if obj.classification_type == "1":
                not_perm.append(obj.id)
        if len(not_perm) > 0 and "classification_type" in vals:
            raise osv.except_osv(_('Error'),
                                _('Can not update the fund'))
        if 'classification_type' in vals:
            if vals.get('classification_type', False) in ('5', '6'):
                document_retention_table = self.pool.get(
                                                     'df.document.retention')
                document_retention_table_ids = document_retention_table.search(
                                            cr, uid,
                                            [('classification_id', 'in', ids)]
                                        )
                print (browse_obj[0])
                if document_retention_table_ids:
                    document_retention_table.write(cr, uid,
                            document_retention_table_ids,
                            {
                                'classification_name': (browse_obj[0]).name,
                                'classification_type': vals.get('classification_type', False)
                            },
                            context=context)
                else:
                    document_retention_table.create(cr, user, {
                                  'classification_id': document_retention_table_ids,
                                  'classification_name': (browse_obj[0]).name,
                                  'classification_type': vals.get('classification_type', False)
                                  }, context=context)
                    
        return super(df_document_classification, self).write(cr, uid, ids,
                                                         vals, context=context)

    def search(self, cr, uid, args, offset=0, limit=None, order=None,
                                                    context=None, count=False):
        return super(df_document_classification, self).search(cr, uid, args,
              offset=0, limit=limit, order=order, context=context, count=count)

df_document_classification()


class df_document_retention(osv.osv):
    _name = "df.document.retention"

    def _get_value(self, cr, uid, context=None):
        return [('1', 'Temporal'),
                ('2', 'Permanente')]

    def write(self, cr, uid, ids, vals, context=None):
        if "time_gf" in vals.keys() and "time_cf" in vals.keys():
            if (int(vals["time_gf"]) + int(vals["time_cf"])) > 30:
                raise osv.except_osv('Error: ', _("The amount of time in the management file and time in the central file should not be greater than 30"))
        elif "time_gf" in vals.keys() and not "time_cf" in vals.keys():
            if (int(vals["time_gf"]) + int(self.browse(cr, uid, ids[0]).time_cf)) > 30:
                raise osv.except_osv('Error: ', _("The amount of time in the management file and time in the central file should not be greater than 30"))
        elif not "time_gf" in vals.keys() and "time_cf" in vals.keys():
            if (int(vals["time_cf"]) + int(self.browse(cr, uid, ids[0]).time_gf)) > 30:
                raise osv.except_osv('Error: ', _("The amount of time in the management file and time in the central file should not be greater than 30"))    
        return super(df_document_retention, self).write(cr, uid, ids, vals,
                                                            context=context)
    _columns = {
        'time_gf':  fields.integer('Time Gestion File', required=False),
        'time_cf':  fields.integer('Time Central File', required=False),
        'value':  fields.selection(selection=_get_value, string='Value',
                                                required=False, select="0"),
        'classification_id': fields.many2one('df.document.classification',
                      'Classification Box', required=True, ondelete="cascade"),
        'classification_name': fields.char('Name', size=64, required=True,
                                                                    select=1),
        'classification_type': fields.char('Description level', size=2),
        'observation': fields.text('Observation', size=255),
    }

    _defaults = {
        'time_gf': 0,
        'time_cf': 0
    }
df_document_retention()


class df_document_backup(osv.osv_memory):
    _name = 'df.document.backup'

    _columns = {
        'filename': fields.char('Path', size=256),
    }

    def onbackup(self, cr, uid, ids, context=None):

        for backup in self.browse(cr, uid, ids):
            print backup.filename
            if not backup.filename:
                raise osv.except_osv('Error', _("""Please enter
                 filename path"""))
            path = backup.filename

        document_storage = self.pool.get('document.storage')
        ids = document_storage.search(cr, uid, [])
        for storage in document_storage.browse(cr, uid, ids):
            doc_folder = storage.path

        head, tail = os.path.split(doc_folder)
        path = os.path.join(path, tail)
        #salvar carpetas y documentos
        try:
            shutil.copytree(doc_folder, path)
        except:
            raise osv.except_osv(_('Document storage not found'), doc_folder)

        #salvar ir.attachment en un CSV
        cr.execute("""
            select id, issue, classification, company_id, 
                      index_content, db_datas, description, parent_id,
                       partner_id, location,
                      means_of_production, datas_fname, store_fname,
                      name, number, procedence_id, user_id, state,
                      responsible_id, support_id, file_size, type,
                      file_type, document_type_id from ir_attachment
        """)

        out = csv.writer(open(path + ".csv", "w"), delimiter=',',
                         quoting=csv.QUOTE_ALL)
        out.writerow(['id', 'issue', 'classification', 'company_id',
                      'index_content', 'db_datas', 'description', 'parent_id',
                       'partner_id', 'location',
                      'means_of_production', 'datas_fname', 'store_fname',
                      'name', 'number', 'procedence_id', 'user_id', 'state',
                      'responsible_id', 'support_id', 'file_size', 'type',
                      'file_type', 'document_type_id'])

        for rec in cr.fetchall():
            out.writerow(rec)

        return {}
df_document_backup()
