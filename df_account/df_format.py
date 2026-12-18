# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################


from osv import osv, fields
from tools.translate import _
import decimal_precision as dp
import tools


class df_format(osv.osv):
    """
    Class purpose:
        - Solution accounting class account format of the Company 'Desoft'.

    Type of inheritances used:
        - None.

    Inheritance Purpose:
        - None.

    Inherited model:
        - none

    Model Fields:
        - code: { type: (char), help: (Reference for account format) }
        
        - name: { type: (char), help: (Name of the account format) }
        
        - active: { type: (boolean), help: (If the active field is set to False, it will allow you to
                                            hide the account format without removing it) }
        
        - company_id: { type: (many2one), help: (Company belonging to the format of the accounts) }
        
        - state: { type: (selection), help: (Internal Type format.
                                            Incomplete: Format no ready for use.
                                            Complete: Format ready for use.) }
         
         - separator: { type: (selection), help: (Character that separates the levels of accounts) }
         
         - account_id: { type: (one2many), help: (Format Account) }

    Restrictions:
        - none

    Related Views:
        - df_view_account_format_form: {type : (form), inherit_id : (), redefinition_type: () }
        
        - df_view_account_format_list: {type : (tree), inherit_id : (), redefinition_type: () }

    """
    _name = 'df.format'
    _description = "Desoft account format solution for Cuba companies"
    _parent_order = "name"

    _columns = {
        'code':
            fields.char('Code',  size=6, required=True,
            help="Reference for account format."),
        'name':
            fields.char('Name', size=50, required=True, select=True,
            help="Name of the account format."),
        'active':
            fields.boolean('Active', select=2,
           help="If the active field is set to False, it will allow you to "
                "hide the account format without removing it."),
        'company_id':
            fields.many2one('res.company', 'Company', required=True,
            help="Company belonging to the format of the accounts."),
        'state':
            fields.selection([('incomplete', 'Incomplete'),
                              ('complete', 'Complete')], 'State',
                             required=True,
             help="Internal Type format. \n"
                   "Incomplete: Format no ready for use.\n"
                   "Complete: Format ready for use."),
        'separator':
            fields.selection([('-', '-'),
                              ('*', '*'),
                              ('+', '+'),
                              ('.', '.'),
                              ('_', '_'),
                              ('@', '@'),
                              ('#', '#'),
                              ('  ', 'without separator')],
                             'Separator',  required=True,
            help="Character that separates the levels of accounts."),
        'account_id':
            fields.one2many('account.account', 'format_id',
                            'Format Account'),
                }

    _sql_constraints = [('company_format_uniq',
                          'unique(id, company_id)',
                          'Company must have format unique!')]

    _defaults = {
        'active': True,
        'state': 'incomplete',
        'company_id': lambda s, cr, uid, c: \
        s.pool.get('res.company')._company_default_get(cr, uid,
                                            'df.format', context=c),
        'separator': '-',
    }
df_format()


class df_format_line(osv.osv):
    """
    Class purpose:
        - Solution accounting class account format line of the Company 'Desoft'.

    Type of inheritances used:
        - None.

    Inheritance Purpose:
        - None.

    Inherited model:
        - none

    Model Fields:
        - code: { type: (char), help: (Reference for account format line) }
        
        - descendants: { type: (function), help: (Descendants) }
        
        - name: { type: (char), help: (Level name of the account format) }
        
        - length_level: { type: (integer), help: (Longitude format level) }
        
        - format_id: { type: (many2one), help: (Format belonging to the accounts format line) }
        
        - type: { type: (selection), help: (Internal Type format) }
        
        - parent_id: { type: (many2one), help: (Parent identifier) }
        
        - child_parent_ids: { type: (one2many), help: (Children) }
        
        - parent_left: { type: (integer), help: (Parent Left) }
        
        - parent_right: { type: (integer), help: (Parent Right) }
        
        - level: { type: (function), help: (Level of account format) }
        
        - account_id: { type: (one2many), help: (Account Format) }
        
        - type_last_descendant: { type: (function), help: (Type Last Descendant) }

    Restrictions:
        - none

    Related Views:
        - df_format_line_filter: {type : (search), inherit_id : (), redefinition_type: () }
        
        - df_view_account_format_line_form: {type : (form), inherit_id : (), redefinition_type: () }
        
        - df_view_account_format_line_list: {type : (tree), inherit_id : (), redefinition_type: () }

    """
    _name = 'df.format.line'
    _description = "Desoft account format line solution for Cuba companies"
    _parent_order = "code"
    _parent_store = True

    def _get_level(self, cr, uid, ids, field_name, arg, context=None):
        '''
        Function _get_level: Function that get level of the node.
        @param field_name: Field Name
        @return: Returns a numeric.
        '''
        res = {}
        for format_account in self.browse(cr, uid, ids, context=context):
            level = 1
            parent = format_account.parent_id
            while parent:
                level += 1
                parent = parent.parent_id
            res[format_account.id] = level
        return res

    def _get_descendants(self, cr, uid, ids, field_name, arg, context=None):
        '''
        Function _get_descendants: Function that get a list of
                                  descendants.
        @param field_name: Field Name
        @return: Returns a dictionary that contains nodes next to a list of
                 their descendants.
        '''
        result = {}
        for local in self.browse(cr, uid, ids, context=context):
            result[local.id] = self.search(cr, uid, [
                                ('parent_left', '>', local.parent_left),
                                ('parent_right', '<', local.parent_right)],
                                     context=context)
        return result

    def _get_type_last_descendant(self, cr, uid, ids, field_name, arg,
                                                             context=None):
        '''
        Function _get_descendants: Function that get a list of descendants.
        @param field_name: Field Name
        @return: Returns a dictionary that contains nodes next to a list of \
                 their descendants.
        '''
        result = {}
        for local in self.browse(cr, uid, ids, context=context):
            list_ids = self.search(cr, uid, [
                                ('parent_left', '>', local.parent_left),
                                ('parent_right', '<', local.parent_right),
                                ('type', '=', 'normal')],
                                     context=context)
            if list_ids:
                result[local.id] = True
            else:
                result[local.id] = False
        return result

    _columns = {
        'code':
            fields.char('Code',  size=6, required=True,
            help="Reference for account format line."),
        'descendants':
                fields.function(_get_descendants, type='text',
                                        string="Descendants"),
        'length_level':
           fields.integer('Length level',  size=4, required=True,
           help="Longitude format level."),
        'type':
            fields.selection([('view', 'View'), ('normal', 'Normal')], 'Type',
                             required=True,
             help="Internal Type format. \n"
                   "view: Nodes that support more levels.\n"
                   "normal: End node format.\n"
                   "example:\n "
                   "name: Control     code: 01 type: view \n"
                   "name: SubControl  code: 02 type: view \n"
                   "name: Analysis    code: 01 type: normal \n"),
        'format_id': fields.many2one('df.format',
                                      'Format', select=True,
                            ondelete='cascade',
                    help="Format belonging to the accounts format line."),
        'parent_id':
            fields.many2one('df.format.line', 'Parent', ondelete='cascade',
            help="Parent identifier.", domain="[('type', '!=', 'normal'),"
            "('id', '!=' , id),"
            "('id', 'not in', descendants),"
            "('child_parent_ids', '=', False)]"),
        'child_parent_ids': fields.one2many('df.format.line',
                                            'parent_id', 'Children'),
        'parent_left': fields.integer('Parent Left', select=1),
        'parent_right': fields.integer('Parent Right', select=1),
        'name':
            fields.char('Name', size=50, required=True, select=True,
            help="Level name of the account format."),
        'level':
            fields.function(_get_level, string='Level', method=True,
                            type='integer', store=True,
            help="Level of account format."),
        'account_id':
            fields.one2many('account.account', 'format_id', 'Account Format'),
        'type_last_descendant': fields.function(_get_type_last_descendant,
                        type='boolean', string="Type Last Descendant"),

    }

    _defaults = {
        'type': 'view',
        'length_level': 1,
    }

    def _get_node_level_init(self, cr, uid, obj_id, context=None):
        '''
        Function _get_node_level_init: Function that get the node initial.
        @param obj_id: object
        @return: Returns id of the node initial.
        '''
        format_line_obj = self.pool.get('df.format.line').browse(cr, uid,
                                                    obj_id, context=context)
        if not format_line_obj.parent_id:
            return obj_id
        else:
            return self._get_node_level_init(cr, uid,
                                        format_line_obj.parent_id.id, context)

    def onchange_parent_id(self, cr, uid, ids, parent_id, context=None):
        '''
        Function onchange_parent_id: Function that controls the code 
                                    change to create accounts.
        @param parent_id: parent identifier,
        @return: Returns a dict that contains definition for level field.
        '''
        res = {}
        res['value'] = {}
        if parent_id:
            level = self.browse(cr, uid, parent_id, context).level + 1
            res['value']['level'] = level
        return res

    def create(self, cr, uid, vals, context=None):
        '''
        Function create: Redeploying the function 'create' to save
                         the 'state' of the account format'.
        @param vals: the current values for all fields to save,
        @return: Returns the function 'create' with the new values​​.
        '''
        res = {}
        var_type = vals.get('type', False)
        if vals.get('parent_id', False):
            var_parent_id = vals.get('parent_id', False)
            var_node_init = self._get_node_level_init(cr, uid,
                                                var_parent_id, context)
            format_obj = self.pool.get('df.format')
            var_format_id = self.pool.get('df.format').search(cr, uid, [
                        ('format_lines_id', '=', var_node_init)])
            if var_format_id:
                if var_type == 'normal':
                    res['state'] = 'complete'
                    format_obj.write(cr, uid, var_format_id[0], res, context)
                else:
                    res['state'] = 'incomplete'
                    format_obj.write(cr, uid, var_format_id[0], res, context)
        return super(df_format_line, self).create(cr, uid, vals,
                                                      context=context)

    def obtain_accounts(self, cr, uid, fl_id, context=None):
        '''
        Function obtain_accounts: Function that find the account belong 
                                  to format line.
        @param fl_id: the current values for format line
        @return: Returns list account object.
        '''
        init_node_id = self._get_node_level_init(cr, uid, fl_id,\
                                                     context=context)
        format_id = self.pool.get('df.format').search(cr, uid, [
                    ('format_lines_id', '=', init_node_id)])
        if (format_id is None):
            acc_ids = self.pool.get('account.account').search(cr, uid, [
                                                                        ('format_id', '=', format_id[0])])
            accs = self.pool.get('account.account').browse(cr, uid, acc_ids,\
                                                           context=context)
            return accs
        
        return None;

    def write(self, cr, uid, ids, vals, context=None):
        '''
        Function create: Redeploying the function 'write' to save
                         the 'code' which is of type 'read only'.
        @param vals: the current values for all fields to save
        @return: Returns the function 'write' with the new values​​.
        '''
        res = {}
        level = 0
        if context is None:
            context = {}
        write = True
        fl_length_level = vals.get('length_level', False)

        if fl_length_level:
            accs = self.obtain_accounts(cr, uid, ids[0], context=context)
            format_line = self.browse(cr, uid, ids[0], context)
            if accs:
                for acc in accs:
                    if acc.level == format_line.level:
                        if len(acc.user_code) > fl_length_level:
                            write = False
        if write:
            if vals.get('parent_id', False):
                parent_id = vals.get('parent_id', False)
                level = self.browse(cr, uid, parent_id, context).level + 1
                vals['level'] = level
            else:
                vals['level'] = level
            super(df_format_line, self).write(cr, uid, ids, vals,\
                                                             context=context)
            childs = self._get_descendants(cr, uid, ids, None, None, context)
            if childs:
                vals1 = {}
                super(df_format_line, self).write(cr, uid, childs, vals1,\
                                                                     context)
            #change state account format
            var_parent_id = None
            var_type = vals.get('type', False)
            if vals.get('parent_id', False) or 'parent_id' in vals:
                var_parent_id = vals.get('parent_id', False)
            if var_parent_id != None:
                var_node_init = self._get_node_level_init(cr, uid,
                                                    var_parent_id, context)
                format_obj = self.pool.get('df.format')
                var_format_id = self.pool.get('df.format').search(cr, uid, [
                            ('format_lines_id', '=', var_node_init)])
            #var_format_id = self.browse(cr, uid, var_node_init, context).id
                if var_format_id:
                    if var_type == 'normal':
                        res['state'] = 'complete'
                        format_obj.write(cr, uid, var_format_id, res, context)
                    else:
                        res['state'] = 'incomplete'
                        format_obj.write(cr, uid, var_format_id, res, context)
            else:
                var_parent_id = self.browse(cr, uid, ids, context)[0].\
                                                                parent_id.id
                if var_parent_id:
                    var_node_init = self._get_node_level_init(cr, uid,
                                                    var_parent_id, context)
                else:
                    var_node_init = self.browse(cr, uid, ids, context)[0].id
                format_obj = self.pool.get('df.format')
                var_format_id = self.pool.get('df.format').search(cr, uid, [
                            ('format_lines_id', '=', var_node_init)])
                if var_format_id:
                    if var_type == 'normal':
                        res['state'] = 'complete'
                        format_obj.write(cr, uid, var_format_id[0], res, \
                                                                    context)
                    else:
                        res['state'] = 'incomplete'
                        format_obj.write(cr, uid, var_format_id[0], res, \
                                                                    context)
        else:
            raise osv.except_osv(_('Invalid action !'), _('You can not '\
              'modify the following format line due to the '\
              'accounts of the same level linked to the format of it '\
              'present a uppermost user_code length'))

        return True

    def unlink(self, cr, uid, ids, context=None):
        '''
        Function unlink: Redeploying the function 'unlink' to delete
                         node format line'.
        @return: Returns to delete node.
        '''
        unlink_ids = []
        msg = ''
        trigger = False
        trigger1 = False

        for id in ids:
            accs = self.obtain_accounts(cr, uid, id, context=context)
            format_line = self.browse(cr, uid, ids[0], context)
            if (accs is not None):
                for acc in accs:
                    if acc.level >= format_line.level:
                        trigger = True
                        trigger1 = True
            if not trigger:
                unlink_ids.append(id)
                res = {}
                res['type'] = 'normal'
                if format_line.parent_id:
                    list_id = []
                    list_id.append(format_line.parent_id.id)
                    self.write(cr, uid, list_id, res,context=context)
            else:
                msg += '\ncode: %s' % (format_line.code)

            trigger = False

        if unlink_ids:
            cr.execute('delete from df_format_line where id IN %s', \
                                                    (tuple(unlink_ids),))
        if trigger1:
            raise osv.except_osv(_('Invalid action !'), _('You can not ' \
              'eliminate the following format line(s) because the '\
              'accounts linked to the format of it present a '\
              'lowermost level or the same of the aforementioned format '\
              'line(s):\n' + msg))

        return True

df_format_line()


class df_format_inherit(osv.osv):
    """
    Class purpose:
        - Solution accounting class account format of the Company 'Desoft'.
          Solution accounting class accounts of the Company 'Desoft', by extension
          class that inherits from the class of original bills 'OpenERP'. Add the
          attribute to the nature of the accounts, important to know the meaning 
          of the account balances.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Format of OpenERP.

    Inherited model:
        - df.format

    Model Fields:
        none

    Restrictions:
        - none

    Related Views:
        none

    """
    _name = 'df.format'
    _inherit = 'df.format'
    _description = "Desoft account format solution for Cuba companies"

    _columns = {
    'format_lines_id': fields.many2one('df.format.line',
                   'Format Lines',
                   domain="[('parent_id', '=', False),\
                   ('type_last_descendant','=', True)]",
                   help="Definition of the internal structure that conforms "
                   "the formats of accounts. For example longitude of the "
                   "code of the accounts according to their level, and "
                   "quantity of available levels for their use."),
            }

    def _check_descendants_level_end(self, cr, uid, ids,
                                 context=None):
        '''
        Function check_user_code_account: Function that checks the
                                          user_code field to validate
                                          the required format in Cuba.
        @return: Returns whether it meets the format.
        '''
        res = {}
        format_line_obj = self.pool.get('df.format.line').browse(cr, uid, ids,
                                                            context=context)
        if not format_line_obj.parent_id and format_line_obj.type != 'view':
            return True
        else:
            res = self.pool.get('df.format.line').search(cr, uid, [
                        ('parent_left', '>', format_line_obj.parent_left),
                        ('parent_right', '<', format_line_obj.parent_right),
                        ('type', '!=', 'view')])
        if res:
            return True
        else:
            return False

    def _update_state_format(self, cr, uid, context=None):
        '''
        Function _update_state_format: Function that update the state of format, when the 
                                       format line tree is complete .
        @return: Returns True if update the state of format.
        '''
        vals = {}
        vals['values'] = {}
        format_obj_ids = self.pool.get('df.format').search(cr, uid, [])
        for res in format_obj_ids:
            bool_flag = self._check_descendants_level_end(cr, uid,
                           res, context=context)
            if bool_flag:
                vals['state'] = 'complete'
            else:
                vals['state'] = 'incomplete'
            self.write(cr, uid, res, vals, context=None)
        return True

    def update_format_account(self, cr, uid, format_id, separator,
                              context=None):
        '''
        Function update_format_account: Function that update the 
                                        account code, when the 
                                        separator of format is changed .
        @param format_id: id format that change,
        @param separator: new separator format,
        @return: Returns True if update the account code.
        '''
        ids_account = self.pool.get('account.account').search(cr, uid,
                        [('format_id', 'in', [format_id])], context=context)

        for obj_account in self.pool.get('account.account').browse(cr, uid,
                                            ids_account, context=context):
            vals = {}

            if obj_account['code'].find('-') != -1:
                vals['code'] = obj_account['code'].replace('-', str(separator))
                self.pool.get('account.account').write(cr, uid, obj_account.id,
                                                       vals, context=None)

            elif obj_account['code'].find('*') != -1:
                vals['code'] = obj_account['code'].replace('*', str(separator))
                self.pool.get('account.account').write(cr, uid, obj_account.id,
                                                       vals, context=None)

            elif obj_account['code'].find('+') != -1:
                vals['code'] = obj_account['code'].replace('+', str(separator))
                self.pool.get('account.account').write(cr, uid, obj_account.id,
                                                       vals, context=None)

            elif obj_account['code'].find('.') != -1:
                vals['code'] = obj_account['code'].replace('.', str(separator))
                self.pool.get('account.account').write(cr, uid, obj_account.id,
                                                       vals, context=None)

            elif obj_account['code'].find('_') != -1:
                vals['code'] = obj_account['code'].replace('_', str(separator))
                self.pool.get('account.account').write(cr, uid, obj_account.id,
                                                       vals, context=None)

            elif obj_account['code'].find('@') != -1:
                vals['code'] = obj_account['code'].replace('@', str(separator))
                self.pool.get('account.account').write(cr, uid, obj_account.id,
                                                       vals, context=None)

            elif obj_account['code'].find('#') != -1:
                vals['code'] = obj_account['code'].replace('#', str(separator))
                self.pool.get('account.account').write(cr, uid, obj_account.id,
                                                       vals, context=None)

            elif obj_account['code'].find('  ') != -1:
                vals['code'] = obj_account['code'].replace('  ',
                                                           str(separator))
                self.pool.get('account.account').write(cr, uid, obj_account.id,
                                                       vals, context=None)

        return True

    def create(self, cr, uid, vals, context=None):
        '''
        Function create: Redeploying the function 'create' to save
                         the 'state' of the account format'.
        @param vals: the current values for all fields to save,
        @return: Returns the function 'create' with the new values​​.
        '''
        res = {}
        res['value'] = {}
        if 'format_lines_id' in vals:
            if vals.get('format_lines_id', False):
                bool_flag = self._check_descendants_level_end(cr, uid,
                                    vals['format_lines_id'], context=context)
                if bool_flag:
                    vals['state'] = 'complete'
                else:
                    vals['state'] = 'incomplete'
            else:
                vals['state'] = 'incomplete'
        return super(df_format, self).create(cr, uid, vals,
                                                      context=context)

    def write(self, cr, uid, ids, vals, context=None):
        '''
        Function create: Redeploying the function 'write' to save
                         the 'state' of the account format'.
        @param vals: the current values for all fields to save
        @return: Returns the function 'write' with the new values​​.
        '''
        res = {}
        res['value'] = {}
        if 'format_lines_id' in vals:
            if vals.get('format_lines_id', False):
                bool_flag = self._check_descendants_level_end(cr, uid,
                                    vals['format_lines_id'], context=context)
                if bool_flag:
                    vals['state'] = 'complete'
                else:
                    vals['state'] = 'incomplete'
            else:
                vals['state'] = 'incomplete'
        if 'separator' in vals:
            self.update_format_account(cr, uid, ids, vals['separator'],
                                       context)
        return super(df_format, self).write(cr, uid, ids, vals,
                                                     context=context)

    def unlink(self, cr, uid, ids, context=None):
        '''
        Function unlink: Redeploying the function 'unlink' to delete
                         node format line'.
        @return: Returns to delete node.
        '''
        unlink_ids = []

        for id in ids:
            format = self.browse(cr, uid, id, context=context)
            format_line = format.format_lines_id
            unlink_ids.append(format_line.id)
            if format_line:
                des_ids = format_line._get_descendants(None, None, context=context)
                for id in des_ids[format_line.id]:
                    unlink_ids.append(id)
                if unlink_ids:
                    cr.execute('delete from df_format_line where id IN %s', \
                                                            (tuple(unlink_ids),))
        return super(df_format, self).unlink(cr, uid, ids, context=context)

df_format_inherit()

