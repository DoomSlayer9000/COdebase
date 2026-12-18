# -*- coding: utf-8 -*-

from osv import osv, fields
from tools.translate import _


class df_bank_account_category(osv.osv):
    _name = 'res.partner.bank.type'
    _inherit = 'res.partner.bank.type'
    _description = 'Bank account category'
    _rec_name = 'code'
    _columns = {
               # base objects grouped fields
               'denomination': fields.char('Denomination', size=64),
               'account_ids': fields.one2many('res.partner.bank', 'state',
                             'Bank Accounts'),
               'active': fields.boolean('Active'),
    }
    _sql_constraints = [
                        ('name_uniq',
                         'unique (name)',
                         'The name must be unique!.'),
                        ('code_uniq', 'unique (code)',
                         'The code must be unique!.'),
                        ('denomination_uniq',
                         'unique (denomination)',
                         'The denomination must be unique!.'), ]
    _defaults = {
                'active': True,
    }

    def	copy(self, cr, uid, ids, default=None, context=None):
        account_category = self.browse(cr, uid, id, context=context)
        if not default:
            default = {}
            default = default.copy()
            default.update({
                            'code': account_category['code'] + '(copy)',
                            'name': account_category['name'] + '(copy)',
                            'denomination': account_category['denomination'] +\
                                    '(copy)', 'account_ids': False})
        return super(df_bank_account_category, self).copy(cr, uid, ids,
                                    default, context)

    def unlink(self, cr, uid, ids, context=None):
        category = self.browse(cr, uid, ids, context=context)[0]
        account = self.pool.get('res.partner.bank')
        account_ids = account.search(cr, uid, [], context=context)
        account_objs = account.browse(cr, uid, account_ids, context=context)

        for obj in account_objs:
            if(obj.state.id == category.id):
                raise osv.except_osv('Warning', 'You can not delete this' + \
                      'because this category associated bank accounts')

        return super(df_bank_account_category, self).unlink(cr, uid,
                                    ids, context)

    def name_get(self, cr, uid, ids, context=None):
        result = []
        if ids:
            for category in self.browse(cr, uid, ids, context):
                if category.denomination:
                    result.append((category.id, (category.code and \
                    (category.code + ' - ') or '') + (category.denomination + \
                                     ' - ' + category.name)))
            return result
        else:
            return result

    def name_search(self, cr, user, name, args=None, operator='ilike',
                        context=None, limit=10000):
        if not args:
            args = []
        if context is None:
            context = {}
        ids = []
        if name:
            ids = self.search(cr, user, ['|', '|', ('code', 'ilike', name),
                            ('name', 'ilike', name),
                       ('denomination', 'ilike', name)] + \
                        args, limit=limit, context=context)
        if not ids:
            ids = self.search(cr, user, ['|', '|', ('code', 'ilike', name),
                                         ('name', 'ilike', name),
                                         ('denomination', 'ilike', name)] + \
                        args, limit=limit, context=context)
        #fix it ilike should be replace with operator

        return self.name_get(cr, user, ids, context=context)

df_bank_account_category()
