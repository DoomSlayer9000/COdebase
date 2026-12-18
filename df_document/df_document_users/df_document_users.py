# -*- coding: UTF-8 -*-
from osv import osv
from osv import fields
import re

class df_document_users(osv.osv):
    _inherit = 'res.users'
    _name = 'res.users'

    _columns = {
        'confirm_password': fields.char('Confirm password', size=64),
        'address' : fields.char('Address', size=120),
        'phone_home': fields.char('Home phone', size=64),
        'phone_job': fields.char('Job phone', size=64),
        'credential': fields.char('Credential', size=20,
                      help="Only alphanumeric without spaces. Ex: cred_123"),
        'locator': fields.char('Locator', size=64),
        'context_home_id': fields.integer('Home Folder id'),
    }



    def validate_phone_home(self, cr, uid, ids):
        for user in self.browse(cr, uid, ids):
            if not user.phone_home:
                return True
            if user.phone_home:
                if re.match("^[(]?[2-9]{1}[0-9]{2}[)]?[-|.| ]?[0-9]{3}[-|.| ]?[0-9]{4}$",
                      user.phone_home):
                    return True
            return False

    def validate_phone_job(self, cr, uid, ids):
        for user in self.browse(cr, uid, ids):
            if not user.phone_job:
                return True
            if user.phone_job:
                if re.match("^[(]?[2-9]{1}[0-9]{2}[)]?[-|.| ]?[0-9]{3}[-|.| ]?[0-9]{4}$",
                      user.phone_job):
                    return True
            return False
     
    _constraints = [(validate_phone_home, 'Home phone number format error', ['phone_home']),
                    (validate_phone_job, 'Job phone number format error', ['phone_job'])]                                     

    def _get_group(self, cr, uid, context=None):
        return []

    _defaults = {
        'groups_id': _get_group
    }

    def _check(self, cr, uid, np, cp, context):
        if np != cp:
            raise osv.except_osv('Error: ', 'Las contraseñas no coinciden.')
        return True

    #add custom code initialization here
    def create(self, cr, uid, vals, context=None):
        if 'new_password' in vals and 'confirm_password' in vals:
            self._check(cr, uid, vals['new_password'],
                        vals['confirm_password'], context)
            del vals['confirm_password']

        document_directory = self.pool.get('document.directory')
        if 'login' in vals:
            vals['context_home_id'] = document_directory.create(cr, uid,
                                    {'name': vals['login']}, context=context)

        user_id = super(df_document_users, self).create(cr, uid, vals,
                                                        context=context)
        return user_id

    def write(self, cr, uid, ids, vals, context=None):
        self._check(cr, uid, vals.get('new_password', False), vals.get('confirm_password', False), context)
        if vals.get('confirm_password', False):
            vals['confirm_password'] = None
        document_directory = self.pool.get('document.directory')
        login = self.browse(cr, uid, ids, context=context)
        if(isinstance(ids, list)):
            login = login[0].login
        else:
            login = login.login
        document_directory_ids = document_directory.search(cr, uid, [('name', '=', login), ('parent_id', '=', False)])

        if len(document_directory_ids) and vals.get('login', False):
            document_directory.write(cr, uid, document_directory_ids, {'name': vals.get('login', False)}, context=context)
        
        return super(df_document_users, self).write(cr, uid, ids, vals, context=context)
                
    def unlink(self, cr, uid, ids, context=None):
        document_directory = self.pool.get('document.directory')
        home_id = self.browse(cr, uid, ids)[0].login
        document_directory_ids = document_directory.search(cr, uid, [('name', '=', home_id),('parent_id', '=', False)])
        
        if len(document_directory_ids):
            document_directory.unlink(cr, uid, document_directory_ids, context=context)
        return super(df_document_users, self).unlink(cr, uid, ids, context=context)        
        
df_document_users()


