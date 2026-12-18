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
import tools


class res_partner_category(osv.osv):
    _name = "res.partner.category"
    _inherit = "res.partner.category"
    _description = 'Partner Category'

    _columns = {
        'code': fields.char('Code', size=15, required=True)
    }
res_partner_category()


class res_partner(osv.osv):
    _name = "res.partner"
    _inherit = "res.partner"
    _description = 'Partner'

    _columns = {
        'short_description': fields.char('Denomination', size=255,
                                    help="Short description of the partner."),
        'reup_code':
            fields.char('REEUP', size=15,
                help="State registration of companies and budgeted units."),
        'nit_code':
            fields.char('NIT', size=15, help="Tax identification number.",
                                                                select=True),
        'phone2':
            fields.related('address', 'phone2', type='char', string='Phone 2'),
        'phone3':
            fields.related('address', 'phone2', type='char', string='Phone 3'),
        'mobile2':
            fields.related('address', 'mobile2', type='char',
                                                            string='Mobile 2'),
        'number':
            fields.related('address', 'number', type='char',
                                                            string='Number'),
        'street3':
            fields.related('address', 'street3', type='char',
                                                            string='Street 3'),
        'state_id':
            fields.related('address', 'state_id', type='many2one',
                           relation='res.country.state', string='State'),
        'municipality_id':
            fields.related('address', 'municipality_id', type='many2one',
                           relation='df.municipality',
                           string='Municipality'),
        'property_product_pricelist_purchase': fields.property(
              'product.pricelist',
              type='many2one',
              relation='product.pricelist',
              domain=[('type', '=', 'purchase')],
              string="Purchase Pricelist",
              view_load=True,
              help="This pricelist will be used, instead of the default one, "
                                    "for purchases from the current partner."),
        }

    _defaults = {
      'customer': lambda self, cr, uid, context={}:
                            context.get('customer', True),
      'supplier': lambda self, cr, uid, context={}:
                            context.get('supplier', False),
                }

    _sql_constraints = [
          ('short_description_uniq',
           'unique (short_description)',
           'The short description must be unique!.')
          ]

#    def create(self, cr, uid, vals, context=None):
#        if not vals.get('address_id', False):
#            address_id = self.pool.get('res.partner.address').create(cr, uid, {
#                'street': vals.get('street', ''),
#                'street2': vals.get('street2', ''),
#                'street3': vals.get('street3', False),
#                'number': vals.get('number', ''),
#                'zip': vals.get('zip', ''),
#                'city': vals.get('city', ''),
#                'state_id': vals.get('state_id', ''),
#                'municipality_id': vals.get('municipality_id', ''),
#                'country_id': vals.get('country_id', ''),
#            }, context=context)
#            vals['address_id'] = address_id
#        return super(res_partner, self).create(cr, uid, vals, context=context)

    def unlink(self, cr, uid, ids, context={}):
        company_obj = self.pool.get('res.company')
        partners = self.browse(cr, uid, ids, context=context)
        partners_ids = [partner.id for partner in partners]
        company_partnes = company_obj.search(cr, uid,
                    [('partner_id.id', 'in', partners_ids)], context=context)
        if len(company_partnes):
            raise osv.except_osv(_('Message: '),
                    _('You are trying to delete a partner that is a company.'))
        else:
            return super(res_partner, self).unlink(cr, uid, ids, context)
        
    def _check_name(self, cr, uid, ids, context=None):    
        actual_partner = self.browse(cr, uid, ids)
        partners = self.search(cr, uid, [('id','not in',ids)])
        for partner in self.browse(cr, uid, partners):
            if partner.name == actual_partner[0].name:
                return False
        return True
     
    def name_get(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if not ids:
            return []
        reads = self.read(cr, uid, ids, ['name', 'parent_id'], context=context)
        res = []
        for record in reads:
            name = record['name']
            if record['parent_id']:
                parent = self.browse(cr, uid, record['parent_id'][0], context=context)
                name = ((parent.name_get()[0][1] + ' / ') or ' ') +  name
            res.append((record['id'], name))
        return res
    
    def on_change_country(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        address = self.pool.get('res.partner.address')
        return address.on_change_country(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def on_change_state(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        address = self.pool.get('res.partner.address')
        return address.on_change_state(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def on_change_municipality(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        address = self.pool.get('res.partner.address')
        return address.on_change_municipality(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def onchange_street(self, cr, uid, ids, street, context={}):
        address = self.pool.get('res.partner.address')
        return address.onchange_street(cr, uid, ids, street, context=context)

    def onchange_street2(self, cr, uid, ids, street2, context={}):
        address = self.pool.get('res.partner.address')
        return address.onchange_street2(cr, uid, ids, street2, context=context)

    def onchange_phone(self, cr, uid, ids, phone, context={}):
        address = self.pool.get('res.partner.address')
        return address.onchange_phone(cr, uid, ids, phone, context=context)

    def onchange_phone2(self, cr, uid, ids, phone2, context={}):
        address = self.pool.get('res.partner.address')
        return address.onchange_phone(cr, uid, ids, phone2, context=context)

    def onchange_mobile(self, cr, uid, ids, mobile, context={}):
        address = self.pool.get('res.partner.address')
        return address.onchange_phone(cr, uid, ids, mobile, context=context)

    def get_default_bank_account(self, cr, uid, ids, currency_id, context={}):
        if isinstance(ids, list):
            result = {}
            for partner in self.browse(cr, uid, ids, context=context):
                currencies = self.pool.get('res.partner.bank').search(cr, uid,
                            [('partner_id', '=', partner.id),
                             ('currency', '=', currency_id),
                             ('default_for_currency', '=', True)],
                            context=context)
                if currencies:
                    result[partner.id] = currencies[0]
                else:
                    currencies = self.pool.get('res.partner.bank').search(cr,
                                uid, [('partner_id', '=', partner.id),
                                      ('currency', '=', currency_id)],
                                                            context=context)
                    if currencies:
                        result[partner.id] = currencies[0]
                    else:
                        result[partner.id] = None
            return result
        if isinstance(ids, (int, long)):
            currencies = self.pool.get('res.partner.bank').search(cr, uid,
                            [('partner_id', '=', ids),
                             ('currency', '=', currency_id),
                             ('default_for_currency', '=', True)],
                            context=context)
            if currencies:
                return currencies[0]
            else:
                currencies = self.pool.get('res.partner.bank').search(cr, uid,
                        [('partner_id', '=', ids),
                         ('currency', '=', currency_id)],
                        context=context)
                if currencies:
                    return currencies[0]
        return None
    
    def _check_recursion(self, cr, uid, ids, context=None):
        level = 100
        while len(ids):
            cr.execute('select distinct parent_id from res_partner where id IN %s',(tuple(ids),))
            ids = filter(None, map(lambda x:x[0], cr.fetchall()))
            if not level:
                return False
            level -= 1
        return True
    
    _constraints = [
                    (_check_name,_("There is already a record with the same name."), ['name']),  
                    (_check_recursion, _("Error ! You cannot create recursive partner."), ['parent_id'])                  
     ]

res_partner()


class res_partner_address(osv.osv):
    _name = "res.partner.address"
    _inherit = "res.partner.address"
    _description = 'Partner Addresses'

    def _name_get_full(self, cr, uid, ids, prop, unknow_none,
                                context={}):
        result = {}
        for rec in self.browse(cr, uid, ids, context=context):
            result[rec.id] = (rec.last_name or '') + ' ' +\
                                (rec.first_name or '')
        return result

    _columns = {
        'name': fields.function(_name_get_full, string='Name', size=128,
                                    type="char", store=True),
        'first_name': fields.char('First name', size=64),
        'last_name': fields.char('Last name', size=64),
        'birthdate': fields.datetime('Birthdate'),
        'function2':  fields.char('Function', size=64),
        'number': fields.char('Number', size=128),
        'street3': fields.char('Street 3', size=128),
        'municipality_id': fields.many2one("df.municipality", 'Municipality',
                                    domain="[('state_id','=',state_id)]"),
        'mobile2': fields.char('Mobile 2', size=64),
        'phone': fields.char('Phone', size=64),
        'phone2': fields.char('Phone 2', size=64),
        'phone3': fields.char('Phone 3', size=64),
    }

    _defaults = {
     'partner_id': lambda self, cr, uid, context={}:
                           context.get('partner_id', ''),
               }
    
    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if not len(ids):
            return []
        res = []
        for r in self.read(cr, user, ids, ['name','zip','country_id', 'state_id', 'partner_id', 'street',
                                           'street2', 'street3', 'number', 'municipality_id']):
            if context.get('contact_display', 'contact')=='partner' and r['partner_id']:
                res.append((r['id'], r['partner_id'][1]))
            else:
                # make a comma-separated list with the following non-empty elements
                if r['state_id']:                    
                    state = r['state_id'][1]
                else:
                    state = False                
                if r['municipality_id']:                    
                    municipality = r['municipality_id'][1]
                else:
                    municipality = False
                if r['country_id']:                    
                    country = r['country_id'][1]
                else:
                    country = False                    
                elems = [ r['name'], r['street'], r['number'], r['street2'], r['street3'], 
                         municipality, state, country]
                addr = ', '.join(filter(bool, elems))
                if (context.get('contact_display', 'contact')=='partner_address') and r['partner_id']:
                    res.append((r['id'], "%s: %s" % (r['partner_id'][1], addr or '/')))
                else:
                    res.append((r['id'], addr or '/'))
        return res

    def on_change_country(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context={}):
        val = {}
        if state_id:
            state = self.pool.get('res.country.state')\
                            .browse(cr, uid, state_id, context=context)
        if municipality_id:
            municipality = self.pool.get('df.municipality')\
                            .browse(cr, uid, municipality_id, context=context)
        if state_id and state.country_id.id != country_id:
            val['state_id'] = False
            val['municipality_id'] = False
        elif municipality_id and municipality.state_id.id != state_id:
            val['municipality_id'] = False
        return {'value': val}

    def on_change_state(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context={}):
        val = {}
        if state_id:
            state = self.pool.get('res.country.state')\
                            .browse(cr, uid, state_id, context=context)
        if municipality_id:
            municipality = self.pool.get('df.municipality')\
                            .browse(cr, uid, municipality_id, context=context)
        if state_id and state.country_id.id != country_id:
            val['country_id'] = state.country_id.id
        if municipality_id and municipality.state_id.id != state_id:
            val['municipality_id'] = False
        return {'value': val}

    def on_change_municipality(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context={}):
        val = {}
        if state_id:
            state = self.pool.get('res.country.state')\
                            .browse(cr, uid, state_id, context=context)
        if municipality_id:
            municipality = self.pool.get('df.municipality')\
                            .browse(cr, uid, municipality_id, context=context)
        if municipality_id and municipality.state_id.id != state_id:
            val['state_id'] = municipality.state_id.id
            val['country_id'] = municipality.state_id.country_id.id
        elif state_id and state.country_id.id != country_id:
            val['country_id'] = state.country_id.id
        return {'value': val}

    def onchange_street(self, cr, uid, ids, street, context={}):
        if not street:
            return {'value': {'number': '',
                              'street2': '',
                              'street3': ''}}

    def onchange_street2(self, cr, uid, ids, street2, context={}):
        if not street2:
            return {'value': {'street3': ''}}

    def onchange_phone(self, cr, uid, ids, phone, context={}):
        if not phone:
            return {'value': {'phone': '', 'phone2': ''}}

    def onchange_phone2(self, cr, uid, ids, phone2, context={}):
        if not phone2:
            return {'value': {'phone3': ''}}

    def onchange_mobile(self, cr, uid, ids, mobile, context={}):
        if not mobile:
            return {'value': {'mobile2': ''}}

res_partner_address()

class CountryState(osv.osv):
    _description="Country state"
    _name = 'res.country.state'
    _inherit = "res.country.state"
    
    _columns = {
        'code': fields.char('State Code', size=64,
            help='The code of the country must be unique.', required=True),
    }
    
    _sql_constraints = [         
         ('code',
          'unique (code)',
          'The code must be unique!.'),
        ('name',
          'unique (name)',
          'The name must be unique!.')
         ]
     
CountryState()

class Country(osv.osv):
    _name = 'res.country'
    _inherit = "res.country"
    _description = 'Country'
    
       
    def write(self, cursor, user, ids, vals, context=None):        
        if 'name' in vals:
            countries = self.search(cursor, user, [('id','not in',ids)])
            for country in self.browse(cursor, user, countries):
                if country.name == vals['name']:
                    raise osv.except_osv(_('Error: '), _('The name of the country must be unique !'))                
        return super(Country, self).write(cursor, user, ids, vals,
                context=context)
        
    _defaults = {
        'address_format': _("%(calle)s\n%(calle2)s\n%(ciudad)s,%(código_provincia)s %(código_postal)s\n%(nombre_país)s"),
    }
    
Country()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
