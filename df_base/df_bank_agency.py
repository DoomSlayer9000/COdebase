# -*- coding: utf-8 -*-
import addons
import re
from osv import osv, fields
from tools.translate import _
import time
from datetime import datetime, timedelta, date


class df_finance_bank_agency(osv.osv):
    _name = 'res.bank'
    _inherit = 'res.bank'

    _columns = {
                'code':
                    fields.char('Code', size=64,
                                help="Numeric code of Bank Agency."),
                'logo':
                    fields.binary('Logo',
                                  filters='*.png, *.gif, *.jpg, *.bits',
                                  help="Logo of bank agency."),
                'bic_code':
                    fields.char('BIC/Swift code', size=16, 
                                help="Business Identifier Codes/Society for "
                                "Worldwide Interbank Financial "
                                "Telecommunication. Sometimes called Bank "
                                "Identifier Code."),
                'active_date':
                    fields.date('Active date'),
                #partner
                'partner_id':
                    fields.many2one('res.partner', 'Partner'),
                'short_description':
                    fields.related('partner_id', 'short_description', size=255,
                            type='char', string='Denomination'),
                'reeup':
                    fields.related('partner_id', 'reup_code', type='char',
                                                    size=15, string='REEUP', 
                                                    help="Identifier code of State Register of Companies and Units Budgeted."),
                #partner contacts
                'contact_ids':
                    fields.related('partner_id', 'address', string='Contacts',
                            type="one2many", relation="res.partner.address"),
                #bank accounts
                'accounts_ids':
                    fields.one2many('res.partner.bank', 'bank',
                                                            'Bank Accounts'),
    }
    
    _defaults = {
        'active_date':
            fields.date.context_today}

    _sql_constraints = [
          ('name_uniq',
           'unique (name)',
           'The name must be unique!.'),
          ('Code_BIC/Swift_uniq',
           'unique (bic_code)',
           'The code BIC/Swift must be unique!.'),
          ('code_uniq',
           'unique (code)',
           'The code must be unique!.')]

    def create(self, cr, uid, vals, context=None):
        if not vals.get('partner_id', False):
            partner_id = self.pool.get('res.partner').create(cr, uid, {
                        'name': vals.get('name', ''),
                        'reup_code': vals.get('reeup', ''),
                        'short_description': vals.get('short_description', ''),
                        'address': vals.get('contact_ids', False),
                    }, context=context)
            bank_cat = self.pool.get('res.partner.category').search(cr, uid,
                                    [('code', '=', 'BNK')], context=context)
            self.pool.get('res.partner').write(cr, uid, partner_id, {
                        'category_id': [(6, 0, bank_cat)], 'customer': False},
                         context=context)
            vals['partner_id'] = partner_id
        return super(df_finance_bank_agency, self).create(cr, uid, vals,
                                                context)

    def write(self, cr, uid, ids, vals, context=None):
        partner_vals = {}
        if vals.get('name', False):
            partner_vals['name'] = vals.get('name')
        if vals.get('reeup', False):
            partner_vals['reup_code'] = vals.get('reeup')
            del vals['reeup']
        if vals.get('short_description', False):
            partner_vals['short_description'] = vals.get('short_description')
            del vals['short_description']
        if vals.get('contact_ids', False):
            partner_vals['address'] = vals.get('contact_ids')
            del vals['contact_ids']
        partner_obj = self.pool.get('res.partner')
        for bank in self.browse(cr, uid, ids, context):
            partner_obj.write(cr, uid, bank.partner_id.id,
                                               partner_vals, context)
        return super(df_finance_bank_agency, self).write(cr, uid, ids, vals,
                                                     context)

#    def copy(self, cr, uid, id, default=None, context=None):
#        agency = self.browse(cr, uid, id, context=context)
#        if not default:
#            default = {}
#            default = default.copy()
#            default.update({
#                'name': agency['name'] + '(copy)',
#                'short_description': agency['short_description'] +\
#                                '(copy)',
#                'code': agency['code'],
#                'reeup': False
#                })
#        return super(df_finance_bank_agency, self).copy(cr, uid, id, default,
#                                                context)

    def unlink(self, cr, uid, ids, context=None):
        partner_obj = self.pool.get('res.partner')
        partner_ids = []
        for bank in self.browse(cr, uid, ids, context):
            if bank.accounts_ids:
                raise osv.except_osv(_('Warning'), _("The bank agency can not be remove because it has accounts associated"))
            partner_ids.append(bank.partner_id.id)
        partner_obj.unlink(cr, uid, partner_ids, context)
        return super(df_finance_bank_agency, self).unlink(cr, uid, ids,
                                        context)

    def _get_logo(self, cr, uid, context=None):
        pass
#        photo_path = addons.get_module_resource('df_base',
#                                                'images', 'image')
        #return open(photo_path, 'rb').read().encode('base64')

    _defaults = {
        'logo': _get_logo,
    }

    def check_bic_code(self, cr, uid, ids, context=None):
        for obj in self.browse(cr, uid, ids, context=context):
            if obj.bic_code != False:
                if re.match("^(([0-9a-zA-Z]){8,8}|([0-9a-zA-Z]){11,11})$",
                            obj.bic_code) == None:
                    return False
                else:
                    cad = obj.bic_code[:8] + '%'
                    banks = self.search(cr, uid, [('bic_code', 'like', cad)],
                                                            context=context)
                    if len(banks) > 1:
                        return False
            return True

    def check_codes(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.code != False:
            if re.match("^[0-9]+$", obj.code) == None:
                return False
            else:
                return True
            
    
    def _check_active_date(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        resource_object = self.browse(cr, uid, ids[0], context=context)
        today_date = time.strftime('%Y-%m-%d')
        if resource_object.active_date <= today_date:
                #salir porque todo está Ok
            return True
        else:
                #lanza excepción
            return False

    def name_get(self, cr, uid, ids, context=None):
        res = []
        if ids:
            for bank in self.browse(cr, uid, ids, context):
                if bank.code:
                    res.append((bank.id,
                                (bank.code and (bank.code + ' - ') or '') +\
                                bank.name + ' - ' + bank.short_description \
                                if bank.short_description else ""))
            return res
        else:
            return res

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
                              ('short_description', 'ilike', name)] + args,
                              limit=limit, context=context)
        if not ids:
            ids = self.search(cr, user, ['|', '|', ('code', 'ilike', name),
                              ('name', 'ilike', name), ('short_description',
                              'ilike', name)] + args, limit=limit,
                              context=context)
        #fix it ilike should be replace with operator
        return self.name_get(cr, user, ids, context=context)

    _constraints = [
        (check_bic_code,
         'The BIC/Swift code must be unique!.',
         ['bank_bic']),
        (check_codes,
         'The code can only be formed by numbers.',
         ['code']),
        (_check_active_date,
         "The activation date must be equal or minor "
         "of the current date.",
        ['active_date'])

    ]

df_finance_bank_agency()
