# -*- coding: UTF-8 -*-
from osv import osv
from osv import fields
import re


class df_document_users(osv.osv):
    _inherit = 'res.users'
    _name = 'res.users'
    
    _columns = {
        'mail_folder_id': fields.integer('Mail Folder id'),
    }
    
    def init(self, cr):
        uid = 1 #admin user
        document_directory = self.pool.get('document.directory')
        res_users = self.pool.get('res.users')
        ids = res_users.search(cr, uid, [])
        for user in res_users.browse(cr, uid, ids):
            if not document_directory.search(cr, uid, [('parent_id', '=',
                                        user.login), ('name', '=', 'correo')]):
                val_mail_folder_id = document_directory.create(cr, uid, {
                 'name': 'correo', 'parent_id': document_directory.search(cr,
                                        uid, [('name', '=', user.login)])[0]})
                res_users.write(cr, uid, user.id, {
                           'mail_folder_id': val_mail_folder_id})


    _defaults = {

    }


    #add custom code initialization here
    def create(self, cr, uid, vals, context=None):
        
        user_id = super(df_document_users, self).create(cr, uid, vals,
                                                        context=context)
        user_obj = self.pool.get('res.users')
        user_browse = self.browse(cr, uid, user_id)
        
        
        document_directory = self.pool.get('document.directory')
        mail_folder_id = document_directory.create(cr, uid,
                    {'name': 'correo', 'parent_id': document_directory.search(cr,
                    uid, [('name', '=', user_browse.login)])[0]}, context=context)
        self.write(cr, uid, user_id, {'mail_folder_id': mail_folder_id})

        
        return user_id

    def write(self, cr, uid, ids, vals, context=None):
        document_directory = self.pool.get('document.directory')
        document_directory_ids = document_directory.search(cr, uid,
                           [('parent_id', '=', vals.get('login', False)),
                            ('name', '=', 'correo')])
        if len(document_directory_ids) and vals.get('login', False):
            document_directory.write(cr, uid, document_directory_ids, {
                   'name': vals.get('mail_folder_id', False)}, context=context)

        return super(df_document_users, self).write(cr, uid, ids, vals,
                                                        context=context)
                
    def unlink(self, cr, uid, ids, context=None):
        
        document_directory = self.pool.get('document.directory')
        home_id = self.browse(cr, uid, ids)[0].context_home_id
        document_directory_ids = document_directory.search(cr, uid, [('name', '=', 'correo'), ('parent_id', '=', home_id)])
        
        if len(document_directory_ids):
            print document_directory_ids
            print ids
            document_directory.unlink(cr, uid, document_directory_ids, context=context)

        return super(df_document_users, self).unlink(cr, uid, ids, context=context)        
        
df_document_users()


