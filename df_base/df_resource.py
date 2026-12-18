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

from osv import fields, osv
from tools.translate import _
from datetime import datetime
from datetime import date


class resource_resource(osv.osv):
    _name = "resource.resource"
    _inherit = "resource.resource"
    _description = "resource"
    
    
    
    _columns = {
        'name': fields.char("Name", size=64, required=True),
        'user_id': fields.many2one('res.users', 'User', help="Related user "
                                "name for the resource to manage its access."),
        'code': fields.char('Code', size=16, help="Alphanumeric code that can contain up to 16 characters.", required=True),
        'resource_type': fields.selection([('user', 'Human'),
                                           ('material', 'Material'),
                                           ('local', 'Infrastructure')],
                                          'Resource Type', required=True),
        'general_descriptions': fields.text('General descriptions',
                            help="General descriptions of resources code."),
        'photo': fields.binary('Photo'),
        'company_id': fields.many2one('res.company', 'Company'),
        'technical_state': fields.selection([('neither', 'Neither'),
                                            ('in_use', 'In use'),
                                            ('broke', 'Broke'),
                                            ('on_reparation', 'On reparation'),
                                            ('others', 'Others')],
                                            'Technical state', required=True,
                            help="The different technical state of an active"),
        }

    _defaults = {
        'resource_type': 'user',
        'technical_state': 'in_use',
        'time_efficiency': 1,
        'active': True,
        'company_id': lambda self, cr, uid, context:
                                self.pool.get('res.company').
                                    _company_default_get(cr, uid,
                                        'resource.resource', context=context)                                  
                 
    }
                 
    def _check_unique_code(self, cr, uid, ids, context=None):
        resource = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('code', '=', resource.code), ('company_id', '=', resource.company_id.id), ('resource_type', '=', resource.resource_type), ('id', '!=', resource.id)], context=None, count=True)
        if count == 0:
            return True
        else:
            return False

    _constraints = [
       (_check_unique_code, 'The code must be unique per type for each company!',
           ['code'])                
       ]
    
    
    
resource_resource()


class df_local(osv.osv):
    _name = "df.local"
    _inherits = {"resource.resource": "resource_id"}
    _description = "local"
    _parent_store = True

    def _get_descendants(self, cr, uid, ids, prop, unknow_none,
                         context=None):
        result = {}
        for local in self.browse(cr, uid, ids, context=context):
            result[local.id] = self.search(cr, uid, [
                                ('parent_left', '>', local.parent_left),
                                ('parent_right', '<', local.parent_right)],
                                     context=context)
        return result

    _columns = {
        'parent_left': fields.integer('Parent Left', select=True),
        'parent_right': fields.integer('Parent Right', select=True),
        'partner_company_id':
            fields.related('company_id', 'partner_id', type='many2one',
                               relation='res.partner', string='Partner'),
        'resource_id':
            fields.many2one('resource.resource', 'Resource',
                                 ondelete='cascade', required=True),
        'is_rented':
            fields.boolean('Is rented', help="If a local or place is rented "),
        'fabrication_year':
            fields.char('Fabrication year', size=64),  
        'owner_partner_id':
            fields.many2one('res.partner', 'Partner owner'),
        'local_number':
            fields.integer('Number'),
        'parent_id':
            fields.many2one('df.local', 'Parent local',
                                        select=True, ondelete='cascade'),
        'child_ids':
            fields.one2many('df.local', 'parent_id', 'Child locals'),
        'descendants':
            fields.function(_get_descendants, type='text',
                                        string="Descendants"),
        #columns associate to the address of the local
        'address_id':
                fields.many2one('res.partner.address', 'Location',
                        help="Locations and contacts of the local's owner"),
        'street':
            fields.related('address_id', 'street', type='char',
                                                string='Street'),
        'number':
            fields.related('address_id', 'number', type='char',
                                                string='Number'),
        'street2':
            fields.related('address_id', 'street2', type='char',
                                                string='street2'),
        'street3':
            fields.related('address_id', 'street3', type='char',
                                                string='Street 3'),
        'country_id':
            fields.related('address_id', 'country_id', type='many2one',
                           relation='res.country', string='Country'),
        'state_id':
            fields.related('address_id', 'state_id', type='many2one',
                           relation='res.country.state', string='State',
                                                                store=True),
        'municipality_id':
            fields.related('address_id', 'municipality_id', type='many2one',
                           relation='df.municipality', string='Municipality'),
        'zip':
            fields.related('address_id', 'zip', type='char', string='Zip',
                        help="Number of 5 digits."),
        'city':
            fields.related('address_id', 'city', type='char', string='City'),
    }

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

    def onchange_street(self, cr, uid, ids, street, context=None):
        address = self.pool.get('res.partner.address')
        return address.onchange_street(cr, uid, ids, street, context=context)

    def onchange_street2(self, cr, uid, ids, street2, context=None):
        address = self.pool.get('res.partner.address')
        return address.onchange_street2(cr, uid, ids, street2,
                                                              context=context)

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
                name = record['parent_id'][1] + ' / ' + name
            res.append((record['id'], name))
        return res

    def onchange_parent(self, cr, uid, ids, parent_id=None, context=None):
        if parent_id:
            parent = self.browse(cr, uid, parent_id, context=context)
            address_id = parent.address_id.id
            return self.onchange_place(cr, uid, ids, address_id, context)

    def onchange_place(self, cr, uid, ids, address_id=None, context=None):
        res = {}
        if address_id:
            place_obj = self.pool.get('res.partner.address')
            place_obj = place_obj.browse(cr, uid, address_id)
            res.update({"place_name": place_obj.name_get()})
            res.update({"street": place_obj.street})
            res.update({"street2": place_obj.street2})
            res.update({"street3": place_obj.street3})
            res.update({"number": place_obj.number})
            res.update({"zip": place_obj.zip})
            res.update({"city": place_obj.city})
            res.update({"state_id": place_obj.state_id.id})
            res.update({"municipality_id": place_obj.municipality_id.id})
            res.update({"country_id": place_obj.country_id.id})
        return {'value': res}

    def create(self, cr, uid, vals, context=None):
        if vals.get('parent_id', False):
            parent = self.browse(cr, uid, vals["parent_id"], context=context)
            vals["address_id"] = parent.address_id.id
        elif not vals.get('address_id', False):
            address_id = self.pool.get('res.partner.address').create(cr, uid, {
                'street': vals.get('street', ''),
                'street2': vals.get('street2', ''),
                'street3': vals.get('street3', False),
                'number': vals.get('number', ''),
                'zip': vals.get('zip', ''),
                'city': vals.get('city', ''),
                'state_id': vals.get('state_id', ''),
                'municipality_id': vals.get('municipality_id', ''),
                'country_id': vals.get('country_id', ''),
            }, context=context)
            vals['address_id'] = address_id
        return super(df_local, self).create(cr, uid, vals, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        if vals.get('parent_id', False):
            parent = self.browse(cr, uid, vals["parent_id"], context=context)
            vals["address_id"] = parent.address_id.id
        r = []
        for idd in ids:
            r.append(super(df_local, self).write(cr, uid, idd, vals,
                                                            context=context))
        return r

    def unlink(self, cr, uid, ids, context=None):
        base_rec_list_id = [idd.resource_id.id for idd in self.browse(cr, uid,
                                                        ids, context=context)]
        result = super(df_local, self).unlink(cr, uid, ids, context)
        self.pool.get('resource.resource').unlink(cr, uid, base_rec_list_id,
                                                  context)
        return result

    def _dept_name_get_fnc(self, cr, uid, ids, prop, unknow, context=None):
        res = self.name_get(cr, uid, ids, context=context)
        return dict(res)

    _defaults = {
        'resource_type': 'local',
        'time_efficiency': 1,
        'active': True,
        'company_id': lambda self, cr, uid, context:
                        self.pool.get('res.company')._company_default_get(cr,
                                                 uid, 'resource.resource',
                                                 context=context)
    }

    def _check_local_unique_name(self, cr, uid, ids, context=None):
        local = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('name', '=', local.name), ('id', '!=',
                    local.id)], context=None, count=True)
        return count == 0

    def _check_recursion(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        level = 100
        while len(ids):
            cr.execute('select distinct parent_id from df_local \
            where id IN %s', (tuple(ids),))
            ids = filter(None, map(lambda x: x[0], cr.fetchall()))
            if not level:
                return False
            level -= 1
        return True
    
    def _check_year(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        resource_object = self.browse(cr, uid, ids[0], context=context)
        today_date = datetime.strftime(datetime.today(),'%Y')
        if resource_object.fabrication_year:
            if int(resource_object.fabrication_year) <= int(today_date) and resource_object.fabrication_year >= '1900' :
                    #salir porque todo está Ok
                return True
            else:
                    #lanza excepción
                return False
        else:
            return True
 
    _constraints = [
        (_check_recursion, 'Error ! You can not create recursive locals.',
         ['parent_id']),
        (_check_local_unique_name, 'The name must be unique!',
            ['name']),
        (_check_year,
                     "The creation year must be equal or minor "
                     "of the current year and not less than 1900.",
                    ['emission_date'])           
        ]
    #_sql_constraints = [
        #('name_localname_uniq', 'unique(complete_name)',
        #  'The name must be unique per local!'), ]
df_local()


class df_resource_category(osv.osv):
    _name = "df.resource.category"
    _description = "resource_category"
    _parent_store = True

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
                name = record['parent_id'][1] + ' / ' + name
            res.append((record['id'], name))
        return res

    def _dept_name_get_fnc(self, cr, uid, ids, prop, unknow_none,
                           context=None):
        res = self.name_get(cr, uid, ids, context=context)
        return dict(res)

    def _get_descendants(self, cr, uid, ids, prop, unknow_none, context=None):
        result = {}
        for category in self.browse(cr, uid, ids, context=context):
            result[category.id] = self.search(cr, uid, [
                                ('parent_left', '>', category.parent_left),
                                ('parent_right', '<', category.parent_right)],
                                                            context=context)
        return result
    
    def unlink(self, cr, uid, ids, context=None):
        resource = self.pool.get('df.resource').search(cr, uid, [('category_tool_id','=',ids)])
        resources = self.pool.get('df.resource').browse(cr, uid, resource, context=context) 
        if resources:
            raise osv.except_osv(_("Warning"),_("You can not delete because this category associated resource"))
        return super(df_resource_category, self).unlink(cr, uid, ids, context)

    _columns = {
        'parent_left': fields.integer('Parent Left', select=True),
        'parent_right': fields.integer('Parent Right', select=True),
        'complete_name': fields.function(_dept_name_get_fnc,
                                         type="char", string='Name'),
        'name':
            fields.char('Name', size=100, required=True),
        'code':
            fields.char('Code', size=5, required=True, help="Alphanumeric code that can contain up to 5 characters"),
        'descriptions':
            fields.text('Descriptions'),
        'parent_id': fields.many2one('df.resource.category',
                        'Parent Category', select=True, ondelete='cascade'),
        'child_ids': fields.one2many('df.resource.category', 'parent_id',
                                     'Child Categories'),
        'descendants':
                fields.function(_get_descendants, type='text',
                                        string="Descendants"),
        }
    
    _sql_constraints = [         
         ('name_uniq', 'unique (name)',
            'The name must be unique!.'),
        ('code_uniq', 'unique (code)',
            'The code must be unique!.')
         ]
    
df_resource_category()


class df_resource(osv.osv):
    _name = "df.resource"
    _inherits = {"resource.resource": "resource_id"}
    _description = "df_resource"

    def unlink(self, cr, uid, ids, context=None):
        base_rec_list_id = [idd.resource_id.id for idd in self.browse(cr, uid,
                                                        ids, context=context)]
        result = super(df_resource, self).unlink(cr, uid, ids, context)
        self.pool.get('resource.resource').unlink(cr, uid, base_rec_list_id,
                                                  context)
        return result

    _columns = {
        'category_tool_id':
                fields.many2one('df.resource.category', 'Resource category',
                             required=True),
        'resource_id':
                fields.many2one('resource.resource', 'Resource',
                                 ondelete='cascade', required=True),
        'technical_descriptions':
                fields.char('Technical description', 250),
        'trade_mark':
                fields.char('Trade mark', 50),
        'fabrication_year':
                fields.char('Fabrication year', size=64),  
        'local_id':
                fields.many2one('df.local', 'Local'),
    }
    _defaults = {
        'resource_type': 'material',
        'time_efficiency': 1,
        'active': True,
        'company_id': lambda self, cr, uid,
            context: self.pool.get('res.company')._company_default_get(cr,
                                                 uid, 'resource.resource',
                                                 context=context)
    }
    def _check_year(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        resource_object = self.browse(cr, uid, ids[0], context=context)
        today_date = datetime.strftime(datetime.today(),'%Y')
            #la fecha emisión del DF no puede ser posterior a la fecha
            #actual ni anterior a la fecha de apertura de la cuenta
            #bancaria de la compañía asociada
        if resource_object.fabrication_year:
            if int(resource_object.fabrication_year) <= int(today_date) and resource_object.fabrication_year >= '1900' :
                    #salir porque todo está Ok
                return True
            else:
                    #lanza excepción
                return False
        else:
            return True
    
    _constraints = [(_check_year,
                     "The creation year must be equal or minor "
                     "of the current year and not less than 1900.",
                    ['emission_date']),]
        
    
df_resource()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
